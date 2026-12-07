# Getting started: run BharatMarket Analytics step by step (Windows)

This guide takes you from a fresh Windows PC to a working dashboard with real data. There are two ways to run the project. Pick **one**.

| Way | You install | Use it when |
|---|---|---|
| **A. Docker** (recommended) | Docker Desktop and Git | you want to run the app with the least setup |
| **B. Local** | Python, Node.js, MongoDB and Git | you want to change the code and run it directly |

The two ways keep **separate databases**: data loaded in one does not appear in the other. Both use port 8000, so do not run them at the same time (or change a port).

> **Tested:** the main steps of way A (start, fill the database, backtest) were run on Windows 10 Home with Docker 29.9.3 and Compose 5.7.1 on 29 November 2026.
> Way B, "Updating the data" and the optional extras come from the project's other documents and script options, and were not run as part of writing this guide.

Run every command in **PowerShell**, from the project folder, unless a step says otherwise.

---

## A. Run with Docker

### Step 1. Check virtualization

Open **Task Manager > Performance > CPU**. It must show **Virtualization: Enabled**. If it is disabled, enable it in your PC's BIOS/UEFI settings.

### Step 2. Install WSL (once)

Docker Desktop needs the Windows Subsystem for Linux. Open PowerShell **as Administrator** and run:

```powershell
wsl.exe --install --no-distribution
```

Then **restart** the PC (use *Restart*, not *Shut down*). Afterwards, check it:

```powershell
wsl.exe --status
```

It should report `Default Version: 2`. If Docker Desktop later says WSL needs an update, run `wsl.exe --update` as Administrator.

### Step 3. Install Docker Desktop and Git (once)

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and [Git](https://git-scm.com/download/win).
2. Start Docker Desktop, accept its terms if it asks, and wait until it says the engine is running.
3. Check it from a new PowerShell window:

```powershell
docker version
```

You should see both a **Client** and a **Server** section.

### Step 4. Get the code (once)

```powershell
git clone https://github.com/MrBKiran/Bharat-Market-Analytics BharatMarketAnalytics
cd BharatMarketAnalytics
```

If you already have the folder, just `cd` into it. No `.env` file is needed for Docker.

### Step 5. Build and start the app

```powershell
docker compose up --build -d
```

The first run downloads about 2 GB and takes a few minutes. Later starts take seconds. Then check both containers:

```powershell
docker compose ps
```

`app` and `mongo` should both show **healthy** (the app can take up to a minute).

| Address | What it is |
|---|---|
| http://127.0.0.1:8000 | dashboard |
| http://127.0.0.1:8000/docs | API documentation, where you can try each endpoint |
| http://127.0.0.1:8000/api/health | health check (app and database) |

At this point the database has 16 instruments and **no prices**, so the overview says analytics have not been computed. Step 6 fixes that.

### Step 6. Fill the database (once)

Run these **in order**. Each one needs the one before it.

**6.1 Download** daily price history from Yahoo Finance into `data\raw\yfinance\1d\`:

```powershell
docker compose exec app python scripts/download_data.py yfinance --interval 1d
```

**6.2 Import** the files into MongoDB:

```powershell
docker compose exec app python scripts/import_data.py import data/raw/yfinance --auto-register
```

**6.3 Clean and adjust** the prices:

```powershell
docker compose exec app python scripts/process_data.py all
```

**6.4 Compute** indicators and market analytics:

```powershell
docker compose exec app python scripts/analyze_data.py all
```

**6.5 Backtest** the strategies (optional; fills the comparison table on the Backtesting page):

```powershell
docker compose exec app python scripts/backtest.py compare
```

**6.6 Check** what is stored:

```powershell
docker compose exec app python scripts/import_data.py summary
```

For reference, the run on 29 November 2026 gave the figures below. Yours will differ as new trading days are added.

| Stage | Result |
|---|---|
| Download | 16 instruments, 99,812 rows, about 12 MB |
| Import | 99,726 rows stored; 86 rejected as inconsistent (high/low contradicts open/close) |
| Processing | 99,193 adjusted rows |
| Analysis | 98,985 indicator documents, 21 analyses |
| Backtests | 70 runs (10 stocks x 7 strategies) |

The Yahoo Finance source is unofficial and for personal or research use only (see [DATA_SOURCES.md](DATA_SOURCES.md)).

### Step 7. Use the dashboard

Open http://127.0.0.1:8000 and reload the page after Step 6.

| Page | Address | Notes |
|---|---|---|
| Overview | `/` | market summary |
| Stock chart | `/stock` | price chart with indicators |
| Compare | `/compare` | compare instruments |
| Sectors | `/sectors` | sector performance |
| Search | `/search` | find instruments |
| Backtesting | `/backtest` | test a strategy; saved runs |
| Reports | `/reports` | download CSV, Excel or PDF |
| Performance | `/performance` | benchmark results; needs a separate run ([PERFORMANCE.md](PERFORMANCE.md)) |
| Data & imports | `/data` | upload and import files |

A backtest is not a forecast. The stock list is today's index members (survivorship bias), so read [BACKTESTING.md](BACKTESTING.md) before relying on a number.

---

## Everyday use (Docker)

Start Docker Desktop first.

| Goal | Command |
|---|---|
| Start | `docker compose up -d` |
| Check health | `docker compose ps` |
| Watch the app's logs (Ctrl+C to leave) | `docker compose logs -f app` |
| Stop, keeping all data | `docker compose down` |
| Get new code and rebuild | `git pull`, then `docker compose up --build -d` |
| Use another port | `$env:APP_PORT=8765; docker compose up -d`, then open http://127.0.0.1:8765 |

> **Warning:** `docker compose down -v` **deletes the database**. Never add `-v` unless you mean to start over. Your files in `data\` are not deleted.

### Updating the data

Download the files again (`--force` replaces the old files), then repeat the import, processing and analysis:

```powershell
docker compose exec app python scripts/download_data.py yfinance --interval 1d --force
```

```powershell
docker compose exec app python scripts/import_data.py import data/raw/yfinance --auto-register
```

```powershell
docker compose exec app python scripts/process_data.py all
```

```powershell
docker compose exec app python scripts/analyze_data.py all
```

The import adds new trading days and counts days already stored as duplicates. It does **not** overwrite stored prices. If Yahoo has since revised past prices (for example after a stock split),
the old values stay and the series can show a false jump. In that case, start over: back up anything you need, run `docker compose down -v`, then repeat Steps 5 and 6.

### Back up the database

```powershell
docker compose exec mongo mongodump --db BharatMarketDB --archive=/data/db/backup.archive
```

```powershell
docker compose cp mongo:/data/db/backup.archive .\bharatmarket-backup.archive
```

Restoring is described in [DOCKER.md](DOCKER.md). Keep a copy outside the project folder.

---

## B. Run locally (without Docker)

### Step 1. Install (once)

- Python **3.11**
- Node.js **24**
- MongoDB Community **8.x**, running on `localhost:27017`
- Git
- JDK **17** (only for the optional Spark features)

Check the versions:

```powershell
python --version
node --version
```

### Step 2. Get the code and set up Python (once)

Clone the project as in Step 4 of way A, then:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

The requirements include PySpark, a download of about 456 MB.

```powershell
Copy-Item .env.example .env
```

Run the copy only the first time, because it overwrites an existing `.env`. The defaults work for a local MongoDB. Set `JAVA_HOME` in `.env` only if you will use Spark. Never commit `.env`.

### Step 3. Create the database (once)

```powershell
.venv\Scripts\python scripts\init_db.py
```

This is safe to run again; it never deletes data.

### Step 4. Fill the database (once)

```powershell
.venv\Scripts\python scripts\download_data.py yfinance --interval 1d
```

```powershell
.venv\Scripts\python scripts\import_data.py import data\raw\yfinance --auto-register
```

```powershell
.venv\Scripts\python scripts\process_data.py all
```

```powershell
.venv\Scripts\python scripts\analyze_data.py all
```

```powershell
.venv\Scripts\python scripts\backtest.py compare
```

The last command is optional. The download skips files that are already in `data\`.

### Step 5. Start the app

The first time (this also builds the dashboard):

```powershell
.venv\Scripts\python scripts\serve.py --build
```

Afterwards:

```powershell
.venv\Scripts\python scripts\serve.py
```

Open http://127.0.0.1:8000. Stop the app with **Ctrl+C**. For development modes (auto-reload, the dashboard's dev server), see [RUNNING.md](RUNNING.md).

### Step 6. Run the tests (optional)

```powershell
.venv\Scripts\python -m pytest -v
```

For the dashboard tests, run `npm install` once and then `npm test` inside the `frontend` folder.

---

## Optional extras

| Extra | Where to read |
|---|---|
| Intraday bars (for example `--interval 5m`; Yahoo gives a limited history) | [DATA_SOURCES.md](DATA_SOURCES.md) |
| Kaggle datasets (needs a Kaggle token) | [DATA_SOURCES.md](DATA_SOURCES.md) |
| Your own CSV or Excel files | [IMPORTER.md](IMPORTER.md) |
| Spark analyses | [BIGDATA.md](BIGDATA.md); with Docker, see [DOCKER.md](DOCKER.md) |
| Performance tests | [PERFORMANCE.md](PERFORMANCE.md) |
| Sharing the app on a network (**read the security notes first**) | [DOCKER.md](DOCKER.md), [RUNNING.md](RUNNING.md) |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `WSL_E_WSL_OPTIONAL_COMPONENT_REQUIRED` | do way A, Step 2, and restart the PC |
| `failed to connect to the docker API` | start Docker Desktop and wait until the engine is running |
| `docker version` returns `500 Internal Server Error` just after starting Docker Desktop | wait a minute and try again |
| `ports are not available` or the port is already in use | Docker: `$env:APP_PORT=8765; docker compose up -d`. Local: `scripts\serve.py --port 9000` |
| `app` is `unhealthy` or keeps restarting | `docker compose logs app` |
| Overview says analytics have not been computed | run the "Fill the database" steps, then reload the page |
| Code changes have no effect in Docker | rebuild: `docker compose up --build -d` |
| `No importable files found` when using Git Bash | use relative paths (`data/raw/...`) or PowerShell |
| Local: the app cannot reach the database | check that the MongoDB service is running on `localhost:27017` |
| Local: `--build` says Node.js was not found | install Node.js 24 and open a new terminal |

More detail: [DOCKER.md](DOCKER.md) and [RUNNING.md](RUNNING.md).
