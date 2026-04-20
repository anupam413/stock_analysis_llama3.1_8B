import os
from dotenv import load_dotenv
from crewai import Agent, LLM
from crewai_tools import SerperDevTool
from tools.financial_tools import FinancialTools

load_dotenv()

llm = LLM(
    model="groq/llama-3.1-8b-instant",
    api_key=os.environ["GROQ_API_KEY"],
    temperature=0.7,
    max_tokens=512,
    num_retries=5,          # ← litellm retries automatically on 429
    request_timeout=120,    # ← wait up to 2 mins per request
)

search_tool     = SerperDevTool()
financials_tool = FinancialTools.get_stock_financials
news_tool       = FinancialTools.get_stock_news_and_price
sec_tool        = FinancialTools.get_sec_filings


class StockAnalysisAgents:

    def research_analyst(self) -> Agent:
        return Agent(
            role="Staff Research Analyst",
            goal="Uncover the latest news, sentiment, and developments for a given stock",
            backstory=(
                "Known as the BEST research analyst, you excel at gathering "
                "real-world news, price trends, and market sentiment to surface "
                "what truly matters for investors."
            ),
            verbose=True,
            llm=llm,
            tools=[search_tool, news_tool],
            max_iter=3,
        )

    def financial_analyst(self) -> Agent:
        return Agent(
            role="The Best Financial Analyst",
            goal="Deliver in-depth financial analysis using real data from yfinance and SEC EDGAR",
            backstory=(
                "A seasoned financial analyst with deep expertise in reading "
                "income statements, balance sheets, cash flow, and SEC filings "
                "to identify investment opportunities and risks."
            ),
            verbose=True,
            llm=llm,
            tools=[financials_tool, sec_tool],
            max_iter=3,
        )

    def investment_advisor(self) -> Agent:
        return Agent(
            role="Private Investment Advisor",
            goal="Synthesize all research into a clear BUY / HOLD / SELL recommendation",
            backstory=(
                "Renowned for holistic, data-driven investment advice combining "
                "fundamentals, sentiment, and SEC disclosures into actionable "
                "recommendations clients trust."
            ),
            verbose=True,
            llm=llm,
            tools=[search_tool, news_tool],
            max_iter=3,
        )