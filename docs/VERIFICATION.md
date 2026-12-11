# Verification

Checked on December 11, 2026 with Python 3.12.

## Automated tests

`python -m unittest discover -s code -v`: **4 tests passed**.

## Run and interaction checks

- python scripts/fetch_data.py: downloaded the public UCI archive and verified its archive and workbook hashes.
- python code/layout.py: rebuilt the layout report from the verified workbook.
- python code/analysis.py: rebuilt the original basket summaries and charts.
- JavaScript DOM checks: insufficient capacity blocks the simulation; restoring five slots restores the result.

Interface interactions were checked with a JavaScript DOM runtime against the actual pages and running APIs. This checks controls and application logic; it does not establish native browser layout or rendering.
