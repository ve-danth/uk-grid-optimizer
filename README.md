# ⚡ UK Smart Grid & EV Charging Optimizer

A full-stack Python web application that connects to the **UK National Grid ESO Carbon Intensity API** to monitor regional electricity generation, analyze 48-hour carbon forecasts, and calculate exact CO₂ savings for EV charging and household appliances.

---

## 🎯 Project Overview & Real-World Use Case
* **The Problem:** UK electricity carbon intensity fluctuates every 30 minutes depending on wind, solar, and fossil-fuel generation. Most households charge EVs or run heavy appliances during peak evening hours when grid emissions are highest.
* **The Solution:** Users enter any UK outward postcode (e.g., `SS0`, `CM0`, `SW1`) or select a region to view their live fuel mix, identify the cleanest upcoming 30-minute window over the next 48 hours, and calculate exact kilograms of CO₂ saved by delaying high-load appliances.

---

## 🏗️ System Architecture (Separation of Concerns)
To keep the codebase modular and testable, the application is separated into four distinct components:
* **`app.py` (Frontend & API Layer):** Built with **Streamlit** and **Requests** to fetch live JSON payloads, parse time-series intervals with **Pandas**, and render interactive KPI cards and charts.
* **`optimizer.py` (Business Logic Engine):** Isolates the core algorithms that scan 48-hour forecast DataFrames for minimum carbon slots and compute CO₂ reductions across household and EV loads.
* **`database.py` (Data Persistence):** Uses **SQLite3** to automatically log every regional query (timestamp, carbon intensity, and wind/solar/gas percentages) into a relational database for historical auditing.
* **`test_optimizer.py` (Quality Assurance):** Automated **Pytest** suite verifying calculation accuracy, zero-division boundaries, and empty-dataset exception handling.

---

## 🐛 Engineering Challenges & Solutions
1. **Dynamic UTC Timestamp Formatting:** The National Grid 48-hour regional endpoint requires strict ISO-8601 UTC timestamps (`YYYY-MM-DDTHH:MMZ`) in the URL path. Implemented dynamic UTC timestamp generation using Python's `datetime` and `timezone.utc` modules.
2. **Defensive Error Handling for User Typos:** During testing, malformed postcodes (such as typing `CMO` with a letter 'O' instead of `CM0`) caused the API to return an HTTP `200 OK` status with a `{"data": null}` payload rather than a `404` error. Added defensive payload validation alongside a **UK Region Dropdown** fallback.
3. **Testability & Refactoring:** Extracted mathematical logic out of the Streamlit UI into pure, type-hinted functions in `optimizer.py`, enabling `pytest` to run automated verification independently of the web server.

---

## 🛠️ Tech Stack
* **Language:** Python 3
* **Frontend & Data Analysis:** Streamlit, Pandas
* **Database:** SQLite3
* **Testing:** Pytest
* **Deployment:** GitHub + Streamlit Community Cloud

---

## 💻 Running Locally & Running Tests
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the automated pytest suite
pytest -v

# 3. Start the Streamlit web dashboard
streamlit run app.py
