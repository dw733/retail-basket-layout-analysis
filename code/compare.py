"""Compare fixed slots and identical held-out baskets under several slot assignments."""

from pathlib import Path
import json, sqlite3, random, math
from collections import Counter
from layout import ROOT, load_lines, choose_products, baskets

SLOTS = [
    (1, 1),
    (2, 1),
    (4, 1),
    (5, 1),
    (1, 3),
    (2, 3),
    (4, 3),
    (5, 3),
    (1, 5),
    (2, 5),
    (4, 5),
    (5, 5),
]


def distance(items, layout):
    # Fixed serpentine picking policy, returning to staging.
    points = sorted(
        [layout[c] for c in items],
        key=lambda p: (p[0], (-1 if p[0] % 2 == 0 else 1) * p[1]),
    )
    return sum(
        abs(x - a) * 4 + abs(y - b) * 2
        for (x, y), (a, b) in zip([(0, 0)] + points, points + [(0, 0)])
    )


def run():
    df = load_lines(ROOT / "data/raw/Online Retail.xlsx")
    early = df[df.InvoiceDate < "2011-09-01"]
    later = df[df.InvoiceDate >= "2011-09-01"]
    bags = baskets(early)
    freq = Counter(c for bag in bags for c in bag)
    codes = choose_products(bags)
    codes += [c for c in sorted(freq, key=lambda c: (-freq[c], c)) if c not in codes][
        :7
    ]
    with sqlite3.connect(":memory:") as con:
        early[early.StockCode.isin(codes)][
            ["InvoiceNo", "StockCode"]
        ].drop_duplicates().to_sql("basket", con, index=False)
        pairs = con.execute(
            """SELECT a.StockCode,b.StockCode,count(*) AS together FROM basket a
        JOIN basket b ON a.InvoiceNo=b.InvoiceNo AND a.StockCode < b.StockCode
        GROUP BY a.StockCode,b.StockCode ORDER BY together DESC,1,2"""
        ).fetchall()
    affinity = {(a, b): n for a, b, n in pairs}
    popular = sorted(codes, key=lambda c: (-freq[c], c))
    slots = sorted(SLOTS, key=lambda p: (2 * p[0] + p[1], p))
    grouped = {}
    for c in popular:

        def score(p):
            return sum(
                affinity.get(tuple(sorted([c, d])), 0)
                * (2 * abs(p[0] - a) + abs(p[1] - b))
                for d, (a, b) in grouped.items()
            )

        grouped[c] = min((p for p in slots if p not in grouped.values()), key=score)
    test = later[later.StockCode.isin(codes)]
    counts = Counter(tuple(sorted(b)) for b in baskets(test))
    units = test.groupby("StockCode").Quantity.sum().to_dict()

    def measure(layout):
        pick = sum(distance(b, layout) * n for b, n in counts.items())
        # Start full, then replenish from staging after each 48 units.
        extra = sum(
            max(0, math.ceil(units.get(c, 0) / 48) - 1) * distance([c], layout)
            for c in codes
        )
        return [int(pick), int(extra)]

    rng = random.Random(42)
    random_runs = [
        measure(dict(zip(popular, rng.sample(slots, 12)))) for _ in range(100)
    ]
    ranked = dict(zip(popular, slots))
    result = dict(
        baskets=sum(counts.values()),
        codes=popular,
        layouts=[ranked, grouped],
        scores=[measure(ranked), measure(grouped)],
        random=random_runs,
        pairs=pairs,
    )
    (ROOT / "comparison.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    run()
