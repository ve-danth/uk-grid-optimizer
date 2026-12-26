# ⚡ UK Smart Grid & EV Charging Optimizer

A full-stack Python web application that integrates with the UK National Grid ESO Carbon Intensity API to monitor regional electricity emissions, forecast 48-hour green energy windows, and calculate CO₂ savings for EV charging and household appliances.

## 🚀 Engineering Highlights
- **Real-Time API Ingestion:** Fetches live regional generation mix (wind, solar, nuclear, gas) and 48-hour carbon forecasts via REST API.
- **Defensive Error Handling:** Gracefully handles invalid UK outward postcodes and null API payloads with automatic regional fallback routing.
- **Modular Architecture:** Separated UI (`app.py`), optimization logic (`optimizer.py`), and data persistence (`database.py`).
- **Relational Data Logging:** Persists historical grid snapshots into an SQLite database (`grid_history.db`).
- **Automated Unit Testing:** Verified core calculation math and edge cases using `pytest`.

## 🛠️ Tech Stack
Python 3 | Streamlit | Pandas | SQLite3 | Pytest | National Grid Carbon Intensity API
