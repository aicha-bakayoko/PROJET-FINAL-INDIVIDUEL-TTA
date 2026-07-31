"""Production-vs-trade comparison (the brief's mandatory advanced extension).

Sign convention (documented again in docs/data_dictionary.md - the "control
definitions" guardrail): `net_trade = imports - exports`, so a POSITIVE value
means the country is a net IMPORTER of that product that year, negative means
net EXPORTER. `self_sufficiency_ratio` (SSR) and `import_dependency_ratio`
(IDR) are only defined when apparent consumption is positive; otherwise they
are left as NaN rather than an arbitrary value.

Missing Import/Export Quantity rows (FAOSTAT simply omits a row rather than
reporting an explicit zero) are treated as zero trade, since that is the
standard convention for these ratios - but `imports_reported`/
`exports_reported` flags are kept so the difference between "reported zero"
and "no data row" stays auditable.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

JOIN_KEYS = ["area_key", "item_key", "year"]


def _slice(panel: pd.DataFrame, domain: str, element_key: str, value_name: str) -> pd.DataFrame:
    sub = panel[(panel["domain"] == domain) & (panel["element_key"] == element_key)]
    return sub[JOIN_KEYS + ["value"]].rename(columns={"value": value_name})


def compute_trade_balance(panel: pd.DataFrame) -> pd.DataFrame:
    production = _slice(panel, "production", "production", "production")
    imports = _slice(panel, "trade", "import_qty", "imports")
    exports = _slice(panel, "trade", "export_qty", "exports")

    df = production.merge(imports, on=JOIN_KEYS, how="outer").merge(exports, on=JOIN_KEYS, how="outer")

    df["imports_reported"] = df["imports"].notna()
    df["exports_reported"] = df["exports"].notna()
    df["imports"] = df["imports"].fillna(0.0)
    df["exports"] = df["exports"].fillna(0.0)

    df["net_trade"] = df["imports"] - df["exports"]
    df["apparent_consumption"] = df["production"] + df["imports"] - df["exports"]

    valid = df["apparent_consumption"] > 0
    df["self_sufficiency_ratio"] = np.where(valid, df["production"] / df["apparent_consumption"] * 100, np.nan)
    df["import_dependency_ratio"] = np.where(valid, df["imports"] / df["apparent_consumption"] * 100, np.nan)

    # Trade value (USD) is purely informational - merged in afterward via a
    # LEFT join so it can never introduce new (area, item, year) rows or
    # change the SSR/IDR arithmetic above. Left as NaN when missing, never
    # coerced to zero: unlike quantity, there's no "missing row = no trade"
    # convention for value.
    import_value = _slice(panel, "trade", "import_val", "import_value_usd")
    export_value = _slice(panel, "trade", "export_val", "export_value_usd")
    df = df.merge(import_value, on=JOIN_KEYS, how="left").merge(export_value, on=JOIN_KEYS, how="left")

    return df.sort_values(JOIN_KEYS).reset_index(drop=True)
