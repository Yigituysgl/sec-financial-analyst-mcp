"""Report which ratio inputs are missing for a sample of non-financial companies."""

from collections import Counter

from sec_financial_analyst_mcp.services.ratios import get_financial_ratios

# Banks and insurers use a different balance sheet, so the sample covers other sectors only.
TICKERS = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "META",
    "NVDA",
    "TSLA",
    "ORCL",
    "ADBE",
    "CSCO",
    "INTC",
    "JNJ",
    "PFE",
    "KO",
    "PEP",
    "WMT",
    "PG",
    "HD",
    "MCD",
    "NKE",
    "XOM",
    "CVX",
    "CAT",
    "BA",
    "DIS",
]


def main() -> None:
    missing: Counter[str] = Counter()
    for ticker in TICKERS:
        try:
            result = get_financial_ratios(ticker)
        except ValueError as error:
            print(f"{ticker}: {error}")
            continue
        items = [
            warning.split(" is not reported")[0]
            for warning in result.warnings
            if " is not reported" in warning
        ]
        missing.update(items)
        print(f"{ticker} ({result.period_end}): {', '.join(items) or 'complete'}")

    print()
    print("Missing items across the sample:", missing.most_common())


if __name__ == "__main__":
    main()
