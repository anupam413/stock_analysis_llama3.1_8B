import yfinance as yf
import requests
# from langchain.tools import tool
from crewai.tools import tool


class FinancialTools:

    @tool("Get stock financials and key metrics")
    def get_stock_financials(ticker: str) -> str:
        """
        Fetches income statement, balance sheet, cash flow,
        and key ratios for a given stock ticker using yfinance.
        Input must be a valid stock ticker symbol e.g. AAPL, NVDA, TSLA.
        """
        try:
            stock = yf.Ticker(ticker)
            info  = stock.info

            key_metrics = {
                "Company Name":      info.get("longName", "N/A"),
                "Sector":            info.get("sector", "N/A"),
                "Market Cap":        info.get("marketCap", "N/A"),
                "P/E Ratio":         info.get("trailingPE", "N/A"),
                "Forward P/E":       info.get("forwardPE", "N/A"),
                "EPS (TTM)":         info.get("trailingEps", "N/A"),
                "Revenue (TTM)":     info.get("totalRevenue", "N/A"),
                "Profit Margin":     info.get("profitMargins", "N/A"),
                "Debt to Equity":    info.get("debtToEquity", "N/A"),
                "Return on Equity":  info.get("returnOnEquity", "N/A"),
                "Free Cash Flow":    info.get("freeCashflow", "N/A"),
                "52-Week High":      info.get("fiftyTwoWeekHigh", "N/A"),
                "52-Week Low":       info.get("fiftyTwoWeekLow", "N/A"),
                "Analyst Recommend": info.get("recommendationKey", "N/A"),
            }

            financials = stock.financials
            fin_str    = financials.to_string() if not financials.empty else "Not available"

            balance = stock.balance_sheet
            bal_str = balance.to_string() if not balance.empty else "Not available"

            cashflow  = stock.cashflow
            cash_str  = cashflow.to_string() if not cashflow.empty else "Not available"

            return f"""
=== KEY METRICS ===
{chr(10).join(f"{k}: {v}" for k, v in key_metrics.items())}

=== INCOME STATEMENT (Annual) ===
{fin_str[:3000]}

=== BALANCE SHEET ===
{bal_str[:2000]}

=== CASH FLOW ===
{cash_str[:2000]}
"""
        except Exception as e:
            return f"Error fetching financials for {ticker}: {str(e)}"


    @tool("Get recent stock news and price history")
    def get_stock_news_and_price(ticker: str) -> str:
        """
        Fetches the latest news headlines and recent price
        performance for a given stock ticker.
        Input must be a valid stock ticker symbol e.g. AAPL, NVDA.
        """
        try:
            stock    = yf.Ticker(ticker)
            news     = stock.news or []
            news_str = ""

            for item in news[:8]:
                content  = item.get("content", {})
                title    = content.get("title", "No title")
                summary  = content.get("summary", "")
                news_str += f"- {title}\n  {summary[:200]}\n\n"

            hist = stock.history(period="3mo")
            if not hist.empty:
                latest_close  = hist["Close"].iloc[-1]
                month_ago     = hist["Close"].iloc[-21] if len(hist) > 21 else hist["Close"].iloc[0]
                price_change  = ((latest_close - month_ago) / month_ago) * 100
                price_summary = (
                    f"Current Price : ${latest_close:.2f}\n"
                    f"1-Month Change: {price_change:+.2f}%\n"
                    f"3-Month High  : ${hist['High'].max():.2f}\n"
                    f"3-Month Low   : ${hist['Low'].min():.2f}\n"
                    f"Avg Volume    : {int(hist['Volume'].mean()):,}"
                )
            else:
                price_summary = "Price history not available."

            return f"""
=== RECENT NEWS ===
{news_str if news_str else "No news found."}

=== PRICE PERFORMANCE ===
{price_summary}
"""
        except Exception as e:
            return f"Error fetching news/price for {ticker}: {str(e)}"


    @tool("Get SEC filings from EDGAR (free, no API key)")
    def get_sec_filings(ticker: str) -> str:
        """
        Fetches the latest SEC filings (10-K, 10-Q, 8-K) for a company
        directly from SEC EDGAR — completely free, no API key required.
        Input must be a valid stock ticker symbol e.g. AAPL, MSFT.
        """
        try:
            headers    = {"User-Agent": "StockAnalysisBot research@example.com"}
            search_url = (
                f"https://efts.sec.gov/LATEST/search-index?"
                f"q=%22{ticker}%22&forms=10-K,10-Q,8-K"
                f"&dateRange=custom&startdt=2024-01-01"
            )
            resp = requests.get(search_url, headers=headers, timeout=10)

            if resp.status_code != 200:
                return f"EDGAR returned status {resp.status_code}"

            hits = resp.json().get("hits", {}).get("hits", [])[:6]

            if not hits:
                return f"No recent SEC filings found for {ticker} on EDGAR."

            filings_str = ""
            for h in hits:
                src         = h.get("_source", {})
                form_type   = src.get("form_type", "N/A")
                filed_at    = src.get("file_date", "N/A")
                entity      = src.get("entity_name", "N/A")
                filings_str += f"  Form: {form_type} | Filed: {filed_at} | Entity: {entity}\n"

            return f"""
=== RECENT SEC FILINGS (via EDGAR) ===
Ticker : {ticker.upper()}
{filings_str}
Full filings: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&company={ticker}&type=10-K
"""
        except Exception as e:
            return f"Error fetching SEC filings for {ticker}: {str(e)}"