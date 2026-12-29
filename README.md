# NameHunt

NameHunt is a lightweight, signal-driven domain discovery engine that detects early-stage startups, analyzes their domain usage, and identifies high-value domain acquisition opportunities.

## 🚀 Overview

The goal of NameHunt is to automate the process of:

* Detecting new startup names from early signals
* Checking domain availability (.com, .ai, etc.)
* Identifying mismatches between current domain usage and better alternatives
* Scoring opportunities for potential domain acquisition

This is designed as a small-scale, automated side project with low inventory and fast turnover.

---

## ⚙️ Features

### 1. Startup Detection

Scrapes early-stage startup sources such as:

* Hacker News (Show HN)
* GitHub (repos/orgs)
* BetaList

Planned, not built yet: Indie Hackers, AngelList.

---

### 2. Name Normalization

Converts startup names into domain-friendly formats.

Example:
Vector Flow AI → vectorflowai

---

### 3. Domain Availability Checker

Checks availability for:

* startupname.com
* startupname.ai

Prefix variations (`getstartupname.com`, `usestartupname.com`) were left out to keep inventory low; see [docs/decisions.md](docs/decisions.md).

---

### 4. Current Domain Detection

Identifies which domain the startup is currently using.

Example:
Startup: VectorFlow
Using: vectorflow.dev

---

### 5. Domain Mismatch Analyzer

Compares:

* Available domains
* Current domain in use

Generates insights such as:

* High opportunity (exact .com available)
* Medium opportunity (.ai available)
* Low opportunity (strong domain already in use)

---

### 6. Scoring System

Assigns a score (0–100) based on:

* Domain availability
* Brand-domain mismatch
* Simplicity of name

---

### 7. Notifications

Sends alerts when high-quality opportunities are found.

---

## 🧱 Project Structure

```
namehunt/
├── scraper/           # Fetch startup names
├── normalizer/        # Clean and format names
├── domain_checker/    # Check domain availability
├── analyzer/          # Score and evaluate opportunities
├── notifier/          # Send alerts (Telegram/Slack)
├── db/                # Store logs and results
├── tests/             # Unit and integration tests (pytest)
├── main.py            # Entry point
```

## 🚀 Quick Start

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # optional: fill in Telegram / Slack credentials
.venv/bin/pytest -q    # run tests (offline, mocked HTTP/WHOIS)
.venv/bin/python main.py
```

---

## 🛠️ Tech Stack

* Python
* Requests / BeautifulSoup
* SQLite
* Cron jobs
* Docker (planned)

---

## 🎯 Philosophy

* Low inventory
* Signal-based acquisition
* Fast decision making
* Minimal manual effort
* Small but consistent returns

---

## 📌 Status

🚧 Work in progress — building core modules step by step.

---

## 🔮 Future Improvements

* Add more startup data sources
* Improve scoring using ML
* Build dashboard for insights
* Convert into SaaS tool

---

## 🤝 Contribution

This is currently a personal project, but ideas and improvements are welcome.
