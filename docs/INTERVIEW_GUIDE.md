# Explain the basket and layout experiment

The original coursework is a group project. Keep the attribution in the README and distinguish that work from the later portfolio extension.

Read the project in this order:

1. `scripts/fetch_data.py` downloads the public UCI workbook and checks both source hashes. The raw workbook is kept out of Git.
2. `code/layout.py` removes unsuitable purchase lines, makes one set of products per invoice, and selects the five-product candidate using January through August only.
3. `pair_evidence` checks the fixed product relationships on September through November invoices. Support is a share of invoices; lift compares observed co-occurrence with independent occurrence.
4. `route` computes a shortest illustrative return-to-staging route for the selected products. `simulate` applies the same later baskets and distance assumptions to both layouts.
5. `code/analysis.py` rebuilds the original basket summaries and charts. The interactive report shows the layout assumptions and evidence separately.

Explain why purchased quantity does not make one invoice count multiple times toward pair support, why selecting products on the later invoices would weaken the comparison, and why insufficient zone capacity blocks a simulated result.

The coordinates and movement rules are assumptions. A calculated route reduction is not measured picking-time improvement, labour savings or workplace validation. A real pilot would need the full order mix, physical paths, item dimensions and observed timing and error data.
