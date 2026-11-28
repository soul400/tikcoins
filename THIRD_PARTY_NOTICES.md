# THIRD-PARTY OPEN-SOURCE NOTICES & ATTRIBUTIONS
## GLOBAL FX INTELLIGENCE & CRASH MONITOR
**Date of Document:** 2026-11-20

This project incorporates, adapts, or references components from the following open-source projects under their respective licenses:

---

### 1. Annexare Countries Dataset
* **Project Name:** Countries
* **GitHub Repository:** [https://github.com/annexare/Countries](https://github.com/annexare/Countries)
* **License:** MIT License
* **Usage & Location:** Integrated into `src/database/seed_data.py` and global reference datasets to ensure 100% coverage of all 195+ sovereign countries, territories, ISO Alpha-2/Alpha-3 codes, capital cities, and primary currencies.
* **Security & Performance Considerations:** Static JSON reference data; zero runtime execution risk.

---

### 2. Datasets Country Codes
* **Project Name:** Country Codes (Core Datasets)
* **GitHub Repository:** [https://github.com/datasets/country-codes](https://github.com/datasets/country-codes)
* **License:** Open Data Commons Public Domain Dedication and License (PDDL)
* **Usage & Location:** Reference cross-validation for official ISO 3166-1 alpha-2, alpha-3, numeric codes, and ITU/UN standard country names.

---

### 3. Datasets Currency Codes (ISO 4217)
* **Project Name:** Currency Codes (Core Datasets)
* **GitHub Repository:** [https://github.com/datasets/currency-codes](https://github.com/datasets/currency-codes)
* **License:** Open Data Commons Public Domain Dedication and License (PDDL)
* **Usage & Location:** Verification of standard ISO 4217 three-letter currency identifiers, currency names in English/Arabic, minor units, and historical currency codes (e.g. ZWL vs ZWG).

---

### 4. Fawaz Ahmed Exchange API
* **Project Name:** Currency Exchange API
* **GitHub Repository:** [https://github.com/fawazahmed0/exchange-api](https://github.com/fawazahmed0/exchange-api)
* **License:** MIT License
* **Evaluation Status:** Adopted as a secondary daily historical reference source.
* **Freshness Constraint:** Explicitly documented as a daily aggregated reference feed (NOT intraday real-time or parallel black-market).

---

### 5. Apache ECharts
* **Project Name:** Apache ECharts
* **GitHub Repository:** [https://github.com/apache/echarts](https://github.com/apache/echarts)
* **License:** Apache License 2.0
* **Usage & Location:** High-performance canvas/WebGL rendering engine for financial time-series, multi-series depreciation histograms, interactive spread comparisons, and geo-heat risk globe visualization.

---

### 6. ECharts for React
* **Project Name:** echarts-for-react
* **GitHub Repository:** [https://github.com/hustcc/echarts-for-react](https://github.com/hustcc/echarts-for-react)
* **License:** MIT License
* **Usage & Location:** React lifecycle wrapper for rendering ECharts components within Next.js / React dashboards with responsive auto-resizing.

---

### 7. TanStack Table
* **Project Name:** TanStack Table (v8)
* **GitHub Repository:** [https://github.com/TanStack/table](https://github.com/TanStack/table)
* **License:** MIT License
* **Usage & Location:** Headless data grid engine for currency tables, supporting multi-column sorting, search, regime/status filtering, and zero-overhead pagination.

---

### 8. React Simple Maps & TopoJSON World
* **Project Name:** React Simple Maps & World Atlas TopoJSON
* **GitHub Repository:** [https://github.com/zcreativelabs/react-simple-maps](https://github.com/zcreativelabs/react-simple-maps) | [https://github.com/topojson/world-atlas](https://github.com/topojson/world-atlas)
* **License:** MIT License & BSD 3-Clause
* **Usage & Location:** Geographic projection and interactive SVG risk map rendering country-level crisis hotspots and monitoring coverage.
