# RetailFlow basket and layout analysis

The original Durham College Data Visualization group project is by Mohamed Barakat, Ahmed Barakat, Hasan Syed and Hoang Anh Nguyen. Mohamed led the story and contributed product-pair ranking and attachment analysis.

[**Compare layouts**](https://dw733.github.io/applied-data-science-portfolio/retail.html) · [Download HTML](https://github.com/dw733/retail-basket-layout-analysis/raw/refs/heads/main/explore.html)

![RetailFlow basket and layout analysis interactive preview](preview.png)

Does placing frequently paired products together still help when every layout has the same shelf locations? In a 12-product simulation across **2,320 later orders**, paired placement reduced modelled travel by **2.21%** versus popularity placement, including refill trips.

Run `python code/compare.py` after fetching the workbook. The [comparison](comparison.json) uses a SQL self-join on distinct invoice items, 100 seeded random layouts and one fixed aisle traversal rule. Each slot starts with 48 units. A refill is a return trip to staging. Product sizes and real travel paths are unknown. This is separate from the original five-item experiment, which also changed the distance to staging.

[![Project checks](https://github.com/dw733/retail-basket-layout-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/dw733/retail-basket-layout-analysis/actions/workflows/tests.yml)

The portfolio extension asks what the basket pattern would mean under explicit warehouse-layout assumptions. It selects five co-ordered products using January–August invoices, then compares fixed layouts on September–November invoices.

## Explore the layout experiment

Download or clone the repository and open [layout.html](layout.html). Change aisle spacing, bay spacing and zone capacity. The same later baskets are used for both layouts. A zone with fewer than five slots blocks the simulated result.

Discovery and confirmation support/lift stay visible beside the layout assumptions. Coordinates are illustrative. Routes include only the selected products and return to staging; they omit all other products, rack obstacles and cross-aisle constraints.

**Distance changes are calculated simulations. No real picking time, labour saving or accuracy improvement has been measured.**

## Reproduce the analysis

The source is the [UCI Online Retail dataset](https://doi.org/10.24432/C5BW33). The download helper verifies the archive and workbook checksums against the recorded manifest before saving the workbook under `data/raw/`. A matching cached file is reused.

```bash
# From the repository root:
python -m pip install -r requirements.txt
python scripts/fetch_data.py
python code/layout.py
python code/analysis.py
```

The layout command rebuilds the interactive simulation. The final command rebuilds the original basket analysis and charts. Its source manifest now initialises from the actual workbook, so a fresh checkout no longer depends on a missing private manifest.

```bash
cd code
python -m unittest -v
```

[Layout evidence](data/derived/layout_evidence.json) · [Dataset attribution](data/NOTICE.md) · [Original group report](Coursework-Report.txt)

![Anchor and companion product relationships](charts/03_companions.svg)

## The next useful measurement

A real pilot needs measured travel paths, item dimensions, replenishment and storage constraints. A controlled comparison should then measure pick time and errors while accounting for order mix. The layout simulator makes those missing assumptions visible instead of turning basket co-occurrence into an unsupported savings claim.

[Verification record](docs/VERIFICATION.md) · [Code walkthrough](docs/INTERVIEW_GUIDE.md)

Group coursework with an individual extension. AI assistance used for development and documentation.
