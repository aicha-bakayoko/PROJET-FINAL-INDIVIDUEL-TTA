<![CDATA[# 🌾 Agricultural Intelligence & Food Security Agent

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Data Source](https://img.shields.io/badge/Data-FAOSTAT-2F9E44?logo=databricks&logoColor=white)](https://www.fao.org/faostat/en/#home)
[![License: CC BY-4.0](https://img.shields.io/badge/Data_License-CC_BY--4.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)

> **Agent d'analyse bilingue (EN/FR) pour l'agriculture africaine et la sécurité alimentaire**, construit sur les données [FAOSTAT](https://www.fao.org/faostat/en/#home).

Ce système combine la prévision par séries temporelles, la comparaison inter-pays, la détection d'anomalies et de ruptures structurelles, les scénarios de choc, et un **agent LLM qui rédige des notes de synthèse sourcées** : chaque chiffre d'une note est calculé par une fonction déterministe à partir d'une série FAOSTAT et porte une citation explicite — jamais inventé par le modèle.

---

## 📑 Table des matières

- [Architecture](#-architecture)
- [Pourquoi pas de deep learning](#-pourquoi-pas-de-deep-learning-pour-les-prévisions)
- [Périmètre géographique et produits](#-périmètre)
- [Démarrage rapide](#-démarrage-rapide)
- [Structure du projet](#-structure-du-projet)
- [Garde-fous & fiabilité](#-garde-fous--fiabilité)
- [Métriques de qualité](#-métriques-de-qualité)
- [Tests](#-tests)
- [Déploiement](#-déploiement)
- [Source des données & licence](#-source-des-données--licence)

---

## 🏗 Architecture

```
FAOSTAT bulk zips
    │
    ▼
┌──────────────────────────────────────────────────────────────┐
│  Ingestion (téléchargement en cache, aucun identifiant)      │
│  └─► ETL (extraction / harmonisation)                        │
│       └─► panel.parquet                                      │
│            ├─► Features (croissance, moyenne mobile,          │
│            │   balance commerciale, prix)                     │
│            └─► Analytics                                      │
│                 ├── Prévisions (sélection + backtest)         │
│                 ├── Anomalies                                 │
│                 ├── Points de rupture                         │
│                 └── Scénarios                                 │
│                      └─► Agent                                │
│                           ├── Calculatrice + registre citation│
│                           └── LLM ou note template            │
│                                + vérification de fidélité     │
└──────────────────────────────────────────────────────────────┘
    │
    ▼  Deux interfaces interchangeables, même backend Python :
    │
    ├── 🟠 Streamlit  (src/agrifood/app/streamlit_app.py)
    │      → Commande unique, pas de Node.js requis
    │
    └── 🔵 FastAPI + Next.js/React/Tailwind/shadcn
           → api/main.py + frontend/
           → Contrôle total du design
```

> La couche `api/` est un wrapper fin — elle importe directement `agrifood.*` et n'ajoute aucune logique propre au-delà de la sérialisation JSON. Les deux interfaces affichent donc **des chiffres identiques** (même ETL, mêmes prévisions, mêmes notes vérifiées).

---

## 🧠 Pourquoi pas de deep learning pour les prévisions

Chaque série `(pays, produit, indicateur)` ne contient qu'environ **~20 observations annuelles**. Un modèle neuronal n'a aucune base statistique pour généraliser à partir de si peu de données et ne ferait que du surajustement.

À la place, chaque série est backtestée (origine glissante, fenêtre expansive) contre **4 candidats classiques** :

| Méthode | Description |
|---|---|
| Naive drift | Prolongation de la tendance récente |
| Tendance linéaire | Régression linéaire simple |
| ETS amorti | Lissage exponentiel avec tendance amortie |
| Auto-ARIMA capé | ARIMA automatique avec contraintes |

Le meilleur modèle (par MAPE, MAE en cas d'égalité) est sélectionné **par série**. Le tableau complet des métriques par série et par candidat est persisté dans `data/processed/backtest_report.parquet`.

---

## 🌍 Périmètre

### 15 pays africains

| | | | |
|---|---|---|---|
| 🇳🇬 Nigeria | 🇪🇹 Éthiopie | 🇪🇬 Égypte | 🇿🇦 Afrique du Sud |
| 🇰🇪 Kenya | 🇹🇿 Tanzanie | 🇲🇦 Maroc | 🇩🇿 Algérie |
| 🇬🇭 Ghana | 🇺🇬 Ouganda | 🇲🇿 Mozambique | 🇨🇲 Cameroun |
| 🇨🇮 Côte d'Ivoire | 🇸🇳 Sénégal | 🇲🇱 Mali | |

### 8 produits de base

| Produit | Nom FAOSTAT |
|---|---|
| 🌽 Maïs | Maize (corn) |
| 🍚 Riz | Rice |
| 🌾 Blé | Wheat |
| 🥔 Manioc | Cassava, fresh |
| 🌿 Sorgho | Sorghum |
| 🌱 Mil | Millet |
| 🥜 Arachides | Groundnuts, excluding shelled |
| 🎋 Canne à sucre | Sugar cane |

### Domaines FAOSTAT

| Domaine | Code | Contenu |
|---|---|---|
| Production | QCL | Production, superficie récoltée, rendement |
| Commerce | TCL | Quantité et valeur import/export |
| Prix producteur | PP | Prix à la production en USD |
| Émissions | EI | Intensités d'émissions (couverture limitée) |

**Période** : 2004 – 2023

> 📖 Voir [`docs/data_dictionary.md`](docs/data_dictionary.md) pour les unités, conventions de signe et chaque particularité de qualité des données découverte lors du développement.

---

## 🚀 Démarrage rapide

### Prérequis

- **Python 3.11+**
- **Node.js 18+** (uniquement pour l'interface Next.js)

### Installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/aicha-bakayoko/PROJET-FINAL-INDIVIDUEL-TTA.git
cd PROJET-FINAL-INDIVIDUEL-TTA

# 2. Créer et activer l'environnement virtuel
python -m venv .venv
.venv\Scripts\activate            # Windows PowerShell
# source .venv/bin/activate       # Linux / macOS
pip install -r requirements.txt

# 3. (optionnel) Activer l'agent LLM pour les notes de synthèse
copy .env.example .env            # puis coller votre clé OpenRouter (openrouter.ai/keys)
# Les variables d'environnement sont lues une seule fois à l'import,
# redémarrez uvicorn après modification du .env

# 4. Construire le dataset (téléchargement en masse, aucun identifiant requis)
python scripts/build_dataset.py

# 5. Lancer les backtests et prévisions par série
python scripts/run_backtests.py

# 6. (optionnel) Valider les détecteurs d'anomalies/ruptures sur des chocs synthétiques
python scripts/validate_alerts.py
```

### Lancer le dashboard

#### Option A — Streamlit (commande unique, pas de Node.js)

```bash
streamlit run src/agrifood/app/streamlit_app.py
```

#### Option B — React/Next.js (design personnalisé complet)

```bash
# Terminal 1 : API
uvicorn api.main:app --reload --port 8000

# Terminal 2 : Frontend
cd frontend && npm install && npm run dev
# Ouvrir http://localhost:3000 (API sur :8000, CORS déjà configuré pour :3000)
```

### Notes importantes

- Le **téléchargement en masse** est la seule source de données utilisée ; aucun identifiant n'est requis. Le premier build télécharge ~0.3 Go au total (Trade est le plus volumineux, ~275 Mo) et met en cache les zips sous `data/raw/`.
- L'**API REST FAOSTAT** est conservée comme chemin secondaire optionnel (`ingest/api_client.py`) mais n'est **pas** le défaut : pendant le développement, l'hôte API renvoyait par intermittence des erreurs Cloudflare 5xx et requiert désormais un token.
- **Sans `OPENROUTER_API_KEY`**, l'application fonctionne de bout en bout : les notes de synthèse utilisent un template déterministe construit avec les mêmes fonctions calculatrice et le même registre de citations que le chemin LLM.

---

## 📁 Structure du projet

```
agri-food-intelligence-source/
│
├── api/                          # Couche FastAPI (wrapper fin)
│   └── main.py                   # Endpoints REST, sérialisation JSON
│
├── config/                       # Configuration YAML
│   ├── countries.yaml            # 15 pays africains en scope
│   ├── products.yaml             # 8 produits de base
│   ├── indicators.yaml           # Indicateurs et éléments FAOSTAT
│   └── settings.yaml             # Paramètres généraux
│
├── data/
│   └── processed/                # Sorties parquet (commitées, ~300KB)
│       ├── panel.parquet         # Panel harmonisé complet
│       ├── backtest_report.parquet
│       ├── forecast_report.parquet
│       └── data_quality_report.json
│
├── docs/
│   └── data_dictionary.md        # Unités, définitions, particularités
│
├── frontend/                     # Interface Next.js/React/Tailwind/shadcn
│   └── src/
│       ├── app/                  # Pages Next.js
│       ├── components/           # Composants React
│       └── lib/                  # Utilitaires
│
├── scripts/                      # Scripts d'exécution
│   ├── build_dataset.py          # Téléchargement + ETL
│   ├── run_backtests.py          # Backtests et prévisions
│   └── validate_alerts.py        # Validation détecteurs d'alertes
│
├── src/agrifood/                 # Module Python principal
│   ├── agent/                    # Agent LLM + notes de synthèse
│   │   ├── calculator.py         # Fonctions calculatrice déterministes
│   │   ├── faithfulness.py       # Vérification de fidélité post-génération
│   │   ├── llm_client.py         # Client OpenRouter
│   │   ├── memo_generator.py     # Générateur de notes (LLM)
│   │   └── template_memo.py      # Notes template (fallback sans LLM)
│   ├── analytics/                # Moteur d'analyse
│   │   ├── forecasting/          # Sélection de modèle + backtest
│   │   ├── anomalies.py          # Détection d'anomalies
│   │   ├── breakpoints.py        # Détection de ruptures structurelles
│   │   └── scenarios.py          # Scénarios de choc
│   ├── app/                      # Interface Streamlit
│   │   ├── streamlit_app.py      # Application principale
│   │   ├── components/           # Composants Streamlit
│   │   └── state.py              # Gestion d'état
│   ├── config.py                 # Chargement configuration
│   ├── etl/                      # Pipeline ETL
│   │   ├── extract.py            # Extraction des CSVs
│   │   ├── harmonize.py          # Harmonisation + validation unités
│   │   ├── build_panel.py        # Construction du panel
│   │   └── schema.py             # Schéma Pandera
│   ├── features/                 # Ingénierie des features
│   │   ├── growth.py             # Taux de croissance
│   │   ├── rolling.py            # Moyennes mobiles
│   │   ├── trade_balance.py      # Balance commerciale, SSR, IDR
│   │   └── price.py              # Features de prix
│   └── ingest/                   # Ingestion des données
│       ├── bulk_download.py      # Téléchargement en masse FAOSTAT
│       ├── api_client.py         # Client API REST (optionnel)
│       └── dataset_registry.py   # Résolution des noms de fichiers
│
├── tests/                        # Suite de tests
│   ├── test_etl_clean.py         # Tests ETL
│   ├── test_features.py          # Tests features
│   ├── test_forecast_metrics.py  # Tests métriques de prévision
│   ├── test_alerts.py            # Tests alertes
│   ├── test_memo_faithfulness.py # Tests fidélité des notes
│   └── test_tools_numeric.py     # Tests calculatrice
│
├── .env.example                  # Variables d'environnement (template)
├── pyproject.toml                # Métadonnées projet Python
├── render.yaml                   # Configuration déploiement Render
└── requirements.txt              # Dépendances Python
```

---

## 🛡 Garde-fous & fiabilité

| Garde-fou | Description |
|---|---|
| **Disclaimer fixe** | Les prévisions et scénarios portent un objet disclaimer constant (pas du texte libre), rendu comme un bandeau persistant, jamais en petits caractères. |
| **Traçabilité des chiffres** | L'agent LLM ne peut que reprendre des chiffres provenant d'un appel calculatrice déterministe ; une vérification post-génération signale tout chiffre non traçable dans le registre de citations. |
| **Citation complète** | Chaque chiffre porte son domaine FAOSTAT, élément, unité, pays, produit et période ; les unités sont validées contre celles rapportées par FAOSTAT. |

---

## 📊 Métriques de qualité

| Métrique | Où elle est produite |
|---|---|
| Précision numérique | `tests/test_etl.py`, `tests/test_features.py` — fixtures calculées à la main |
| MAPE / MAE | `data/processed/backtest_report.parquet` — backtest à origine glissante, par série |
| Précision/rappel des alertes | `scripts/validate_alerts.py` — injection de chocs synthétiques |
| Fidélité des notes | `agent/faithfulness.py` — score de fidélité, affiché dans l'onglet Briefing du dashboard |

---

## 🧪 Tests

```bash
pytest -q
```

La suite de tests couvre :
- ✅ ETL et nettoyage des données
- ✅ Calcul des features (croissance, balance commerciale, prix)
- ✅ Métriques de prévision
- ✅ Détection d'anomalies et de ruptures
- ✅ Fidélité des notes de synthèse
- ✅ Fonctions calculatrice numériques

---

## 🚢 Déploiement

Le projet inclut un fichier `render.yaml` pour le déploiement sur [Render](https://render.com/) :

```yaml
services:
  - type: web
    name: agri-food-intelligence-api
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: python -m uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

Variables d'environnement à configurer sur Render :
- `OPENROUTER_API_KEY` (optionnel)
- `ALLOWED_ORIGINS` (CORS)

---

## 📜 Source des données & licence

**Données** : FAO. FAOSTAT. [https://www.fao.org/faostat/en/#home](https://www.fao.org/faostat/en/#home) (CC BY-4.0).

Ce projet est à but d'analyse et d'éducation ; vérifiez toujours les unités et définitions contre les métadonnées propres de FAOSTAT avant d'utiliser tout chiffre pour une décision réelle.

---

<p align="center">
  Développé par <strong>Aïcha BAKAYOKO</strong> — Projet final individuel TTA
</p>
]]>
