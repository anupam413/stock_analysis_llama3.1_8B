# 📈 AI-Powered Stock Analysis with CrewAI & Llama

> A multi-agent AI system that autonomously researches, analyzes, and delivers investment recommendations for any publicly traded company — powered by CrewAI, Llama 3.1 (via Groq), yfinance, and SEC EDGAR.

---

## 📌 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Agents](#agents)
- [Tasks](#tasks)
- [Tools](#tools)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Sample Output](#sample-output)
- [Rate Limit Handling](#rate-limit-handling)
- [Known Issues](#known-issues)
- [Future Improvements](#future-improvements)
- [Acknowledgements](#acknowledgements)

---

## Overview

This project is a **final project for Agentic AI**, built on top of the [CrewAI stock analysis example](https://github.com/crewAIInc/crewAI-examples/tree/main/crews/stock_analysis) with the following key modifications:

- ✅ Replaced **GPT-3.5/GPT-4** with **Llama 3.1-8B** (via Groq) — open source LLM
- ✅ Replaced **sec-api.io** (paid) with **SEC EDGAR** (free, no API key)
- ✅ Replaced **browser scraping tools** with **yfinance** for financial data
- ✅ Added **intelligent rate limit handling** with automatic retries and backoff
- ✅ Tasks run in **isolated mini-crews** so a failure in one doesn't crash others

The system uses three autonomous AI agents that collaborate sequentially to produce a complete investment report — including news research, financial ratio analysis, SEC filing review, and a final BUY/HOLD/SELL recommendation.

---

## Architecture

```
User Input (company name or ticker)
          │
          ▼
  ┌───────────────┐
  │   main.py     │  ← resolves ticker, orchestrates crew
  └───────┬───────┘
          │
          ▼
  ┌─────────────────────────────────────────────┐
  │               CrewAI Crew                   │
  │  (Sequential Process — 4 tasks in order)    │
  │                                             │
  │  Task 1: Research          → Agent 1        │
  │  Task 2: Financial Analysis→ Agent 2        │
  │  Task 3: SEC Filings       → Agent 2        │
  │  Task 4: Recommendation    → Agent 3        │
  └──────────────┬──────────────────────────────┘
                 │
                 ▼
  ┌──────────────────────────────┐
  │         LLM Backend          │
  │  Llama 3.1-8B via Groq API  │
  └──────────────────────────────┘
                 │
                 ▼
  ┌──────────────────────────────┐
  │           Tools              │
  │  • SerperDev (web search)   │
  │  • yfinance (financials)    │
  │  • SEC EDGAR (filings)      │
  └──────────────────────────────┘
                 │
                 ▼
       {TICKER}_report.txt
```

---

## Agents

The system uses **3 specialized AI agents**, each with a distinct role, goal, and toolset:

### 🔍 Agent 1 — Staff Research Analyst
| Field | Detail |
|---|---|
| **Role** | Staff Research Analyst |
| **Goal** | Uncover latest news, sentiment, and market developments |
| **Tools** | SerperDev (web search), yfinance news & price |
| **Tasks** | Research, Investment Recommendation |

Responsible for gathering real-world news, analyst ratings, price performance, and market sentiment. Uses Google Search via Serper and yfinance's news feed to stay current.

---

### 📊 Agent 2 — Financial Analyst
| Field | Detail |
|---|---|
| **Role** | The Best Financial Analyst |
| **Goal** | In-depth financial analysis from real data |
| **Tools** | yfinance financials, SEC EDGAR filings |
| **Tasks** | Financial Analysis, SEC Filings Analysis |

Pulls and interprets income statements, balance sheets, cash flow reports, and SEC filings (10-K, 10-Q, 8-K) directly from yfinance and EDGAR — no paid API required.

---

### 💼 Agent 3 — Private Investment Advisor
| Field | Detail |
|---|---|
| **Role** | Private Investment Advisor |
| **Goal** | Synthesize all findings into a BUY/HOLD/SELL verdict |
| **Tools** | SerperDev (web search), yfinance news & price |
| **Tasks** | Investment Recommendation |

Acts as the senior decision-maker. Reads outputs from Agents 1 and 2 and produces a final, structured investment recommendation with thesis, risks, and time horizon.

---

## Tasks

Tasks run **sequentially**, each passing context to the next:

| # | Task | Agent | Data Source |
|---|---|---|---|
| 1 | **Research** | Research Analyst | Serper + yfinance news |
| 2 | **Financial Analysis** | Financial Analyst | yfinance financials |
| 3 | **SEC Filings Analysis** | Financial Analyst | SEC EDGAR (free) |
| 4 | **Investment Recommendation** | Investment Advisor | All prior task outputs |

Each task is run in its own isolated mini-crew so a rate limit failure on one task doesn't abort the entire run.

---

## Tools

### 1. `SerperDevTool` — Web Search
- Provider: [serper.dev](https://serper.dev)
- Free tier: **2,500 queries** (no credit card)
- Used for: Google Search results on company news, analyst opinions, macro trends

### 2. `get_stock_financials` — yfinance Financials
- Provider: Yahoo Finance (via `yfinance` library)
- Cost: **Completely free**
- Returns: P/E ratio, EPS, revenue, profit margins, debt-to-equity, ROE, free cash flow, 52-week range, income statement, balance sheet, cash flow

### 3. `get_stock_news_and_price` — yfinance News & Price
- Provider: Yahoo Finance (via `yfinance` library)
- Cost: **Completely free**
- Returns: Latest 8 news headlines with summaries, 3-month price history, 1-month % change, volume

### 4. `get_sec_filings` — SEC EDGAR
- Provider: [efts.sec.gov](https://efts.sec.gov) (U.S. Government API)
- Cost: **Completely free, no API key**
- Returns: Latest 10-K, 10-Q, 8-K filings with dates and entity info

---

## Tech Stack

| Component | Technology |
|---|---|
| **Agent Framework** | [CrewAI](https://crewai.com) v1.14+ |
| **LLM** | Llama 3.1-8B-Instant via [Groq](https://groq.com) |
| **LLM Backend** | LiteLLM (built into CrewAI) |
| **Financial Data** | [yfinance](https://pypi.org/project/yfinance/) |
| **SEC Filings** | [SEC EDGAR API](https://efts.sec.gov) |
| **Web Search** | [Serper.dev](https://serper.dev) |
| **Environment** | Python 3.11, Conda |
| **Config** | python-dotenv |

---

## Project Structure

```
stock_analysis/
│
├── .env                        # API keys (never commit this)
├── .gitignore                  # Excludes .env, venv, __pycache__
├── requirements.txt            # Python dependencies
│
├── main.py                     # Entry point — orchestrates the full crew
├── agents.py                   # Agent definitions with LLM and tools
├── tasks.py                    # Task definitions with descriptions
│
└── tools/
    ├── __init__.py             # Makes tools/ a Python package
    └── financial_tools.py      # yfinance + EDGAR custom tools
```

---

## Prerequisites

- Python **3.11** (3.12+ has compatibility issues with CrewAI ecosystem)
- Conda (recommended) or virtualenv
- A free [Groq API key](https://console.groq.com)
- A free [Serper API key](https://serper.dev)
- Internet access for API calls

---

## Installation

### Step 1 — Clone the base repo and navigate to the project

```bash
git clone https://github.com/crewAIInc/crewAI-examples.git
cd crewAI-examples/crews/stock_analysis
```

### Step 2 — Remove the original source files

```bash
rm -rf src pyproject.toml poetry.lock
```

### Step 3 — Create and activate a Conda environment

```bash
conda create -n stock_analysis python=3.11 -y
conda activate stock_analysis
```

### Step 4 — Create the project file structure

```bash
mkdir tools
touch tools/__init__.py
```

### Step 5 — Create all project files

Create the following files as described in the [Configuration](#configuration) and [Usage](#usage) sections:
- `requirements.txt`
- `.env`
- `tools/financial_tools.py`
- `agents.py`
- `tasks.py`
- `main.py`

### Step 6 — Install dependencies

```bash
conda install setuptools -y
pip install --upgrade pip
pip install -r requirements.txt
```

### `requirements.txt`

```txt
crewai
crewai-tools
python-dotenv
yfinance
requests
```

---

## Configuration

### `.env` file

Create a `.env` file in the project root:

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SERPER_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### Getting your API keys

**Groq API Key (free):**
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up — no credit card required
3. Navigate to **API Keys** → **Create API Key**
4. Copy the key starting with `gsk_`

**Serper API Key (free — 2,500 queries):**
1. Go to [serper.dev](https://serper.dev)
2. Sign up free
3. Your API key is shown on the dashboard immediately

> ⚠️ Never commit your `.env` file to Git. Add it to `.gitignore`.

### `.gitignore`

```gitignore
.env
__pycache__/
*.pyc
*.pyo
venv/
*.egg-info/
*_report.txt
.DS_Store
```

---

## Usage

### Run the analysis

```bash
conda activate stock_analysis
python main.py
```

You will be prompted:

```
Enter company name or ticker (e.g. Apple or AAPL):
```

Both formats are accepted:

```bash
# By ticker
AAPL

# By company name
Apple
NVIDIA
Tesla
Microsoft
```

The system automatically resolves company names to their ticker symbols using yfinance.

### Output

The program prints live agent activity to the terminal and saves the final report to a text file:

```
AAPL_report.txt
NVDA_report.txt
TSLA_report.txt
```

---

## Sample Output

```
============================================================
  🤖 CrewAI Stock Analysis — Llama 3.1-8B via Groq
  Company : Apple Inc.  |  Ticker: AAPL
============================================================

─────────────────────────────────────────────
  📌 Task 1/4: Research
─────────────────────────────────────────────
[Research Analyst]: Searching for latest AAPL news...
⏳ Cooling down 20s...
✅ Task 1 done.
⏸️  Pausing 60s before next task...

─────────────────────────────────────────────
  📌 Task 2/4: Financial Analysis
─────────────────────────────────────────────
[Financial Analyst]: Fetching financials for AAPL...
...

============================================================
📊 FINAL INVESTMENT REPORT
============================================================

=== Research ===
• Apple reported Q4 2024 earnings of $1.64 EPS, beating estimates...
• Services revenue grew 12% YoY to $24.2B...
• Analyst consensus: 28 Buy, 9 Hold, 2 Sell...

=== Financial Analysis ===
• P/E Ratio: 28.4x (vs industry avg 24.1x — slight premium)
• Revenue TTM: $391B | Profit Margin: 26.4%
• Free Cash Flow: $111B | Debt/Equity: 1.87...

=== SEC Filings ===
• Form: 10-K | Filed: 2024-11-01 | Entity: Apple Inc.
• Form: 10-Q | Filed: 2025-02-05 | Entity: Apple Inc.
• Key risk disclosed: China revenue concentration (~17% of total)...

=== Investment Recommendation ===
VERDICT: BUY

Executive Summary: Apple continues to demonstrate strong fundamentals
with consistent free cash flow generation and growing Services revenue.
Despite a premium valuation, the company's ecosystem lock-in and AI
integration roadmap support a long-term bullish thesis.

Investment Thesis: Services segment growth offsets hardware cyclicality.
Top 3 Risks: (1) China geopolitical risk, (2) Antitrust regulation,
(3) AI monetization uncertainty.
Time Horizon: 12–18 months.

✅ Report saved to AAPL_report.txt
```

---

## Rate Limit Handling

The Groq free tier has a limit of **6,000 tokens per minute** for Llama 3.1-8B. The project handles this with a multi-layer strategy:

| Layer | Mechanism | Effect |
|---|---|---|
| **LLM level** | `num_retries=5` + `request_timeout=120` | LiteLLM auto-retries on 429 |
| **Step level** | `step_callback` sleeps 20s after every LLM call | Spreads token usage over time |
| **Task level** | 60s pause between each of the 4 tasks | Fully resets the TPM window |
| **Crew level** | Each task in isolated mini-crew | One failure doesn't crash others |
| **Error parsing** | Reads Groq's suggested wait time from error message | Uses exact wait instead of guessing |

The full run takes approximately **8–15 minutes** on the free tier. This is expected behavior.

---

## Known Issues

| Issue | Status | Workaround |
|---|---|---|
| Groq free tier rate limits | ⚠️ Ongoing | Built-in retry + sleep logic handles it |
| yfinance news format changes | ⚠️ Occasional | Error caught gracefully, returns empty |
| EDGAR search misses small-cap tickers | ⚠️ Occasional | Falls back to EDGAR browse URL |
| `pkg_resources` error in conda | ✅ Fixed | Run `conda install setuptools -y` |
| crewai/langchain version conflicts | ✅ Fixed | Use unpinned `requirements.txt` |

---

## Future Improvements

- [ ] Add **Ollama** support for fully local inference (no rate limits, no API key)
- [ ] Add **vLLM** backend for GPU cluster deployment
- [ ] Add **PDF report generation** using ReportLab or WeasyPrint
- [ ] Add **portfolio analysis** mode — analyze multiple tickers at once
- [ ] Add **historical comparison** — compare current metrics to 1/3/5 year averages
- [ ] Add **Streamlit UI** for non-technical users
- [ ] Add **email delivery** of the final report
- [ ] Switch to **CrewAI Flows** for more robust task orchestration

---

## Acknowledgements

- [CrewAI](https://crewai.com) — Multi-agent orchestration framework
- [crewAI-examples](https://github.com/crewAIInc/crewAI-examples) — Original stock analysis template this project is based on
- [Groq](https://groq.com) — Fast LLM inference API (free tier)
- [Meta AI](https://ai.meta.com) — Llama 3.1 open source model
- [yfinance](https://pypi.org/project/yfinance/) — Free Yahoo Finance data wrapper
- [SEC EDGAR](https://www.sec.gov/edgar) — Free U.S. government SEC filing API
- [Serper.dev](https://serper.dev) — Google Search API

---

## License

This project is for **educational purposes** as a final project for an Agentic AI course. Based on the MIT-licensed [crewAI-examples](https://github.com/crewAIInc/crewAI-examples) repository.

---

<div align="center">
  Built with ❤️ using CrewAI + Llama 3.1 + Groq
</div>