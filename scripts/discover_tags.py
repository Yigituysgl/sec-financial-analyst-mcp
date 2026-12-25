"""List the us-gaap tags each company reports at fiscal year-end for its missing ratio inputs."""

import sys
from pathlib import Path

from coverage_audit import TICKERS

from sec_financial_analyst_mcp.services.companies import resolve_company
from sec_financial_analyst_mcp.services.facts import load_company_facts
from sec_financial_analyst_mcp.services.ratios import _annual_values, get_financial_ratios

# Broad name fragments, so the search finds tags we have not thought of yet.
KEYWORDS = {
    "Liabilities": ["Liabilities"],
    "StockholdersEquity": ["StockholdersEquity"],
    "InterestExpense": ["Interest"],
    "OperatingIncomeLoss": ["OperatingIncome"],
    "NetIncomeLoss": ["NetIncome", "ProfitLoss"],
    "CapitalExpenditure": ["PaymentsToAcquire", "PaymentsFor"],
    "LongTermDebt": ["Debt", "Notes"],
    "CashAndEquivalents": ["Cash"],
    "ShortTermInvestments": ["ShortTerm", "MarketableSecurities", "AvailableForSale"],
    "CommercialPaper": ["CommercialPaper", "ShortTermBorrowings"],
}


def missing_items(ticker: str, facts: dict) -> tuple[str | None, list[str]]:
    """Return the fiscal year-end and the ratio inputs the MCP could not find."""
    try:
        result = get_financial_ratios(ticker)
    except ValueError:
        ends = _annual_values(facts, "Assets")
        return (max(ends) if ends else None), ["StockholdersEquity"]
    items = [
        warning.split(" is not reported")[0]
        for warning in result.warnings
        if " is not reported" in warning
    ]
    return result.period_end, items


def discover(ticker: str) -> list[str]:
    facts = load_company_facts(resolve_company(ticker).cik)
    end, items = missing_items(ticker, facts)
    lines = [f"=== {ticker} ({end}) ==="]
    if end is None or not items:
        return lines + ["  nothing to discover"]
    tags = facts.get("facts", {}).get("us-gaap", {})
    for item in items:
        lines.append(f"  {item}:")
        for tag in sorted(tags):
            if any(word in tag for word in KEYWORDS[item]):
                entry = _annual_values(facts, tag).get(end)
                if entry is not None:
                    lines.append(f"    {tag} = {entry['val']:,.0f}")
    return lines


def main() -> None:
    tickers = sys.argv[1:] or TICKERS
    lines = [line for ticker in tickers for line in discover(ticker)]
    Path("tag_discovery.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote tag_discovery.txt for {len(tickers)} companies")


if __name__ == "__main__":
    main()
