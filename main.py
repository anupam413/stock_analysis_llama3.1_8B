import os
import time
import yfinance as yf
from dotenv import load_dotenv
from crewai import Crew, Process, Task
from agents import StockAnalysisAgents
from tasks import StockAnalysisTasks

load_dotenv()


def step_callback(step_output):
    """Pause after every single LLM call."""
    print("⏳ Cooling down 20s...")
    time.sleep(20)


def safe_run_crew(crew: Crew, pause: int = 60) -> str:
    """
    Run a single-task crew with retry logic.
    Retries up to 8 times with increasing waits.
    """
    for attempt in range(1, 9):
        try:
            return crew.kickoff()
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                # Parse the wait time from the error if available
                wait = pause * attempt
                try:
                    # Groq error message contains "try again in Xs"
                    import re
                    match = re.search(r"try again in (\d+\.?\d*)s", err.lower())
                    if match:
                        wait = max(int(float(match.group(1))) + 5, wait)
                except Exception:
                    pass
                print(f"\n⚠️  Rate limit hit. Waiting {wait}s (attempt {attempt}/8)...")
                time.sleep(wait)
            else:
                raise   # not a rate limit — raise immediately
    raise RuntimeError("Max retries reached for this task.")


def resolve_ticker(user_input: str) -> tuple[str, str]:
    user_input = user_input.strip().upper()
    try:
        stock = yf.Ticker(user_input)
        name  = stock.info.get("longName") or stock.info.get("shortName")
        if name:
            return user_input, name
    except Exception:
        pass
    try:
        results = yf.Search(user_input.lower(), max_results=1)
        quotes  = results.quotes
        if quotes:
            ticker = quotes[0]["symbol"]
            name   = quotes[0].get("longname") or quotes[0].get("shortname") or ticker
            return ticker, name
    except Exception:
        pass
    return user_input, user_input


def run_stock_analysis(user_input: str):
    ticker, company_name = resolve_ticker(user_input)

    print(f"\n{'='*60}")
    print(f"  🤖 CrewAI Stock Analysis — Llama 3.1-8B via Groq")
    print(f"  Company : {company_name}  |  Ticker: {ticker}")
    print(f"{'='*60}\n")

    agents_obj = StockAnalysisAgents()
    tasks_obj  = StockAnalysisTasks()

    research_analyst   = agents_obj.research_analyst()
    financial_analyst  = agents_obj.financial_analyst()
    investment_advisor = agents_obj.investment_advisor()

    # ── Define all 4 tasks ───────────────────────────────────────────────────
    t1 = tasks_obj.research(research_analyst,             f"{company_name} ({ticker})")
    t2 = tasks_obj.financial_analysis(financial_analyst,   ticker)
    t3 = tasks_obj.sec_filings_analysis(financial_analyst, ticker)
    t4 = tasks_obj.investment_recommendation(investment_advisor, f"{company_name} ({ticker})")

    all_tasks   = [t1, t2, t3, t4]
    task_names  = ["Research", "Financial Analysis", "SEC Filings", "Investment Recommendation"]
    all_agents  = [research_analyst, financial_analyst, financial_analyst, investment_advisor]
    results     = []

    # ── Run each task in its own mini-crew with a pause between them ─────────
    for i, (task, name, agent) in enumerate(zip(all_tasks, task_names, all_agents)):
        print(f"\n{'─'*60}")
        print(f"  📌 Task {i+1}/4: {name}")
        print(f"{'─'*60}")

        # Pass context from previous tasks
        if results:
            task.context = [all_tasks[j] for j in range(i)]

        mini_crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True,
            step_callback=step_callback,
        )

        try:
            result = safe_run_crew(mini_crew, pause=45)
            results.append(str(result))
            print(f"\n✅ Task {i+1} done.")
        except RuntimeError as e:
            print(f"\n❌ Task {i+1} failed after max retries: {e}")
            results.append(f"[Task {name} could not complete due to rate limits]")

        # Pause between tasks (not after the last one)
        if i < len(all_tasks) - 1:
            print(f"\n⏸️  Pausing 60s before next task to reset rate limit window...")
            time.sleep(60)

    # ── Print final report ───────────────────────────────────────────────────
    final_report = "\n\n".join(
        f"=== {name} ===\n{res}"
        for name, res in zip(task_names, results)
    )

    print("\n" + "="*60)
    print("📊 FINAL INVESTMENT REPORT")
    print("="*60)
    print(final_report)

    filename = f"{ticker}_report.txt"
    with open(filename, "w") as f:
        f.write(f"Company: {company_name} ({ticker})\n\n{final_report}")
    print(f"\n✅ Report saved to {filename}")


if __name__ == "__main__":
    user_input = input("Enter company name or ticker (e.g. Apple or AAPL): ").strip()
    run_stock_analysis(user_input)