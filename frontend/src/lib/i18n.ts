import type { Lang } from "./types";

export interface Strings {
  brand: string;
  brandCaption: string;
  title: string;
  subtitle: string;
  language: string;
  scope: string;
  indicator: string;
  product: string;
  country: string;
  compareSection: string;
  compareCountries: string;
  tabOverview: string;
  tabCompare: string;
  tabTrade: string;
  tabScenario: string;
  tabBriefing: string;
  latestValue: string;
  latestValueHelp: string;
  yoyHelp: string;
  yoyChangeHelp: string;
  cagr: string;
  cagrHelp: string;
  cagrFormula: string;
  selfSufficiency: string;
  ssrHelp: string;
  ssrFormula: string;
  importDependency: string;
  idrHelp: string;
  idrFormula: string;
  tradePositionHelp: string;
  nextYearForecastHelp: string;
  producerPriceHelp: string;
  totalValueHelp: string;
  countriesInScopeHelp: string;
  productsInScopeHelp: string;
  baselineProductionHelp: string;
  shockedProductionHelp: string;
  baselineSsrHelp: string;
  shockedSsrHelp: string;
  supplyBalanceHelp: string;
  supplyBalanceFormula: string;
  tradeVolumesHelp: string;
  tradeValueHelp: string;
  mapHelp: string;
  noData: string;
  forecastDisclaimer: string;
  generateMemo: string;
  faithfulness: string;
  llmUnavailablePrefix: string;
  llmUnavailableFallbackNote: string;
  shockPct: string;
  shockYear: string;
  definitions: string;
  definitionsText: string[];
  includeShock: string;
  scenarioDisclaimerPrefix: string;
  footer: string;
  structuralBreaks: string;
  historical: string;
  forecastLabel: string;
  predictionInterval: string;
  anomaly: string;
  production: string;
  imports: string;
  exports: string;
  baseline: string;
  shocked: string;
  ssrUndefined: string;
  ssrAboveHundredHelp: string;
  sources: string;
  untraceableFigures: string;
  none: string;
  tabDashboard: string;
  filters: string;
  focus: string;
  year: string;
  selectAll: string;
  clear: string;
  totalValue: string;
  countriesInScope: string;
  productsInScope: string;
  byProductTitle: string;
  byCountryTitle: string;
  byYearTitle: string;
  other: string;
  compareYearLabel: string;
  shareOfTotal: string;
  productionTrendTitle: string;
  tradeVolumesTitle: string;
  tradeValueTitle: string;
  noShock: string;
  currentShock: string;
  sensitivityHelp: string;
  supplyBalanceTitle: string;
  apparentConsumption: string;
  netImporter: string;
  netExporter: string;
  tradePosition: string;
  nextYearForecast: string;
  producerPrice: string;
  riskWatchlistTitle: string;
  riskWatchlistHelp: string;
  statusCritical: string;
  statusWatch: string;
  statusHealthy: string;
  simulateAction: string;
  tabDataExplorer: string;
  dataExplorerHelp: string;
  mapTitle: string;
}

export const STRINGS: Record<Lang, Strings> = {
  en: {
    brand: "AgriFood Intelligence",
    brandCaption: "African markets, FAOSTAT-sourced",
    title: "Agricultural intelligence & food security",
    subtitle:
      "African production, trade, prices & emissions - forecasts shown with uncertainty, never presented as certain.",
    language: "Language",
    scope: "Scope",
    indicator: "Indicator",
    product: "Product",
    country: "Country",
    compareSection: "Compare",
    compareCountries: "Countries to compare (up to 8)",
    tabOverview: "Overview",
    tabCompare: "Compare countries",
    tabTrade: "Production vs trade",
    tabScenario: "Scenario simulator",
    tabBriefing: "Briefing",
    latestValue: "Latest value",
    latestValueHelp: "Most recent year's value for the selected country, product, and indicator.",
    yoyHelp: "Change vs. the prior year",
    yoyChangeHelp: "Percentage change versus the same scope one year earlier.",
    cagr: "CAGR, full period",
    cagrHelp: "How fast this indicator has grown on average, per year, across the full observed history.",
    cagrFormula: "((End / Start) ^ (1 / years) − 1) × 100",
    selfSufficiency: "Self-sufficiency ratio",
    ssrHelp: "Share of domestic consumption met by the country's own production. Below 100% means it depends on imports to meet demand.",
    ssrFormula: "Production / (production + imports − exports) × 100",
    importDependency: "Import dependency ratio",
    idrHelp: "Share of domestic consumption supplied by imports rather than domestic production.",
    idrFormula: "Imports / (production + imports − exports) × 100",
    tradePositionHelp: "Whether the country imported more than it exported (net importer) or exported more than it imported (net exporter) in the latest year, and by how much.",
    nextYearForecastHelp: "Statistical projection for next year based on historical trends - not a certain outcome.",
    producerPriceHelp: "FAO's producer price, in USD per tonne, where available. Not independently adjusted for exchange rate or inflation.",
    totalValueHelp: "Sum of the selected indicator across every country and product currently in scope, for the latest year.",
    countriesInScopeHelp: "Number of countries included by the current filters.",
    productsInScopeHelp: "Number of products included by the current filters.",
    baselineProductionHelp: "Production in the latest year, with no hypothetical shock applied.",
    shockedProductionHelp: "Production after applying the selected shock percentage in the shock year.",
    baselineSsrHelp: "Self-sufficiency ratio before the hypothetical shock.",
    shockedSsrHelp: "Self-sufficiency ratio after the hypothetical shock is applied.",
    supplyBalanceHelp: "How production, imports, and exports combine into apparent consumption for the latest year.",
    supplyBalanceFormula: "Production + Imports − Exports = Apparent consumption",
    tradeVolumesHelp: "Physical quantity of imports and exports each year, in tonnes.",
    tradeValueHelp: "Monetary value of imports and exports each year, in thousand USD - FAO's own conversion, not independently adjusted for exchange rate.",
    mapHelp: "Latest-year value for every country in scope, shown geographically. Click a country to focus the other tabs on it.",
    noData: "No data available for this selection.",
    forecastDisclaimer:
      "Statistical projection, not a certain outcome - actual results may differ due to weather, policy, market, or conflict shocks not captured in the model.",
    generateMemo: "Generate briefing",
    faithfulness: "Memo fidelity",
    llmUnavailablePrefix: "Live LLM unavailable",
    llmUnavailableFallbackNote: "showing the template memo instead.",
    shockPct: "Production shock (%)",
    shockYear: "Shock year",
    definitions: "Definitions",
    definitionsText: [
      "Self-sufficiency ratio = production / (production + imports - exports) x 100",
      "Import dependency ratio = imports / (production + imports - exports) x 100",
      "Net trade = imports - exports (positive means net importer)",
      "Producer prices are FAO's own USD conversion, not independently FX/inflation-adjusted.",
    ],
    includeShock: "Include the scenario below in the briefing",
    scenarioDisclaimerPrefix: "Scenario",
    footer:
      "Data: FAO. FAOSTAT. Licensed CC BY-4.0. For analysis and education - verify units and definitions before any real decision.",
    structuralBreaks: "Structural breaks",
    historical: "Historical",
    forecastLabel: "Forecast",
    predictionInterval: "Prediction interval",
    anomaly: "Anomaly",
    production: "Production",
    imports: "Imports",
    exports: "Exports",
    baseline: "Baseline",
    shocked: "Shocked (hypothetical)",
    ssrUndefined:
      "Self-sufficiency ratio is undefined at this shock level (apparent consumption would be zero or negative).",
    ssrAboveHundredHelp:
      "A ratio above 100% means the country produced more than its apparent consumption that year - i.e., it was a net exporter of this product.",
    sources: "Sources",
    untraceableFigures: "Untraceable figures",
    none: "none",
    tabDashboard: "Dashboard",
    filters: "Filters",
    focus: "Focus",
    year: "Year range",
    selectAll: "Select all",
    clear: "Clear",
    totalValue: "Total",
    countriesInScope: "Countries in scope",
    productsInScope: "Products in scope",
    byProductTitle: "By product",
    byCountryTitle: "By country",
    byYearTitle: "Trend by year",
    other: "Other",
    compareYearLabel: "Year",
    shareOfTotal: "Share of total",
    productionTrendTitle: "Production trend",
    tradeVolumesTitle: "Trade volumes (imports vs exports)",
    tradeValueTitle: "Trade value (imports vs exports, 1000 USD)",
    noShock: "No shock",
    currentShock: "Selected shock",
    sensitivityHelp:
      "Shows how this metric would respond across the full range of possible production shocks; the marked point is your current selection.",
    supplyBalanceTitle: "Supply balance",
    apparentConsumption: "Apparent consumption",
    netImporter: "Net importer",
    netExporter: "Net exporter",
    tradePosition: "Trade position",
    nextYearForecast: "Next-year forecast",
    producerPrice: "Producer price",
    riskWatchlistTitle: "Food-security risk watchlist",
    riskWatchlistHelp: "Every country-product pair in scope, ranked by self-sufficiency - worst first. Click a row to load it into the simulator below.",
    statusCritical: "Critical",
    statusWatch: "Watch",
    statusHealthy: "Healthy",
    simulateAction: "Simulate",
    tabDataExplorer: "Data explorer",
    dataExplorerHelp: "Every country-product pair in scope. Click a column header to sort.",
    mapTitle: "Where it's grown",
  },
  fr: {
    brand: "AgriFood Intelligence",
    brandCaption: "Marches africains, donnees FAOSTAT",
    title: "Intelligence agricole et securite alimentaire",
    subtitle:
      "Production, commerce, prix et emissions en Afrique - previsions avec incertitude, jamais presentees comme certaines.",
    language: "Langue",
    scope: "Perimetre",
    indicator: "Indicateur",
    product: "Produit",
    country: "Pays",
    compareSection: "Comparer",
    compareCountries: "Pays a comparer (8 max)",
    tabOverview: "Vue d'ensemble",
    tabCompare: "Comparaison des pays",
    tabTrade: "Production vs commerce",
    tabScenario: "Simulateur de choc",
    tabBriefing: "Memo",
    latestValue: "Derniere valeur",
    latestValueHelp: "Valeur de l'annee la plus recente pour le pays, le produit et l'indicateur selectionnes.",
    yoyHelp: "Variation par rapport a l'annee precedente",
    yoyChangeHelp: "Variation en pourcentage par rapport au meme perimetre un an plus tot.",
    cagr: "TCAC, periode complete",
    cagrHelp: "Vitesse de croissance moyenne de cet indicateur, par an, sur toute la periode observee.",
    cagrFormula: "((Fin / Debut) ^ (1 / annees) − 1) × 100",
    selfSufficiency: "Taux d'autosuffisance",
    ssrHelp: "Part de la consommation interieure couverte par la production nationale. En dessous de 100%, le pays depend des importations pour repondre a la demande.",
    ssrFormula: "Production / (production + importations − exportations) × 100",
    importDependency: "Taux de dependance aux importations",
    idrHelp: "Part de la consommation interieure fournie par les importations plutot que par la production nationale.",
    idrFormula: "Importations / (production + importations − exportations) × 100",
    tradePositionHelp: "Indique si le pays a plus importe qu'exporte (importateur net) ou l'inverse (exportateur net) lors de la derniere annee, et dans quelle mesure.",
    nextYearForecastHelp: "Projection statistique pour l'annee suivante basee sur les tendances historiques - pas un resultat certain.",
    producerPriceHelp: "Prix producteur de la FAO, en USD par tonne, lorsque disponible. Non ajuste independamment du taux de change ou de l'inflation.",
    totalValueHelp: "Somme de l'indicateur selectionne pour tous les pays et produits actuellement inclus, pour la derniere annee.",
    countriesInScopeHelp: "Nombre de pays inclus par les filtres actuels.",
    productsInScopeHelp: "Nombre de produits inclus par les filtres actuels.",
    baselineProductionHelp: "Production de la derniere annee, sans choc hypothetique applique.",
    shockedProductionHelp: "Production apres application du pourcentage de choc selectionne sur l'annee de choc.",
    baselineSsrHelp: "Taux d'autosuffisance avant le choc hypothetique.",
    shockedSsrHelp: "Taux d'autosuffisance apres application du choc hypothetique.",
    supplyBalanceHelp: "Comment la production, les importations et les exportations se combinent pour former la consommation apparente de la derniere annee.",
    supplyBalanceFormula: "Production + Importations − Exportations = Consommation apparente",
    tradeVolumesHelp: "Quantite physique des importations et exportations chaque annee, en tonnes.",
    tradeValueHelp: "Valeur monetaire des importations et exportations chaque annee, en milliers USD - conversion propre a la FAO, non ajustee independamment du taux de change.",
    mapHelp: "Valeur de la derniere annee pour chaque pays inclus, representee geographiquement. Cliquez sur un pays pour y centrer les autres onglets.",
    noData: "Aucune donnee disponible pour cette selection.",
    forecastDisclaimer:
      "Projection statistique, pas un resultat certain - les resultats reels peuvent differer en raison de la meteo, des politiques, du marche ou de conflits.",
    generateMemo: "Generer le memo",
    faithfulness: "Fidelite du memo",
    llmUnavailablePrefix: "IA en direct indisponible",
    llmUnavailableFallbackNote: "le memo par modele est affiche a la place.",
    shockPct: "Choc de production (%)",
    shockYear: "Annee du choc",
    definitions: "Definitions",
    definitionsText: [
      "Taux d'autosuffisance = production / (production + importations - exportations) x 100",
      "Taux de dependance aux importations = importations / (production + importations - exportations) x 100",
      "Solde commercial net = importations - exportations (positif = importateur net)",
      "Les prix producteurs sont la conversion USD propre a la FAO, non ajustee independamment du change/inflation.",
    ],
    includeShock: "Inclure le scenario ci-dessous dans le memo",
    scenarioDisclaimerPrefix: "Scenario",
    footer:
      "Donnees : FAO. FAOSTAT. Sous licence CC BY-4.0. A des fins d'analyse et d'education - verifiez les unites et definitions avant toute decision reelle.",
    structuralBreaks: "Ruptures structurelles",
    historical: "Historique",
    forecastLabel: "Prevision",
    predictionInterval: "Intervalle de prediction",
    anomaly: "Anomalie",
    production: "Production",
    imports: "Importations",
    exports: "Exportations",
    baseline: "Reference",
    shocked: "Choc (hypothetique)",
    ssrUndefined:
      "Le taux d'autosuffisance est indefini a ce niveau de choc (la consommation apparente serait nulle ou negative).",
    ssrAboveHundredHelp:
      "Un taux superieur a 100% signifie que le pays a produit plus que sa consommation apparente cette annee-la, autrement dit qu'il etait exportateur net de ce produit.",
    sources: "Sources",
    untraceableFigures: "Chiffres non traces",
    none: "aucun",
    tabDashboard: "Tableau de bord",
    filters: "Filtres",
    focus: "Focus",
    year: "Periode",
    selectAll: "Tout selectionner",
    clear: "Effacer",
    totalValue: "Total",
    countriesInScope: "Pays inclus",
    productsInScope: "Produits inclus",
    byProductTitle: "Par produit",
    byCountryTitle: "Par pays",
    byYearTitle: "Evolution annuelle",
    other: "Autre",
    compareYearLabel: "Annee",
    shareOfTotal: "Part du total",
    productionTrendTitle: "Evolution de la production",
    tradeVolumesTitle: "Volumes commerciaux (importations vs exportations)",
    tradeValueTitle: "Valeur commerciale (importations vs exportations, 1000 USD)",
    noShock: "Aucun choc",
    currentShock: "Choc selectionne",
    sensitivityHelp:
      "Montre comment cet indicateur reagirait sur toute la plage de chocs de production possibles ; le point marque est votre selection actuelle.",
    supplyBalanceTitle: "Equilibre de l'offre",
    apparentConsumption: "Consommation apparente",
    netImporter: "Importateur net",
    netExporter: "Exportateur net",
    tradePosition: "Position commerciale",
    nextYearForecast: "Prevision annee suivante",
    producerPrice: "Prix producteur",
    riskWatchlistTitle: "Liste de surveillance - securite alimentaire",
    riskWatchlistHelp: "Chaque paire pays-produit du perimetre, classee par taux d'autosuffisance - la plus critique en premier. Cliquez une ligne pour la charger dans le simulateur ci-dessous.",
    statusCritical: "Critique",
    statusWatch: "A surveiller",
    statusHealthy: "Sain",
    simulateAction: "Simuler",
    tabDataExplorer: "Explorateur de donnees",
    dataExplorerHelp: "Chaque paire pays-produit du perimetre. Cliquez un en-tete de colonne pour trier.",
    mapTitle: "Ou c'est cultive",
  },
};

export function t(lang: Lang): Strings {
  return STRINGS[lang];
}

export function entityName(e: { name_en: string; name_fr: string }, lang: Lang): string {
  return lang === "fr" ? e.name_fr : e.name_en;
}
