# -*- coding: utf-8 -*-
"""Generate the VTU-style academic project report for BharatMarket Analytics.

Outputs (in the repository root):
    BharatMarket_Analytics_Project_Report.docx   (editable, with placeholders)
    BharatMarket_Analytics_Project_Report.pdf    (submission/printing copy)

The content below is derived only from the repository files (README.md, ABOUT.txt,
database/SCHEMA.md, docs/*.md, backend implementation and tests).  No student
name, USN, guide detail, test result or benchmark number has been invented.
"""

from __future__ import annotations

import os
import re
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "data" / "report_figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DOCX = ROOT / "BharatMarket_Analytics_Project_Report.docx"
OUT_PDF = ROOT / "BharatMarket_Analytics_Project_Report.pdf"

A4_W, A4_H = 595.2756, 841.8898          # points
CONTENT_W = 460.0                         # ~0.88 inch margins
YEAR = "2026–2027"

# ---------------------------------------------------------------------------
# Content model: a flat list of blocks rendered by both DOCX and PDF writers.
# ---------------------------------------------------------------------------
CONTENT: list[dict] = []


def h1(text: str) -> None:
    CONTENT.append({"kind": "h1", "text": text})


def h2(text: str) -> None:
    CONTENT.append({"kind": "h2", "text": text})


def p(text: str) -> None:
    CONTENT.append({"kind": "p", "text": text})


def b(text: str) -> None:
    CONTENT.append({"kind": "b", "text": text})


def n(text: str) -> None:
    CONTENT.append({"kind": "n", "text": text})


def table(caption: str, header: list[str], rows: list[list[str]], widths: list[float] | None = None) -> None:
    CONTENT.append({"kind": "table", "caption": caption, "header": header, "rows": rows, "widths": widths})


def figure(caption: str, path: Path, max_h: float = 330.0) -> None:
    CONTENT.append({"kind": "figure", "caption": caption, "path": str(path), "max_h": max_h})


def code(text: str) -> None:
    CONTENT.append({"kind": "code", "text": text})


def pagebreak() -> None:
    CONTENT.append({"kind": "pagebreak"})


# ---------------------------------------------------------------------------
# Diagram generation (PIL, Times New Roman).  These are explanatory schematics
# drawn from the repository architecture; dashboard screenshots are real files
# from docs/images/.
# ---------------------------------------------------------------------------
FONTS = Path("C:/Windows/Fonts")


def font(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    name = "timesbd.ttf" if bold else ("timesi.ttf" if italic else "times.ttf")
    path = FONTS / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_box(draw: ImageDraw.ImageDraw, xy, w, h, text, fill, fnt, outline="#33475B", text_color="#101820"):
    x, y = xy
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill, outline=outline, width=2)
    lines = wrap_text(draw, text, fnt, w - 26)
    lh = fnt.size + 6
    total = len(lines) * lh
    ty = y + (h - total) / 2
    for line in lines:
        tw = draw.textbbox((0, 0), line, font=fnt)[2]
        draw.text((x + (w - tw) / 2, ty), line, font=fnt, fill=text_color)
        ty += lh


def arrow_down(draw, x, y1, y2, color="#33475B"):
    draw.line([(x, y1), (x, y2 - 8)], fill=color, width=3)
    draw.polygon([(x, y2), (x - 7, y2 - 10), (x + 7, y2 - 10)], fill=color)


def arrow_right(draw, x1, y, x2, color="#33475B"):
    draw.line([(x1, y), (x2 - 8, y)], fill=color, width=3)
    draw.polygon([(x2, y), (x2 - 10, y - 7), (x2 - 10, y + 7)], fill=color)


def arrow_left(draw, x1, y, x2, color="#33475B"):
    draw.line([(x1, y), (x2 + 8, y)], fill=color, width=3)
    draw.polygon([(x2, y), (x2 + 10, y - 7), (x2 + 10, y + 7)], fill=color)


def make_architecture_diagram() -> Path:
    steps = [
        ("MARKET DATA SOURCES\nYahoo Finance · Kaggle · NSE/BSE bhavcopy · uploaded files", "#DCEBFA"),
        ("DATA DOWNLOAD AND INGESTION\nscripts/download_data.py · import_data.py", "#DCEBFA"),
        ("DATA VALIDATION AND CLEANING\nschema rules · OHLC checks · SHA-256 file hashes", "#FFF3CD"),
        ("MONGODB DATABASE\nBharatMarketDB · validated collections and indexes", "#DDF2E4"),
        ("DATA PROCESSING AND CORPORATE ACTION ADJUSTMENTS\nadjusted_prices · audit and quality reports", "#FFF3CD"),
        ("TECHNICAL INDICATOR CALCULATION\n25 fields · time-series indicators collection", "#FFF3CD"),
        ("MARKET ANALYTICS AND SECTOR COMPARISON\nanalytics_results · 12 analysis types", "#FFF3CD"),
        ("BACKTESTING ENGINE AND PERFORMANCE BENCHMARKING\nbacktest_results · benchmark_results", "#FFF3CD"),
        ("FASTAPI BACKEND\n37 REST operations · CSV / Excel / PDF reports", "#FCE4D6"),
        ("REACT WEB DASHBOARD\nnine pages · charts, tables and filters", "#FCE4D6"),
        ("REPORT GENERATION AND EXPORT\nprices · indicators · comparison · sectors · backtests", "#EDEDED"),
    ]
    W, H = 1400, 1030
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    f = font(19, bold=True)
    fs = font(15)
    box_w, box_h, gap = 1060, 64, 18
    x = (W - box_w) // 2
    y = 62
    for i, (text, fill) in enumerate(steps):
        draw_box(d, (x, y), box_w, box_h, text, fill, f if i in (0, 3, 8, 9) else fs)
        if i < len(steps) - 1:
            arrow_down(d, W // 2, y + box_h, y + box_h + gap)
        y += box_h + gap
    out = FIG_DIR / "architecture.png"
    img.save(out)
    return out


def make_workflow_diagram() -> Path:
    steps = [
        "1. Download market data\n(yfinance / Kaggle / bhavcopy)",
        "2. Import CSV / Excel files\n(validate in pandas)",
        "3. Validate and clean records\n(OHLC, symbol, volume rules)",
        "4. Store records in MongoDB\n(raw collections + job log)",
        "5. Process corporate actions\nand standardise symbols",
        "6. Calculate technical indicators\n(daily and intraday series)",
        "7. Perform market and sector analytics\n(21 stored analyses)",
        "8. Execute strategy backtests\n(7 strategies, costs, slippage)",
        "9. Run optional big-data processing\n(Parquet / Spark)",
        "10. Generate reports\n(CSV, Excel, PDF)",
        "11. Display results in the React dashboard\n(9 interactive pages)",
    ]
    W, H = 1400, 690
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    cols, rows = 3, 4
    bw, bh = 390, 118
    gx, gy = 52, 38
    x0, y0 = 36, 62
    centers = []
    for r in range(rows):
        for c in range(cols):
            centers.append((x0 + c * (bw + gx), y0 + r * (bh + gy)))
    f = font(17, bold=True)
    for i, text in enumerate(steps):
        x, y = centers[i]
        fill = "#DDF2E4" if i == 3 else ("#DCEBFA" if i in (0, 1, 2) else ("#FFF3CD" if i in (4, 5, 6, 7, 8) else "#FCE4D6"))
        draw_box(d, (x, y), bw, bh, text, fill, f)
    # snake-order arrows
    for i in range(len(steps) - 1):
        x1, y1 = centers[i]
        x2, y2 = centers[i + 1]
        same_row = y1 == y2
        if same_row:
            mid = y1 + bh // 2
            if x2 > x1:
                arrow_right(d, x1 + bw, mid, x2, "#C0392B")
            else:
                arrow_left(d, x1, mid, x2 + bw, "#C0392B")
        else:
            arrow_down(d, x1 + bw // 2, y1 + bh, y2, "#C0392B")
    out = FIG_DIR / "workflow.png"
    img.save(out)
    return out


def make_pipeline_diagram() -> Path:
    W, H = 1400, 620
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    f = font(17, bold=True)
    raw = ["stock_prices", "market_indices", "intraday_prices"]
    mid = ["Validation and de-duplication", "Corporate-action adjustment", "Symbol normalisation", "Indicator pipeline"]
    derived = ["adjusted_prices", "indicators", "analytics_results", "backtest_results"]
    for i, text in enumerate(raw):
        draw_box(d, (40, 100 + i * 105), 340, 78, text, "#DCEBFA", f)
    for i, text in enumerate(mid):
        draw_box(d, (510, 78 + i * 122), 350, 84, text, "#FFF3CD", f)
    for i, text in enumerate(derived):
        draw_box(d, (1010, 78 + i * 122), 330, 84, text, "#DDF2E4", f)
    for i in range(3):
        arrow_right(d, 380, 139 + i * 105, 510, "#33475B")
    for i in range(4):
        arrow_right(d, 860, 120 + i * 122, 1010, "#33475B")
    d.text((W // 2 - 200, 570), "Raw price collections are never edited; processed and analytical outputs are separate collections.", font=font(15), fill="#444444")
    out = FIG_DIR / "pipeline.png"
    img.save(out)
    return out


ARCH = make_architecture_diagram()
WORK = make_workflow_diagram()
PIPE = make_pipeline_diagram()
SHOT = ROOT / "docs" / "images"

# ---------------------------------------------------------------------------
# REPORT CONTENT
# ---------------------------------------------------------------------------
h1("ABSTRACT")
p(
    "BharatMarket Analytics is a MongoDB-based Indian stock market big-data storage, processing and analytics platform "
    "developed as a final-year engineering project for the Big Data Analytics (BCS714D) course at Visvesvaraya Technological "
    "University. Indian equity and index markets generate very large volumes of historical and intraday price records in "
    "several formats. Storage, cleaning, adjustment, analysis and presentation of such data in separate tools makes research "
    "slow and difficult to reproduce. This project integrates these operations into one system."
)
p(
    "Market data is obtained from Yahoo Finance and Kaggle datasets, and manual NSE/BSE bhavcopy files and uploaded CSV/Excel "
    "files are also supported. Records are validated, de-duplicated and stored in the BharatMarketDB MongoDB database. Raw "
    "price collections are preserved unchanged, while a processed split-adjusted series is rebuilt in the adjusted_prices "
    "collection. Corporate actions, symbol aliases and historical ticker changes are handled explicitly, and every import "
    "and processing step is recorded for audit."
)
p(
    "The analytical layer computes twenty-five technical indicator fields, including moving averages, RSI, MACD, ATR, "
    "Bollinger bands, stochastic oscillator, VWAP and volatility measures, and writes them to a MongoDB time-series "
    "collection. Market analytics produce twenty-one stored analyses covering performance, movers, trend, breadth, sector "
    "returns, volatility, volume, correlation, index behaviour, return distribution, historical statistics and outliers. "
    "Seven long-only strategy backtests simulate next-open fills with Indian transaction costs and slippage and compare "
    "every run with buy-and-hold. Optional Apache Spark jobs and a synthetic benchmark from 100,000 to 10 million records "
    "support big-data experiments."
)
p(
    "A FastAPI backend exposes REST services, generates CSV, Excel and PDF reports, and serves a React/TypeScript dashboard "
    "with nine pages. The dashboard and API can be opened at a single address, locally or through Docker Compose. The "
    "platform demonstrates the practical use of MongoDB, Python, pandas, FastAPI, React and optional Spark for financial "
    "big-data analytics. It is a research and analytical system: historical backtest results are simulations and are not "
    "guarantees of future returns or investment recommendations."
)
p("<b>Keywords:</b> MongoDB, Big Data Analytics, Indian Stock Market, Technical Indicators, Backtesting, FastAPI, React, Apache Spark.")
pagebreak()

h1("1. INTRODUCTION TO BHARATMARKET ANALYTICS")
p(
    "Indian stock markets produce a continuous stream of historical price, volume and index data. Researchers, students and "
    "analysts use this data to study long-term trends, compare companies, understand sector behaviour and test trading ideas. "
    "The data is supplied by exchanges, market-data APIs and public datasets in different formats, so a reliable system is "
    "needed to collect it, keep it in a consistent form and make it available for analysis."
)
p(
    "Historical market data is important because it is the only evidence available for studying how prices behaved in the "
    "past. Long series allow calculation of annual returns, volatility and drawdown; they also allow a strategy to be tested "
    "on many different market conditions. However, old data contains stock splits, bonus issues, ticker changes and missing "
    "sessions. Without adjustment and validation, such records can lead to incorrect returns and misleading comparisons."
)
p(
    "Handling large financial datasets creates several practical challenges: the volume of daily and minute bars, variation "
    "in file formats, duplicate records, invalid prices, corporate actions and the cost of repeated computation. A "
    "centralised database with validation and indexes solves the storage part, while scripts and services solve the "
    "processing and analysis part. Table 1.1 relates the main challenges to the response implemented in this project."
)
table(
    "Table 1.1: Major data challenges and the platform response",
    ["Challenge", "Effect on analysis", "Response in BharatMarket Analytics"],
    [
        ["Large volume of historical and intraday bars", "Slow queries and repeated manual work", "MongoDB collections with indexes; bulk import; optional Spark processing"],
        ["Different file formats and providers", "Inconsistent fields and symbols", "Adapters for yfinance, Kaggle, bhavcopy and uploaded files; canonical symbols"],
        ["Invalid prices and duplicate rows", "Incorrect returns and double counting", "Validation rules, SHA-256 file hashes and unique indexes"],
        ["Splits, bonuses and ticker changes", "False price jumps and broken series", "Corporate-action adjustment and symbol history"],
        ["Separate tools for analysis and reporting", "Results are hard to reproduce", "One MongoDB database, one backend, one dashboard and exportable reports"],
    ],
    [125, 145, 190],
)
p(
    "MongoDB is used because financial records are naturally documents: one bar can carry symbol, exchange, date, prices, "
    "volume, source and quality information together. MongoDB supports flexible documents, schema validation, indexes and "
    "an aggregation pipeline, which are useful for both storage and analytical queries. Technical indicators and "
    "backtesting complete the platform: indicators describe trend and momentum in a standard way, while backtesting tests "
    "strategy rules on historical bars with explicit costs and limitations."
)
h2("1.1 Objectives")
b("Build a centralised stock market analytics platform.")
b("Store financial market data using MongoDB.")
b("Automate data ingestion and preprocessing.")
b("Calculate technical indicators.")
b("Perform stock and sector comparisons.")
b("Implement strategy-based backtesting.")
b("Integrate big-data processing and performance benchmarking.")
b("Provide an interactive web dashboard.")
b("Generate downloadable analytical reports.")
h2("1.2 Basic Concept")
b("<b>Big Data Analytics.</b> The study of large, varied datasets using storage, processing and statistical techniques. In this project it means handling millions of price bars and computing repeatable analytical outputs.")
b("<b>NoSQL databases.</b> Databases that do not require a fixed relational table structure. They are useful when records have optional fields and when horizontal or document-level storage is convenient.")
b("<b>MongoDB document-oriented storage.</b> Data is stored as BSON documents inside collections. Related information about one trading bar or one analysis stays in one document.")
b("<b>Financial time-series data.</b> Price observations ordered by time, such as daily bars or one-minute bars. Correct ordering, time zones and trading calendars are essential.")
b("<b>Data ingestion and preprocessing.</b> Reading raw files, validating values, removing duplicates, normalising symbols and preparing a clean series for analysis.")
b("<b>Technical indicators.</b> Numerical values computed from price and volume, such as moving averages, RSI and MACD, used to describe trend, momentum and volatility.")
b("<b>Strategy backtesting.</b> Applying entry and exit rules to historical data, including costs and slippage, to study what would have happened; it is not a forecast.")
b("<b>Data visualisation.</b> Presenting results through charts, tables and cards so that a student or analyst can inspect and explain them quickly.")
pagebreak()

h1("2. INTRODUCTION TO MONGODB AND THE DATA FOUNDATION")
p(
    "MongoDB is the data foundation of BharatMarket Analytics. It provides flexible document storage, collection-level "
    "organisation, schema validation, indexes and an aggregation pipeline. These features match financial data well: a price "
    "bar may contain optional fields such as adjusted close, previous close, source and synthetic flag, and different "
    "providers may supply different extra columns. Documents allow such variation without changing a fixed table definition."
)
p(
    "The database setup is defined in backend/app/db/schemas.py and created or updated by scripts/init_db.py. The script is "
    "safe to re-run and never deletes existing data. Timestamps are BSON dates in UTC; daily bars use 00:00 UTC of the "
    "trading date and intraday bars use the real UTC instant of the bar opening (09:15 IST = 03:45 UTC). Every price row "
    "carries a source and a retrieved_at value, and an is_synthetic flag separates real data from generated benchmark data."
)
h2("2.1 Database and Collection")
p(
    "The project database is BharatMarketDB. A separate database named BharatMarketBenchmark is used only for synthetic "
    "performance tests. The required collections and the supporting collections are listed in Tables 2.1 and 2.2. These "
    "names follow database/SCHEMA.md and the implementation; no other collection names are used in this report."
)
table(
    "Table 2.1: Required collections in BharatMarketDB",
    ["Collection", "Type", "Purpose"],
    [
        ["stock_prices", "Regular", "Daily, weekly and monthly equity and ETF bars"],
        ["intraday_prices", "Time-series", "One-minute to one-hour bars"],
        ["market_indices", "Regular", "Daily, weekly and monthly index bars"],
        ["instruments", "Regular", "Master list of equities, indices, ETFs and derivatives"],
        ["corporate_actions", "Regular", "Splits, bonuses and dividends"],
        ["market_sources", "Regular", "Data providers and their access rules"],
        ["indicators", "Time-series", "Computed indicator values per bar"],
        ["trading_signals", "Regular", "Strategy buy and sell signals"],
        ["backtest_results", "Regular", "One document per backtest run"],
        ["processing_jobs", "Regular", "Job status, progress and resume checkpoint"],
        ["analytics_results", "Regular", "Cached analytical outputs"],
        ["economic_data", "Regular", "RBI / MOSPI macro series"],
    ],
    [150, 90, 220],
)
table(
    "Table 2.2: Supporting collections in BharatMarketDB",
    ["Collection", "Purpose"],
    [
        ["import_files", "One document per imported file: SHA-256, source, row counts and retrieval time; blocks importing the same file twice"],
        ["intraday_coverage", "First and last timestamp and row count already loaded per symbol, exchange, interval and source"],
        ["data_quality_reports", "Cleaning results per dataset: valid, rejected, duplicate and repaired rows"],
        ["benchmark_results", "Performance measurements per technology, operation and record count; is_synthetic separates generated data"],
        ["benchmark_runs", "One document per scale-test run, including machine settings and jobs that failed or were skipped"],
        ["adjusted_prices", "Processed, split-adjusted daily series rebuilt from the raw collections"],
    ],
    [155, 305],
)
table(
    "Table 2.3: Important schema conventions",
    ["Topic", "Rule"],
    [
        ["Symbols", "Upper case, no spaces or exchange suffix, for example RELIANCE, M&M, NIFTY_50"],
        ["Exchanges and intervals", "NSE or BSE; daily 1d, 1w, 1M and intraday 1m, 5m, 15m, 30m, 1h"],
        ["Source tracking", "Every price row has source and retrieved_at; the same bar from two providers can coexist"],
        ["Real versus synthetic", "is_synthetic is false for real market data and true for benchmark data"],
        ["Numbers", "Prices must be greater than zero, volume non-negative, and high must be at least low, open and close"],
        ["Price basis", "raw = as traded; split_adjusted = already adjusted by provider; index_level = an index value"],
    ],
    [140, 320],
)
h2("2.2 Document Structure")
p(
    "A daily equity bar is stored as one document. The example below shows the important fields of a stock_prices document; "
    "the date and retrieval time are UTC dates rather than strings."
)
code(
    '{\n'
    '  "symbol": "RELIANCE", "exchange": "NSE", "interval": "1d",\n'
    '  "date": "2026-01-05T00:00:00Z",\n'
    '  "open": 1250.5, "high": 1262.0, "low": 1244.1, "close": 1258.3,\n'
    '  "volume": 5400000, "instrument_type": "equity",\n'
    '  "adj_close": 1258.3, "prev_close": 1249.0,\n'
    '  "source": "nse_bhavcopy", "retrieved_at": "2026-11-22T10:00:00Z",\n'
    '  "is_synthetic": false\n'
    '}'
)
table(
    "Table 2.4: Meaning of important price-document fields",
    ["Field", "Meaning"],
    [
        ["symbol / exchange", "Canonical instrument symbol and the exchange it belongs to"],
        ["interval / date", "Bar interval and the trading date at 00:00 UTC"],
        ["open, high, low, close", "Traded prices of the bar; OHLC consistency is enforced"],
        ["adj_close / prev_close", "Provider-adjusted close and the previous close, when available"],
        ["volume", "Traded quantity; required for equities and ETFs, optional for indices"],
        ["source / retrieved_at", "Provider identifier and time the record was retrieved"],
        ["is_synthetic", "Marks generated performance data so it is never mixed with real data"],
    ],
    [155, 305],
)
p(
    "Schema validation is enforced with MongoDB $jsonSchema rules plus an OHLC rule. Invalid documents are rejected by the "
    "database, not only by application code. Unique indexes enforce de-duplication for daily bars: the key is "
    "(symbol, exchange, interval, source, date). Other indexes, such as date descending combined with interval, support "
    "time-range queries. The intraday_prices and indicators collections are MongoDB time-series collections. Testing on "
    "MongoDB 8.2.6 showed that time-series collections cannot have validators or unique indexes, so the importer enforces "
    "validation and de-duplication for them using file hashes and exact timestamp checks. Daily bars remain in a regular "
    "collection because they need exact de-duplication and later corporate-action adjustment."
)
pagebreak()

h1("3. SYSTEM ARCHITECTURE AND TECHNOLOGIES")
h2("3.1 Technologies Used")
table(
    "Table 3.1: Technologies used and their roles",
    ["Technology", "Role in the project"],
    [
        ["MongoDB", "Financial data storage and management in BharatMarketDB"],
        ["Python", "Backend processing, scripts and analytics"],
        ["FastAPI", "REST API development and static dashboard serving"],
        ["React", "Interactive frontend dashboard"],
        ["TypeScript", "Typed frontend development"],
        ["Pandas", "Data processing and analysis"],
        ["NumPy", "Numerical computations"],
        ["PyMongo", "MongoDB connectivity from Python"],
        ["Technical Analysis (ta)", "Technical indicator calculation support and independent formula cross-checking in tests"],
        ["Apache Spark (PySpark)", "Optional large-scale data processing and analytics"],
        ["Lightweight Charts", "Financial chart visualisation in the dashboard"],
        ["Docker", "Containerisation and deployment with Docker Compose"],
        ["Uvicorn", "ASGI server for the FastAPI application"],
        ["ReportLab", "PDF report generation"],
        ["OpenPyXL", "Excel report generation"],
    ],
    [185, 275],
)
p(
    "Spark and PyArrow are optional: the rest of the project does not import them. Spark jobs require JDK 17 and are skipped "
    "with a clear message when the environment is not ready. All other technologies in Table 3.1 are part of the normal "
    "application or its reports."
)
h2("3.2 System Architecture")
p(
    "The system follows the logical flow shown in Figure 3.1. Market data moves from external sources through ingestion, "
    "validation and storage, then through processing and analytics, and finally reaches the API, dashboard and report "
    "exports. Each stage writes its results to MongoDB or to a clearly named file, so the stages can be re-run independently."
)
figure("Figure 3.1: Logical system architecture of BharatMarket Analytics", ARCH, 400)
table(
    "Table 3.2: Role of each architectural component",
    ["Component", "Role"],
    [
        ["Market data sources", "Supply historical daily and intraday prices, indices and macro series"],
        ["Download and ingestion", "Download from supported providers and read CSV/Excel files into pandas"],
        ["Validation and cleaning", "Apply symbol, timestamp, OHLC and volume rules; record rejected rows"],
        ["MongoDB database", "Persist raw data, registries, job status and quality reports"],
        ["Processing and adjustment", "Handle corporate actions and build the adjusted daily series"],
        ["Indicator calculation", "Compute 25 indicator fields from adjusted or intraday bars"],
        ["Analytics and sectors", "Compute and cache market, stock and sector analysis results"],
        ["Backtesting and benchmarking", "Simulate strategies and measure processing at different scales"],
        ["FastAPI backend", "Provide REST endpoints, reports and static frontend files"],
        ["React dashboard", "Present filters, cards, charts and tables on nine pages"],
        ["Report generation", "Export CSV, Excel and PDF files from stored results"],
    ],
    [165, 295],
)
p(
    "The application can serve the frontend and backend together through one address. scripts/serve.py builds the dashboard "
    "when requested and runs Uvicorn, which serves the API and the built SPA; in development Vite proxies /api to the same "
    "backend. Docker Compose provides the same single-address setup with MongoDB in a separate container. Interactive API "
    "documentation is available at /docs."
)
h2("3.3 System Workflow")
n("Download market data from supported sources (Yahoo Finance, Kaggle and manual NSE/BSE bhavcopy files).")
n("Import CSV and other supported data files, including uploads from the dashboard.")
n("Validate and clean records using symbol, timestamp, OHLC and volume rules.")
n("Store records in MongoDB and record file hashes, counts and job checkpoints.")
n("Process historical data and corporate actions to build the adjusted price series.")
n("Calculate technical indicators for daily and available intraday series.")
n("Perform market and sector analytics and cache the results.")
n("Execute strategy backtesting with costs, slippage and a buy-and-hold benchmark.")
n("Run optional big-data processing with Parquet export and Apache Spark.")
n("Generate CSV, Excel and PDF reports from the stored results.")
n("Display analytical results on the React dashboard for inspection and export.")
figure("Figure 3.2: End-to-end system workflow", WORK, 330)
pagebreak()

h1("4. DATA PROCESSING USING MONGODB AND BIG-DATA ANALYTICS")
p(
    "Data processing converts raw market files into consistent, analysis-ready series while keeping the original records. "
    "The raw collections stock_prices, market_indices and intraday_prices are never edited. A bar from each source is kept "
    "because source is part of the unique key. Processed and derived results are written to separate collections, which "
    "makes the pipeline reproducible and auditable."
)
p("<b>Data ingestion.</b> Download scripts save files under data/raw with metadata; the importer detects formats, validates rows in pandas and inserts them in chunks. Import progress is stored in processing_jobs with a checkpoint so an interrupted job can resume.")
p("<b>Data validation.</b> Validation rejects bad timestamps, invalid symbols, missing or non-positive prices, negative volume, inconsistent OHLC values and duplicates inside a file. The first broken rule becomes the reject reason; rejected rows are written to data/rejected for inspection.")
p("<b>Duplicate detection.</b> A SHA-256 hash in import_files prevents importing the same file twice. Daily bars use a MongoDB unique index; intraday time-series data uses exact timestamp checks and the intraday_coverage collection because time-series collections cannot enforce unique indexes.")
p("<b>Data cleaning and transformation.</b> Optional numeric fields that fail validation are dropped without losing the bar. Placeholder rows, phantom zero-volume rows with extreme moves and pre-listing rows are removed or flagged. Quality flags such as return_outlier, gap_before and no_trade are kept on processed bars.")
p("<b>Corporate action adjustments.</b> Yahoo split and dividend records and splits inferred from raw NSE prices are kept separate with a confidence value. Prices before an ex-date are multiplied by the cumulative factor and volume is divided by it. Only splits and bonus-type actions are inferred; demergers and rights issues are not guessed.")
p("<b>Symbol handling.</b> Symbols are canonicalised to upper case without suffixes. Aliases, index aliases and symbol history record old tickers such as UTIBANK becoming AXISBANK, so historical rows can be linked to the current instrument.")
p("<b>Historical price processing.</b> One source is selected per stock, and adjusted_prices is rebuilt per symbol by scripts/process_data.py. Indices keep their index level and use method index_level.")
p("<b>MongoDB aggregation and querying.</b> Indexed date-range queries and aggregation pipelines support analytics and reports without exporting all data. Pandas is used for flexible in-memory analysis, and optional Spark jobs handle larger Parquet-based workflows.")
table(
    "Table 4.1: Major processing operations and their purposes",
    ["Operation", "Purpose", "Where the result is kept"],
    [
        ["File hashing", "Prevent importing the same file twice", "import_files"],
        ["Validation", "Reject invalid timestamps, symbols, prices and OHLC combinations", "data/rejected, data_quality_reports"],
        ["De-duplication", "Avoid repeated daily bars and repeated intraday timestamps", "unique index, intraday_coverage"],
        ["Corporate actions", "Adjust historical prices for splits and bonuses", "corporate_actions, adjusted_prices"],
        ["Symbol handling", "Resolve aliases and historical ticker names", "instruments"],
        ["Adjusted prices", "Provide one consistent split-adjusted daily series", "adjusted_prices"],
        ["Technical indicators", "Compute trend, momentum and volatility fields", "indicators"],
        ["Market analytics", "Compute and reuse analytical summaries", "analytics_results"],
        ["Backtesting", "Store strategy runs, signals and metrics", "backtest_results, trading_signals"],
        ["Benchmarking", "Compare pandas, MongoDB and optional Spark at scale", "benchmark_results, benchmark_runs"],
    ],
    [130, 215, 115],
)
figure("Figure 4.1: Raw collections, processing and derived collections", PIPE, 300)
p(
    "The documented first real import read 5,755,676 rows from 86 files and stored 5,755,578 rows; 98 rows were rejected. "
    "Processing produced 295,086 adjusted daily rows, 469 corporate-action documents and quality reports recording zero "
    "duplicates in the checked collections. These figures are reported in docs/IMPORTER.md and docs/PROCESSING.md and are "
    "specific to the dataset used during development."
)
pagebreak()

h1("5. ANALYSIS AND RESULTS")
p(
    "This chapter describes the analytical capabilities that are actually implemented in the repository. All numbers quoted "
    "from stored data are taken from the project documentation and refer to the development dataset; they are examples of "
    "results, not promised outcomes."
)
h2("5.1 Data Import and Storage")
p(
    "The project downloads daily and intraday data with yfinance, reads Kaggle datasets and accepts manual NSE/BSE bhavcopy "
    "files. The dashboard also allows CSV and Excel uploads with a dry-run option. Files are hashed before import, rows are "
    "validated and de-duplicated, and results are stored in MongoDB with job tracking. Table 5.1 shows the documented "
    "outcome of the first large real import."
)
table(
    "Table 5.1: Documented first real import",
    ["Collection / measure", "Documented value"],
    [
        ["Rows read from 86 files", "5,755,676"],
        ["Rows stored", "5,755,578"],
        ["stock_prices", "305,038 daily equity and ETF bars"],
        ["market_indices", "58,149 daily index bars"],
        ["intraday_prices", "5,392,391 one-minute to one-hour bars"],
        ["Rejected rows", "98"],
    ],
    [210, 250],
)
h2("5.2 Technical Indicator Analysis")
p(
    "Twenty-five indicator fields are computed in backend/app/analytics/indicators.py using pandas. Calculations are "
    "causal: rolling or exponential windows use only past and current bars, warm-up values remain NaN, and no values are "
    "back-filled. Daily indicators are computed from adjusted_prices; intraday indicators are computed from intraday_prices. "
    "One document per bar is stored in the indicators time-series collection after rounding values to six decimals. The "
    "independent ta package is used in tests to cross-check the formulas."
)
table(
    "Table 5.2: Implemented technical indicator groups",
    ["Group", "Stored fields", "Purpose and typical use"],
    [
        ["Simple moving averages", "sma_20, sma_50, sma_200", "Average price over 20, 50 and 200 bars; used to identify trend direction"],
        ["Exponential moving averages", "ema_20, ema_50, ema_200", "More weight to recent prices; used for crossovers and dynamic support"],
        ["RSI", "rsi_14", "14-bar relative strength index; overbought and oversold conditions"],
        ["MACD", "macd, macd_signal, macd_hist", "12/26 EMA difference with a 9-bar signal line; momentum changes"],
        ["ATR", "atr_14", "14-bar average true range; volatility and stop placement"],
        ["Bollinger bands", "bb_upper, bb_mid, bb_lower, bb_pct_b, bb_width", "20-bar mean with two standard deviations; price spread and squeeze"],
        ["Stochastic", "stoch_k, stoch_d", "14-bar %K and 3-bar %D; position of close within the recent range"],
        ["VWAP", "vwap_20, vwap_session", "20-bar volume-weighted price on daily bars; session VWAP intraday"],
        ["Average daily range", "adr_14, adr_pct_14", "Mean high-low range in rupees and percent over 14 bars"],
        ["Historical volatility", "hist_vol_20", "20-bar standard deviation of log returns, annualised in percent"],
        ["Volume averages", "vol_sma_20, vol_sma_50", "20- and 50-bar mean volume, only for instruments with volume"],
    ],
    [115, 175, 170],
)
p(
    "Traders study these values together rather than alone. A rising moving average with price above it suggests an upward "
    "trend; high RSI may indicate a stretched move; widening Bollinger bands indicate higher volatility; and ATR provides a "
    "common scale for risk stops. Indices have no volume, so VWAP and volume-average fields remain empty for them."
)
h2("5.3 Stock Market Analysis")
p(
    "Market analytics are computed by backend/app/analytics/market.py and cached in analytics_results. Two snapshots are "
    "used: the latest date and a full-universe date on which at least ninety percent of stocks have prices. Stale instruments "
    "are excluded from a snapshot. Re-running an analysis replaces the document with the same type and scope."
)
table(
    "Table 5.3: Implemented analysis types",
    ["Analysis type", "What it computes"],
    [
        ["performance", "Close and returns over 1d, 1w, 1m, 3m, 6m, 1y and YTD"],
        ["top_movers", "Leading gainers and losers over 1d, 1w and 1m"],
        ["trend", "Rule-based bullish, neutral or bearish label from five indicator checks"],
        ["market_breadth", "Advancers, decliners, 52-week highs and lows, percent above moving averages"],
        ["sector_performance", "Equal-weighted mean returns and rankings by sector"],
        ["volatility", "Daily, weekly and 20-bar annualised volatility, most and least volatile stocks"],
        ["volume_analysis", "Average volume ratios, volume spikes and most active stocks by traded value"],
        ["correlation", "Daily return correlation matrix over a 756-day window"],
        ["index_analysis", "Index returns, drawdown, volatility, up days and NIFTY versus BANK NIFTY beta"],
        ["return_distribution", "Percentiles, skew, kurtosis, VaR estimates and a return histogram"],
        ["historical_statistics", "CAGR, annualised volatility, drawdown, best and worst days, average volume"],
        ["outliers", "Largest one-day moves and robust outlier counts"],
    ],
    [155, 305],
)
p(
    "Historical price analysis uses adjusted bars, so returns are comparable across splits. Stock comparison is a live "
    "computation rather than a stored analysis: it uses only dates common to all selected symbols and returns total return, "
    "CAGR, annual volatility, maximum drawdown, best and worst day, correlation and a series rebased to 100. Price and volume "
    "analysis is available through the technical indicators, volume_analysis and market_breadth results."
)
h2("5.4 Sector Analysis")
p(
    "Sector information is stored on the instruments collection. The project assigns sectors from a fixed map of fifteen "
    "standard categories to equities that do not already have one, and never overwrites existing values. sector_performance "
    "then groups active stocks by sector and computes an equal-weighted average return for each period. Results include the "
    "best and worst sector over one month and a ranking by one-month return. The dashboard shows sector rankings, an all-"
    "period table and clickable lists of member stocks. Sector labels are project-assigned for many stocks and today's "
    "stock list is used for all history, so the results contain survivorship bias."
)
h2("5.5 Strategy-Based Backtesting")
p(
    "The backtesting engine implements seven long-only strategies. Each strategy produces only an entry signal, an exit "
    "signal and a proposed stop; it never sees cash or fills. Signals are computed from a bar's close and executed at the "
    "next bar's open. Stops are checked against the bar's low, but a gap through the stop fills at the open. When both stop "
    "and target are possible in one bar, the stop wins. Costs and slippage are charged on both sides, and intraday runs are "
    "closed at the end of the day."
)
table(
    "Table 5.4: The seven implemented strategies",
    ["Strategy", "Entry condition", "Exit condition"],
    [
        ["ema_crossover", "20-bar EMA crosses above 50-bar EMA", "Fast EMA falls below slow EMA"],
        ["rsi_reversal", "RSI(14) rises back above 30", "RSI reaches 70"],
        ["vwap_trend", "Close crosses 0.3% above VWAP", "Close falls 0.3% below VWAP; requires volume"],
        ["trend_pullback", "Uptrend, dip below EMA20 and recovery above it", "Close below EMA50; target 2R"],
        ["breakout_retest", "20-bar high cleared and retested within 10 bars", "Close below the 10-bar low; target 2R"],
        ["pivot_trendline", "Bounce from a confirmed rising support line", "Close more than 0.5 ATR below the line"],
        ["ma_trend_following", "Close 1% above a rising 200-day average", "Close 1% below that average"],
    ],
    [130, 185, 145],
)
p(
    "Default capital in the documented comparison was Rs 10,00,000 with all-in positions, delivery costs and 5 basis points "
    "of slippage. The cost model includes brokerage, STT, exchange transaction charge, SEBI fee, stamp duty, GST and DP "
    "charges; presets are delivery, intraday, stress and none. A rough capital-gains tax estimate is stored but is not tax "
    "advice."
)
table(
    "Table 5.5: Illustrative cost assumptions (defaults from docs/BACKTESTING.md)",
    ["Charge", "Delivery default", "Intraday default"],
    [
        ["Brokerage", "Zero", "0.03%, capped at Rs 20 per order"],
        ["STT", "0.1% on buy and sell", "0.025% on sell only"],
        ["Exchange transaction charge", "0.00297%", "0.00297%"],
        ["SEBI fee", "Rs 10 per crore", "Rs 10 per crore"],
        ["Stamp duty", "0.015% on buy", "0.003% on buy"],
        ["GST", "18% on brokerage, exchange, SEBI and DP charges", "Same"],
        ["DP charge", "Rs 13.50 per sale", "Zero"],
        ["Slippage", "5 basis points per fill by default", "5 basis points per fill by default"],
    ],
    [170, 145, 145],
)
p(
    "Each run stores total trades, winners, losers, win rate, net P&L, profit factor, maximum drawdown, average risk-to-"
    "reward, payoff ratio, average R, expectancy, CAGR, approximate Sharpe, exposure, costs paid and exit-reason counts. "
    "The same instrument over the same dates is simulated as buy-and-hold with the same costs, and the first 70% and last "
    "30% of dates are reported separately as in-sample and out-of-sample periods. Results are stored in backtest_results "
    "and trading_signals, capped at 1,500 trades and 800 equity-curve points."
)
p(
    "The documented comparison on real data covered 49 tradable stocks and seven strategies, giving 343 stored runs; all "
    "equity curves reconciled with their trades. Median results from docs/BACKTESTING.md are reproduced in Table 5.6."
)
table(
    "Table 5.6: Documented median results, 343 runs on the development dataset (November 2026)",
    ["Strategy", "Trades", "Win rate", "Profit factor", "Return", "Buy & hold", "Max drawdown", "Sharpe"],
    [
        ["ema_crossover", "45", "32.0%", "1.62", "309%", "1,497%", "-54.8%", "0.38"],
        ["vwap_trend", "245", "32.8%", "1.13", "140%", "1,497%", "-66.5%", "0.32"],
        ["ma_trend_following", "28", "24.4%", "1.56", "90%", "1,497%", "-53.1%", "0.29"],
        ["trend_pullback", "98", "36.6%", "1.20", "73%", "1,497%", "-46.5%", "0.25"],
        ["rsi_reversal", "39", "38.9%", "1.09", "23%", "1,497%", "-71.2%", "0.15"],
        ["pivot_trendline", "139", "35.0%", "1.02", "7%", "1,497%", "-59.8%", "0.11"],
        ["breakout_retest", "111", "34.0%", "0.86", "-26%", "1,497%", "-54.2%", "-0.06"],
    ],
    [110, 48, 55, 62, 55, 60, 65, 45],
)
p(
    "These figures are historical simulations on today's index members and therefore contain survivorship bias; dividends "
    "are missing, liquidity and circuit limits are not modelled, and parameters can be overfitted. Buy-and-hold beat nearly "
    "every strategy in this dataset, and one strategy lost money with the default parameters. Backtesting results are not "
    "guaranteed future returns, not evidence of a profitable trading system and not investment recommendations."
)
h2("5.6 Big-Data Processing and Performance Benchmarking")
p(
    "Three processing approaches are integrated: MongoDB aggregation for database-side work, pandas for flexible in-memory "
    "analysis and optional Apache Spark for distributed work. Spark analytics produce six stored results with scope "
    "engine = spark: spark_returns_volatility, spark_sector_returns, spark_correlation, spark_market_trend, "
    "spark_intraday_realised_vol and spark_resample_validation. Spark is optional and is skipped with a clear message when "
    "PySpark, PyArrow or JDK 17 is unavailable."
)
p(
    "Scale testing uses synthetic data in the separate BharatMarketBenchmark database. Fifty generated symbols produce "
    "minute bars at 100,000, 1 million, 5 million and 10 million records; each row has is_synthetic = true. Real market "
    "data is never used for these scale tests. Every job uses the same input, an untimed warm-up, repeated timed runs and a "
    "fingerprint check so that only matching answers are compared. Failed or skipped jobs are recorded without a timing."
)
table(
    "Table 5.7: Synthetic benchmark, median seconds on the documented test machine",
    ["Job", "Engine", "100K", "1M", "5M", "10M"],
    [
        ["Daily range per symbol", "pandas", "0.08", "0.57", "2.67", "5.23"],
        ["Daily range per symbol", "Spark", "0.88", "0.99", "3.94", "not run"],
        ["Daily range per symbol", "MongoDB", "0.16", "1.49", "7.43", "15.47"],
        ["1m to 5m resample", "pandas", "0.14", "0.71", "3.32", "6.67"],
        ["1m to 5m resample", "Spark", "0.78", "1.25", "5.36", "not run"],
        ["1m to 5m resample", "MongoDB", "0.15", "1.64", "16.39", "32.86"],
        ["Indexed 1-symbol / 5-day query", "MongoDB", "0.004", "0.004", "0.004", "0.006"],
        ["Full-scan filter", "MongoDB", "0.006", "0.044", "0.22", "0.43"],
    ],
    [145, 85, 60, 55, 55, 60],
)
table(
    "Table 5.8: Synthetic ingestion and storage measurements",
    ["Measure", "100K", "1M", "5M", "10M"],
    [
        ["Parquet write time (s)", "0.24", "0.50", "1.41", "2.55"],
        ["MongoDB insert time (s)", "1.09", "9.0", "47.2", "96.4"],
        ["MongoDB insert rate (rows/s)", "92,000", "111,000", "106,000", "104,000"],
        ["MongoDB stored size (MB)", "0.7", "6.5", "34.4", "67.9"],
    ],
    [185, 68, 68, 68, 68],
)
p(
    "The documented environment was one Windows 11 machine with 12 cores and 15.7 GB RAM, MongoDB 8.2.6 and Spark 4.3.0, "
    "measured in November 2026. At 5 million rows pandas used about 1.2 cores and 2.3–2.7 GB, Spark 5.8–6.3 cores and "
    "3.6–3.8 GB, and MongoDB about 1.1 cores per aggregation and 2.0 GB. Three heavy Spark jobs at 10 million records were "
    "not run because available memory was insufficient; they are shown as not run rather than estimated. At 5 million rows "
    "pandas memory grew to about 4.6–5.1 GB at 10 million. Resource use depends on the machine and dataset, so these "
    "measurements describe the test environment only."
)
table(
    "Table 5.9: Real-data benchmark from docs/BIGDATA.md (median of three runs)",
    ["Job", "Rows", "pandas", "Spark", "MongoDB"],
    [
        ["Daily returns and volatility", "295,086", "0.18 s", "1.75 s", "3.17 s"],
        ["Intraday daily range stats", "5,392,391", "3.55 s", "4.66 s", "8.27 s"],
        ["Return correlation", "295,086", "0.13 s", "2.22 s", "not applicable"],
        ["Market trend (200-day)", "295,086", "0.15 s", "1.72 s", "not applicable"],
        ["Intraday realised volatility", "839,439", "0.84 s", "1.17 s", "not applicable"],
        ["Resample 1m to 5m, 1 index", "1,048,738", "0.65 s", "1.25 s", "1.89 s"],
        ["Resample 1m to 5m, 4 indices", "4,194,666", "3.32 s", "4.50 s", "14.38 s"],
    ],
    [165, 85, 70, 70, 70],
)
p(
    "Cross-checks in the documentation report a maximum difference of 4.9e-7 when Spark 20-day volatility was compared with "
    "stored indicator values, and 209,762 rebuilt NIFTY 50 five-minute bars with identical close and OHLC values. Spark "
    "session startup took 7.6 seconds and was excluded from timings; on Windows, Parquet is read through PyArrow and the "
    "transfer cost is included in Spark timings."
)
h2("5.7 Web Dashboard")
p(
    "The React dashboard provides nine pages. Filters, cards, charts and tables are driven by the FastAPI contract; most "
    "pages also offer CSV, Excel or PDF export. Table 5.10 lists the pages and their main interactions."
)
table(
    "Table 5.10: Dashboard pages and their principal features",
    ["Page", "Main filters and interactions", "Visualisations"],
    [
        ["Overview (/)", "Top-mover period, sector period, sortable index table, export", "Market cards, sector bars, gainers and losers"],
        ["Stock chart (/stock)", "Exchange, symbol, timeframe, date range and indicator overlays", "Candlesticks, volume, EMA/SMA/Bollinger/VWAP, RSI pane, recent bars table"],
        ["Compare (/compare)", "Two to six symbols, date presets or custom dates", "Growth of Rs 100, correlation heatmap, statistics table"],
        ["Sectors (/sectors)", "Sortable all-period table, member stock links", "One-month and YTD sector ranking bars"],
        ["Search (/search)", "Instrument and price-search tabs, filters, paging, add/activate instruments", "Paginated instruments and price-hit tables"],
        ["Backtesting (/backtest)", "Strategy, parameters, costs, slippage, capital, save toggle", "Equity curve, trades, in/out-of-sample table, leaderboard, warnings"],
        ["Reports (/reports)", "Eight report option cards with parameters and format menus", "Download status; files generated by the API"],
        ["Performance (/performance)", "Synthetic/real switch, metric, job and query selectors, size buttons", "Four scaling charts, timing/CPU/memory table"],
        ["Data & imports (/data)", "Drag-and-drop upload, dry run, processing actions, job polling", "Upload progress, recent jobs, collection counts, benchmark table"],
    ],
    [120, 190, 150],
)
p(
    "The screenshots in Figures 5.1 to 5.8 are taken from the running application and stored in docs/images. No separate "
    "screenshot file exists for the Search page."
)
figure("Figure 5.1: Overview page with market cards, movers, breadth and sector performance", SHOT / "overview.png", 330)
figure("Figure 5.2: Stock chart page with candlesticks, overlays, RSI pane and recent bars", SHOT / "stock.png", 320)
figure("Figure 5.3: Compare page with rebased growth, correlation heatmap and statistics", SHOT / "compare.png", 320)
figure("Figure 5.4: Sectors page with rankings and all-period sector table", SHOT / "sectors.png", 320)
figure("Figure 5.5: Backtesting page with warnings, equity curve, metrics and trades", SHOT / "backtest.png", 330)
figure("Figure 5.6: Reports page with the eight export cards", SHOT / "reports.png", 330)
figure("Figure 5.7: Performance page with scaling charts and the timing table", SHOT / "performance.png", 400)
figure("Figure 5.8: Data & imports page with upload, processing steps and recent jobs", SHOT / "data.png", 330)
pagebreak()

h1("6. TESTING AND VALIDATION")
p(
    "Testing is organised at three levels: Python unit and integration tests through pytest, frontend component and contract "
    "tests through Vitest with React Testing Library, and manual validation of the running application. pytest.ini places "
    "backend on the Python path, uses tests/ as the test directory and defines an integration marker for tests that need a "
    "running MongoDB. The frontend uses Vitest in a jsdom environment with a shared setup file."
)
p(
    "The repository contains 15 pytest files defining 315 test functions, which expand to 386 cases after parameterisation, "
    "and seven frontend test files defining 126 cases after expansion of it.each blocks. These are static source counts. No "
    "executed pass/fail log is stored in the repository, so the Actual Result column in Table 6.1 states what is implemented "
    "or documented rather than claiming that a test passed."
)
table(
    "Table 6.1: Test cases, expected results and recorded status",
    ["Test case", "Expected result", "Actual result / evidence"],
    [
        ["MongoDB connection and health", "GET /api/health reports database availability", "tests/test_health.py; integration marker requires running MongoDB; no stored run log"],
        ["Schema validation", "Collections, validators and indexes are created; re-running does not delete data", "tests/test_db_setup.py covers validators, time-series collections and idempotence; no stored run log"],
        ["Data import", "Valid rows are stored and counts match the source file", "tests/test_importer.py; docs/IMPORTER.md records 5,755,578 stored rows from 5,755,676 read"],
        ["Duplicate detection", "Repeated file and repeated daily bar are not stored twice", "tests/test_importer.py and tests/test_db_setup.py check file hashes and unique indexes"],
        ["Data processing", "Splits, symbols and quality flags produce the expected adjusted series", "tests/test_processing.py; docs/PROCESSING.md records zero duplicates and 295,086 adjusted rows"],
        ["Technical indicators", "Each formula matches the independent ta package within tolerance", "tests/test_indicators.py; docs/ANALYTICS.md records differences below 1e-6"],
        ["Analytics", "Analysis documents are produced with the expected types and scopes", "tests/test_analytics.py; docs/ANALYTICS.md records 21 analysis documents"],
        ["Backtesting engine", "Signals are causal, fills are at next open, costs apply, equity reconciles", "tests/test_backtesting.py; docs/BACKTESTING.md records 343 reconciled runs"],
        ["REST API", "Endpoints return the documented envelope, status codes and pagination", "tests/test_api.py and tests/test_contract.py; shared contract.json is used by backend and frontend"],
        ["React frontend", "Pages render, filters work and error states recover", "frontend/src/test/*.test.tsx with Vitest and Testing Library; no stored run log"],
        ["Report export", "CSV, Excel and PDF files contain the requested tables and defuse formulas", "tests/test_reports.py checks all report builders, formats and safety rules"],
        ["Performance benchmark", "Synthetic data is labelled, engines agree and failed jobs have no timing", "tests/test_scale_benchmark.py and frontend/src/test/performance.test.tsx; docs/PERFORMANCE.md records the test method"],
    ],
    [115, 175, 170],
)
p(
    "The README states 93 frontend tests and some documentation states 20 contract responses or 34 endpoints, while the "
    "current source defines 126 frontend cases, 22 contract keys and 37 route operations. The report therefore uses the "
    "source-based counts and does not convert them into pass percentages."
)
pagebreak()

h1("7. ADVANTAGES, APPLICATIONS AND FUTURE ENHANCEMENTS")
h2("7.1 Advantages")
b("Centralised financial data storage in one MongoDB database with clear raw and processed collections.")
b("Flexible MongoDB document architecture that supports optional fields and several data providers.")
b("Automated data processing with validation, de-duplication, job checkpoints and quality reports.")
b("Integrated technical analytics with twenty-five indicator fields computed from consistent adjusted prices.")
b("Strategy-based historical backtesting with Indian cost assumptions, slippage and bias warnings.")
b("Stock and sector comparisons that can be reused through cached analyses and live API computations.")
b("Interactive web dashboard with nine pages, filters, charts, tables and error handling.")
b("Downloadable CSV, Excel and PDF analytical reports with row limits and safe exports.")
b("Optional distributed processing through Apache Spark and Parquet export.")
b("Performance benchmarking that separates synthetic scale tests from real market data.")
h2("7.2 Applications")
b("Financial market research using a consistent historical dataset.")
b("Historical stock market analysis of returns, volatility and drawdown.")
b("Technical analysis for study of trend, momentum and volume behaviour.")
b("Trading strategy evaluation with explicit costs and out-of-sample periods.")
b("Sector performance comparison using equal-weighted returns.")
b("Academic research and big-data education, including MongoDB and Spark experiments.")
b("Financial data visualisation through interactive charts and tables.")
p(
    "BharatMarket Analytics is a research and analytical system. It does not place orders, does not provide financial advice "
    "and does not guarantee profit. Backtested results and rule-based trend labels are historical observations that include "
    "known biases and limitations."
)
h2("7.3 Future Enhancements")
b("Real-time stock market data integration for near-live monitoring.")
b("Advanced machine-learning-based price forecasting as a research extension.")
b("Portfolio optimisation and risk analysis across selected instruments.")
b("More advanced trading strategy testing, including will-call orders and portfolio-level simulations.")
b("Cloud deployment with managed MongoDB and controlled user access.")
b("Enhanced data visualisation, including more interactive sector and correlation views.")
b("Advanced market anomaly detection for unusual price and volume behaviour.")
p(
    "These items are future possibilities only. They are not implemented features of the current project and should not be "
    "presented as completed work during evaluation."
)
pagebreak()

h1("8. CONCLUSION")
p(
    "BharatMarket Analytics demonstrates how MongoDB and big-data technologies can be used together for Indian stock market "
    "data storage, processing and analytics. The project brings data download, import, validation, adjustment, indicator "
    "calculation, market and sector analytics, strategy backtesting, benchmarking, reporting and visualisation into one "
    "workflow. MongoDB provides validated and indexed storage for raw bars, processed adjusted prices and derived results, "
    "while a separate benchmark database keeps synthetic scale tests apart from real data."
)
p(
    "The system computes twenty-five technical indicator fields, produces twenty-one cached market analyses, runs seven "
    "backtesting strategies with realistic execution rules and Indian cost assumptions, and supports optional Spark "
    "processing. A FastAPI backend exposes the results through REST services and exports, and a React dashboard presents "
    "nine interactive pages that can be served with the backend at a single address. Automated tests cover the database, "
    "import, processing, indicators, analytics, backtesting, API, reports and frontend."
)
p(
    "The platform is suitable for academic study and research because it keeps raw data, processing steps and analytical "
    "results separate and reproducible. It is not a profit-guaranteeing trading system; backtest results contain "
    "survivorship bias and other documented limitations. Future work can add real-time data, machine-learning forecasting, "
    "portfolio optimisation, advanced strategy testing, cloud deployment, richer visualisation and anomaly detection. In "
    "summary, the project shows a complete and extensible application of MongoDB and big-data analytics to a realistic "
    "financial dataset."
)
pagebreak()

h1("9. REFERENCES")
refs = [
    "MongoDB Documentation. https://www.mongodb.com/docs/manual/",
    "MongoDB Aggregation Pipeline. https://www.mongodb.com/docs/manual/aggregation/",
    "FastAPI Documentation. https://fastapi.tiangolo.com/",
    "React Documentation. https://react.dev/",
    "Python Documentation. https://docs.python.org/3/",
    "Apache Spark Documentation. https://spark.apache.org/docs/latest/",
    "Pandas Documentation. https://pandas.pydata.org/docs/",
    "yfinance: Yahoo Finance market data download library. https://github.com/ranaroussi/yfinance",
    "National Stock Exchange of India (NSE) market data. https://www.nseindia.com/",
    "BSE Ltd. market data. https://www.bseindia.com/",
    "Project repository documentation and implementation files: README.md, ABOUT.txt, database/SCHEMA.md, docs/ANALYTICS.md, docs/BACKTESTING.md, docs/BIGDATA.md, docs/PERFORMANCE.md, docs/PROCESSING.md, docs/IMPORTER.md, backend/app/** and tests/**.",
]
for i, r in enumerate(refs, 1):
    n(f"{i}. {r}")

# ---------------------------------------------------------------------------
# PDF rendering (ReportLab) — two passes so the TOC has real page numbers.
# ---------------------------------------------------------------------------
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (  # noqa: E402
    BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle, XPreformatted,
)


def register_fonts() -> tuple[str, str, str, str]:
    mapping = {
        "TNR": "times.ttf", "TNR-Bold": "timesbd.ttf",
        "TNR-Italic": "timesi.ttf", "TNR-BoldItalic": "timesbi.ttf",
    }
    for name, filename in mapping.items():
        path = FONTS / filename
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))
            mapping[name] = name
        else:
            mapping[name] = "Times-Roman" if "Bold" not in name else "Times-Bold"
    return mapping["TNR"], mapping["TNR-Bold"], mapping["TNR-Italic"], mapping["TNR-BoldItalic"]


REG, BOLD, ITAL, BOLDITAL = register_fonts()

S = {
    "h1": ParagraphStyle("H1", fontName=BOLD, fontSize=15, leading=19, spaceBefore=12, spaceAfter=9, alignment=TA_LEFT, keepWithNext=1),
    "h2": ParagraphStyle("H2", fontName=BOLD, fontSize=13, leading=17, spaceBefore=9, spaceAfter=6, alignment=TA_LEFT, keepWithNext=1),
    "p": ParagraphStyle("Body", fontName=REG, fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6),
    "b": ParagraphStyle("Bullet", fontName=REG, fontSize=12, leading=18, alignment=TA_JUSTIFY, leftIndent=18, bulletIndent=4, spaceAfter=3, bulletFontName=REG),
    "n": ParagraphStyle("Number", fontName=REG, fontSize=12, leading=18, alignment=TA_JUSTIFY, leftIndent=18, bulletIndent=0, spaceAfter=3),
    "cap": ParagraphStyle("Caption", fontName=ITAL, fontSize=10, leading=13, alignment=TA_CENTER, spaceBefore=3, spaceAfter=9),
    "th": ParagraphStyle("TableHead", fontName=BOLD, fontSize=10, leading=13, alignment=TA_LEFT),
    "td": ParagraphStyle("TableCell", fontName=REG, fontSize=10, leading=13, alignment=TA_LEFT),
    "toc": ParagraphStyle("TOC", fontName=REG, fontSize=11.5, leading=15, alignment=TA_LEFT),
    "tochead": ParagraphStyle("TOCHead", fontName=BOLD, fontSize=15, leading=19, alignment=TA_CENTER, spaceAfter=12),
    "code": ParagraphStyle("Code", fontName="Courier", fontSize=8.5, leading=11, alignment=TA_LEFT),
    "coverbig": ParagraphStyle("CoverBig", fontName=BOLD, fontSize=18, leading=23, alignment=TA_CENTER, spaceAfter=10),
    "cover": ParagraphStyle("Cover", fontName=REG, fontSize=12.5, leading=18, alignment=TA_CENTER, spaceAfter=5),
    "coverbold": ParagraphStyle("CoverBold", fontName=BOLD, fontSize=13, leading=18, alignment=TA_CENTER, spaceAfter=6),
    "coversmall": ParagraphStyle("CoverSmall", fontName=REG, fontSize=11, leading=15, alignment=TA_CENTER, spaceAfter=4),
}


def clean_markup(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).replace("&amp;", "&")


def pdf_table(header, rows, widths):
    if widths is None:
        widths = [CONTENT_W / len(header)] * len(header)
    scale = CONTENT_W / sum(widths)
    widths = [w * scale for w in widths]
    data = [[Paragraph(c, S["th"]) for c in header]]
    data += [[Paragraph(c, S["td"]) for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#555555")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E8E8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def cover_flowables():
    from reportlab.platypus import Paragraph as P
    f = [Spacer(1, 12 * mm)]
    lines = [
        ("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", "coverbold"),
        ("Jnana Sangama, Belagavi – 590018", "cover"),
        ("Big Data Analytics (BCS714D)", "cover"),
        ("PROJECT REPORT ON", "cover"),
    ]
    for text, style in lines:
        f.append(P(text, S[style]))
    f.append(Spacer(1, 8 * mm))
    f.append(P("BHARATMARKET ANALYTICS", S["coverbig"]))
    f.append(P("MongoDB-Based Indian Stock Market Big-Data Storage, Processing and Analytics Platform", S["cover"]))
    f.append(Spacer(1, 8 * mm))
    f.append(P("DEPARTMENT OF CSE (ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", S["coverbold"]))
    f.append(Spacer(1, 6 * mm))
    f.append(P("Submitted by:", S["cover"]))
    f.append(Spacer(1, 3 * mm))
    for i in range(1, 5):
        f.append(P(f"[Student Name {i}] ([USN {i}])", S["cover"]))
    f.append(Spacer(1, 6 * mm))
    f.append(P("Under the Guidance of", S["cover"]))
    f.append(P("[Guide Name]", S["coverbold"]))
    f.append(P("[Guide Designation]", S["cover"]))
    f.append(Spacer(1, 6 * mm))
    f.append(P("Wayanamac Education Trust®", S["cover"]))
    f.append(P("DON BOSCO INSTITUTE OF TECHNOLOGY", S["coverbold"]))
    f.append(P("Kumbalagodu, Mysore Road, Bengaluru – 560074", S["cover"]))
    f.append(Spacer(1, 4 * mm))
    f.append(P("(An Autonomous Institution under VTU, Accredited by NBA & NAAC with 'A' Grade, Approved by AICTE, New Delhi, Recognized by Government of Karnataka)", S["coversmall"]))
    f.append(Spacer(1, 4 * mm))
    f.append(P(YEAR, S["coverbold"]))
    return f


def build_story(toc_entries=None, collect=False, collected=None):
    story = cover_flowables()
    story.append(PageBreak())
    story.append(Paragraph("TABLE OF CONTENTS", S["tochead"]))
    if toc_entries is None:
        story.append(Paragraph("Table of contents is generated in the final PDF.", S["p"]))
    else:
        data = [["Sl. No.", "CONTENTS", "Page No."]]
        for label, page in toc_entries:
            match = re.match(r"^(\d+(?:\.\d+)*)\.?\s", label)
            data.append([match.group(1) if match else "", label, str(page)])
        t = Table(data, colWidths=[45, 350, 65], repeatRows=1, hAlign="CENTER")
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), BOLD),
            ("FONTNAME", (1, 1), (1, -1), REG),
            ("FONTSIZE", (0, 0), (-1, -1), 11.5),
            ("LEADING", (0, 0), (-1, -1), 15),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (2, 0), (2, -1), "RIGHT"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ("TOPPADDING", (0, 0), (-1, -1), 1),
        ]))
        story.append(t)
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    for block in CONTENT:
        k = block["kind"]
        if k == "h1":
            story.append(Paragraph(block["text"], S["h1"]))
        elif k == "h2":
            story.append(Paragraph(block["text"], S["h2"]))
        elif k == "p":
            story.append(Paragraph(block["text"], S["p"]))
        elif k == "b":
            story.append(Paragraph(block["text"], S["b"], bulletText="•"))
        elif k == "n":
            story.append(Paragraph(block["text"], S["n"]))
        elif k == "table":
            story.append(pdf_table(block["header"], block["rows"], block.get("widths")))
            story.append(Paragraph(block["caption"], S["cap"]))
        elif k == "figure":
            path = Path(block["path"])
            if path.exists():
                iw, ih = Image(str(path)).imageWidth, Image(str(path)).imageHeight
                max_w = CONTENT_W
                max_h = block.get("max_h", 330)
                scale = min(max_w / iw, max_h / ih)
                img = Image(str(path))
                img.drawWidth, img.drawHeight = iw * scale, ih * scale
                story.append(KeepTogether([img, Paragraph(block["caption"], S["cap"])]))
        elif k == "code":
            pre = XPreformatted(block["text"], S["code"])
            t = Table([[pre]], colWidths=[CONTENT_W])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F4F4")),
                                   ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#AAAAAA")),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            story.append(t)
        elif k == "pagebreak":
            story.append(PageBreak())
    return story


def header_footer(canv, doc):
    canv.saveState()
    if doc.page > 2:
        canv.setFont(REG, 11)
        canv.drawString(36, A4_H - 34, "Big Data Analytics")
        canv.drawRightString(A4_W - 36, A4_H - 34, "BCS714D")
        canv.setLineWidth(0.5)
        canv.line(36, A4_H - 40, A4_W - 36, A4_H - 40)
        canv.setFont(REG, 11)
        canv.drawString(36, 36, "Department of CSE(AI&ML), DBIT")
        canv.drawCentredString(A4_W / 2, 36, "2026 - 2027")
        canv.drawRightString(A4_W - 36, 36, f"page {doc.page - 2}")
    canv.restoreState()


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, pagesize=A4, leftMargin=64, rightMargin=64,
                         topMargin=52, bottomMargin=52, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates([
            PageTemplate(id="Cover", frames=[frame], onPage=header_footer),
            PageTemplate(id="TOC", frames=[frame], onPage=header_footer),
            PageTemplate(id="Body", frames=[frame], onPage=header_footer),
        ])
        self.headings = []

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("H1", "H2"):
            self.headings.append((clean_markup(flowable.text), max(1, self.page - 2)))


def build_pdf():
    tmp = ROOT / "data" / "report_figures" / "_pass1.pdf"
    d1 = ReportDoc(str(tmp))
    d1.build(build_story(collect=True))
    headings = d1.headings
    d2 = ReportDoc(str(OUT_PDF))
    d2.build(build_story(toc_entries=headings))
    tmp.unlink(missing_ok=True)
    return headings

# ---------------------------------------------------------------------------
# DOCX rendering (python-docx) — editable copy with static TOC from the PDF.
# ---------------------------------------------------------------------------
from docx import Document  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt  # noqa: E402


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def add_field(paragraph, instruction):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, sep, text, end):
        run._r.append(el)


def set_page_numbering(section):
    sect_pr = section._sectPr
    pg = sect_pr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sect_pr.append(pg)
    pg.set(qn("w:start"), "1")


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_after = Pt(6)
    for name, size, before, after in [("Heading 1", 15, 12, 8), ("Heading 2", 13, 9, 6), ("Heading 3", 12, 6, 4)]:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = None
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap = doc.styles["Caption"]
    cap.font.name = "Times New Roman"
    cap.font.size = Pt(10)
    cap.font.italic = True
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(8)
    bullet = doc.styles["List Bullet"]
    bullet.font.name = "Times New Roman"
    bullet.font.size = Pt(12)
    bullet.paragraph_format.left_indent = Inches(0.35)
    bullet.paragraph_format.first_line_indent = Inches(-0.2)
    bullet.paragraph_format.line_spacing = 1.5
    bullet.paragraph_format.space_after = Pt(3)


def add_rich_text(paragraph, text):
    """Handle a small subset of inline markup: <b>...</b>."""
    parts = re.split(r"(<b>.*?</b>)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("<b>") and part.endswith("</b>"):
            run = paragraph.add_run(part[3:-4])
            run.bold = True
        else:
            paragraph.add_run(part)


def add_cover(doc):
    center = WD_ALIGN_PARAGRAPH.CENTER
    lines = [
        ("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", 15, True, 0),
        ("Jnana Sangama, Belagavi – 590018", 12, False, 0),
        ("Big Data Analytics (BCS714D)", 12, False, 14),
        ("PROJECT REPORT ON", 12, False, 8),
        ("BHARATMARKET ANALYTICS", 18, True, 8),
        ("MongoDB-Based Indian Stock Market Big-Data Storage, Processing and Analytics Platform", 12.5, False, 10),
        ("DEPARTMENT OF CSE (ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)", 13, True, 14),
        ("Submitted by:", 12, False, 8),
    ]
    for text, size, bold, after in lines:
        par = doc.add_paragraph()
        par.alignment = center
        par.paragraph_format.space_after = Pt(after)
        par.paragraph_format.line_spacing = 1.15
        run = par.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold
    for i in range(1, 5):
        par = doc.add_paragraph()
        par.alignment = center
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.line_spacing = 1.15
        par.add_run(f"[Student Name {i}] ([USN {i}])").font.size = Pt(12)
    rest = [
        ("Under the Guidance of", 12, False, 8),
        ("[Guide Name]", 13, True, 2),
        ("[Guide Designation]", 12, False, 16),
        ("Wayanamac Education Trust®", 12, False, 2),
        ("DON BOSCO INSTITUTE OF TECHNOLOGY", 13, True, 2),
        ("Kumbalagodu, Mysore Road, Bengaluru – 560074", 12, False, 10),
        ("(An Autonomous Institution under VTU, Accredited by NBA & NAAC with 'A' Grade, Approved by AICTE, New Delhi, Recognized by Government of Karnataka)", 10.5, False, 16),
        (YEAR, 13, True, 0),
    ]
    for text, size, bold, after in rest:
        par = doc.add_paragraph()
        par.alignment = center
        par.paragraph_format.space_after = Pt(after)
        par.paragraph_format.line_spacing = 1.15
        run = par.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold


def add_toc(doc, headings):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("TABLE OF CONTENTS")
    run.bold = True
    run.font.size = Pt(15)
    title.paragraph_format.space_after = Pt(12)
    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for cell, text in zip(hdr, ["Sl. No.", "CONTENTS", "Page No."]):
        cell.text = text
        for par in cell.paragraphs:
            par.runs[0].bold = True
            par.runs[0].font.size = Pt(11)
        set_cell_shading(cell, "E8E8E8")
    set_repeat_header(t.rows[0])
    for label, page in headings:
        cells = t.add_row().cells
        match = re.match(r"^(\d+(?:\.\d+)*)\.?\s", label)
        cells[0].text = match.group(1) if match else ""
        cells[1].text = label
        cells[2].text = str(page)
        cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for cell in cells:
            for par in cell.paragraphs:
                par.paragraph_format.space_after = Pt(0)
                par.paragraph_format.line_spacing = 1.0
                for r in par.runs:
                    r.font.size = Pt(11)
    for row in t.rows:
        row.cells[0].width = Inches(0.7)
        row.cells[1].width = Inches(4.7)
        row.cells[2].width = Inches(0.9)


def add_body_header_footer(section):
    section.header.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.text = "Big Data Analytics\t\tBCS714D"
    hp.paragraph_format.space_after = Pt(0)
    for r in hp.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.text = "Department of CSE(AI&ML), DBIT\t2026 - 2027\tpage "
    fp.paragraph_format.space_after = Pt(0)
    for r in fp.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
    add_field(fp, " PAGE ")


def build_docx(headings):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    sec.left_margin, sec.right_margin = Inches(0.9), Inches(0.9)
    sec.top_margin, sec.bottom_margin = Inches(0.8), Inches(0.8)
    setup_styles(doc)
    add_cover(doc)

    toc_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    toc_sec.page_width, toc_sec.page_height = Inches(8.27), Inches(11.69)
    toc_sec.left_margin, toc_sec.right_margin = Inches(0.9), Inches(0.9)
    toc_sec.top_margin, toc_sec.bottom_margin = Inches(0.8), Inches(0.8)
    add_toc(doc, headings)

    body_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    body_sec.page_width, body_sec.page_height = Inches(8.27), Inches(11.69)
    body_sec.left_margin, body_sec.right_margin = Inches(0.9), Inches(0.9)
    body_sec.top_margin, body_sec.bottom_margin = Inches(0.8), Inches(0.8)
    set_page_numbering(body_sec)
    add_body_header_footer(body_sec)

    for block in CONTENT:
        k = block["kind"]
        if k == "h1":
            doc.add_heading(block["text"], level=1)
        elif k == "h2":
            doc.add_heading(block["text"], level=2)
        elif k == "p":
            par = doc.add_paragraph()
            add_rich_text(par, block["text"])
        elif k == "b":
            par = doc.add_paragraph(style="List Bullet")
            add_rich_text(par, block["text"])
        elif k == "n":
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.3)
            add_rich_text(par, block["text"])
        elif k == "code":
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.25)
            run = par.add_run(block["text"])
            run.font.name = "Courier New"
            run.font.size = Pt(8.5)
            par.paragraph_format.line_spacing = 1.0
        elif k == "table":
            t = doc.add_table(rows=1, cols=len(block["header"]))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            hdr = t.rows[0].cells
            for cell, text in zip(hdr, block["header"]):
                cell.text = text
                set_cell_shading(cell, "E8E8E8")
                for par in cell.paragraphs:
                    par.paragraph_format.space_after = Pt(0)
                    par.paragraph_format.line_spacing = 1.0
                    for r in par.runs:
                        r.bold = True
                        r.font.size = Pt(10)
                        r.font.name = "Times New Roman"
            set_repeat_header(t.rows[0])
            for row in block["rows"]:
                cells = t.add_row().cells
                for cell, text in zip(cells, row):
                    cell.text = text
                    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                    for par in cell.paragraphs:
                        par.paragraph_format.space_after = Pt(0)
                        par.paragraph_format.line_spacing = 1.0
                        for r in par.runs:
                            r.font.size = Pt(10)
                            r.font.name = "Times New Roman"
            if block.get("widths"):
                scale = 6.47 / sum(block["widths"])
                for row in t.rows:
                    for cell, w in zip(row.cells, block["widths"]):
                        cell.width = Inches(w * scale)
            cap = doc.add_paragraph(block["caption"], style="Caption")
        elif k == "figure":
            path = Path(block["path"])
            if path.exists():
                from PIL import Image as PILImage
                iw, ih = PILImage.open(path).size
                max_w_in, max_h_in = 6.25, block.get("max_h", 330) / 72.0
                scale = min(max_w_in / iw, max_h_in / ih)
                par = doc.add_paragraph()
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                par.add_run().add_picture(str(path), width=Inches(iw * scale))
                doc.add_paragraph(block["caption"], style="Caption")
        elif k == "pagebreak":
            doc.add_page_break()
    doc.save(str(OUT_DOCX))


if __name__ == "__main__":
    headings = build_pdf()
    build_docx(headings)
    print(f"PDF : {OUT_PDF}")
    print(f"DOCX: {OUT_DOCX}")
    print(f"TOC entries: {len(headings)}")
