// Power BI's well-known default report theme (the 8-color categorical
// palette Power BI Desktop ships with), adopted for a "Power BI style"
// look: teal, dark slate, coral red, gold, gray, light blue, orange, mauve.
export const CATEGORICAL = [
  "#01B8AA",
  "#374649",
  "#FD625E",
  "#F2C80F",
  "#5F6B6D",
  "#8AD4EB",
  "#FE9666",
  "#A66999",
];

export const ACCENT = "#01B8AA"; // header bar / brand accent (teal)
export const ACCENT_DARK = "#018E83";
export const PAGE_BG = "#F3F2F1"; // Power BI canvas gray
export const SEQUENTIAL_BLUE = "#118DFF";
export const SEQUENTIAL_BLUE_BAND = "rgba(17, 141, 255, 0.16)";
export const STATUS_CRITICAL = "#FD625E";
export const STATUS_WARNING = "#F2C80F";
export const STATUS_GOOD = "#01B8AA";
export const INK = "#252423"; // Power BI default text color
export const MUTED = "#605E5C";
export const GRIDLINE = "#E1DFDD";

// Decorative category accents for the MetricInfo overlay-card badges only -
// these label a CONCEPT (volume, trade, ratio, price, time, risk), never a
// data series, so they're deliberately a separate set from the chart
// palette above (CATEGORICAL/SEQUENTIAL_BLUE/STATUS_*), which do encode data.
export const INFO_VOLUME = "#2a78d6";
export const INFO_TRADE = "#0f8b7d";
export const INFO_RATIO = "#3f8f5f";
export const INFO_PRICE = "#b8862e";
export const INFO_TIME = "#7c5cbf";
export const INFO_RISK = "#ac4b3f";
export const INFO_SCOPE = "#5f6b6d";
