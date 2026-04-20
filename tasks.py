from crewai import Task


class StockAnalysisTasks:

    def research(self, agent, company: str) -> Task:
        return Task(
            description=(
                f"Research **{company}** thoroughly. Use the news tool to pull "
                f"the latest headlines, price performance, and market sentiment. "
                f"Also run a web search for recent earnings surprises, analyst "
                f"upgrades/downgrades, or major corporate events. "
                f"Summarize your findings in clear bullet points."
            ),
            expected_output=(
                "A bullet-point research report covering: recent news, "
                "price trend (1-month & 3-month), market sentiment, "
                "analyst ratings, and any notable events."
            ),
            agent=agent,
        )

    def financial_analysis(self, agent, company: str) -> Task:
        return Task(
            description=(
                f"Pull the full financials for **{company}** using the stock "
                f"financials tool. Analyze: P/E ratio, EPS, revenue growth, "
                f"profit margins, debt-to-equity, free cash flow, and ROE. "
                f"Compare against industry norms and flag any red flags or "
                f"standout strengths. Cite actual numbers from the data."
            ),
            expected_output=(
                "A detailed financial analysis report with actual numbers: "
                "key ratios, YoY trends, balance sheet health, and commentary."
            ),
            agent=agent,
        )

    def sec_filings_analysis(self, agent, company: str) -> Task:
        return Task(
            description=(
                f"Use the SEC EDGAR tool to pull the latest 10-K, 10-Q, and "
                f"8-K filings for **{company}**. Identify: disclosed risks, "
                f"changes in management guidance, material events, or anything "
                f"investors should know that isn't in mainstream news."
            ),
            expected_output=(
                "A summary of the most recent SEC filings: form types, dates, "
                "key disclosures, risk factors, and any investor-relevant flags."
            ),
            agent=agent,
        )

    def investment_recommendation(self, agent, company: str) -> Task:
        return Task(
            description=(
                f"Based on the research report, financial analysis, and SEC "
                f"filing summary already gathered for **{company}**, write a "
                f"final investment recommendation. Include: a clear BUY / HOLD "
                f"/ SELL verdict, a 3-sentence executive summary, the core "
                f"investment thesis, top 3 risks, and a suggested time horizon."
            ),
            expected_output=(
                "Final report with: BUY/HOLD/SELL verdict, executive summary, "
                "investment thesis, top 3 risks, and time horizon."
            ),
            agent=agent,
        )