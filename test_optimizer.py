import pytest
import pandas as pd
from datetime import datetime
from optimizer import calculate_savings, find_best_slot

def test_calculate_savings_normal():
    # Current = 200g, Optimal = 50g, EV Charge = 60 kWh -> Saves 9,000g (9.0 kg, 75%)
    result = calculate_savings(current_carbon=200, best_carbon=50, kwh_needed=60.0)
    assert result["grams_saved"] == 9000.0
    assert result["kg_saved"] == 9.0
    assert result["percent_reduction"] == 75

def test_calculate_savings_already_optimal():
    # When current carbon is already lower than future slots, savings should be 0 (not negative)
    result = calculate_savings(current_carbon=40, best_carbon=120, kwh_needed=20.0)
    assert result["grams_saved"] == 0.0
    assert result["percent_reduction"] == 0

def test_find_best_slot():
    df = pd.DataFrame([
        {"Time": datetime(2026, 12, 26, 18, 0), "Carbon (gCO2/kWh)": 180},
        {"Time": datetime(2026, 12, 26, 2, 0), "Carbon (gCO2/kWh)": 45},
        {"Time": datetime(2026, 12, 26, 12, 0), "Carbon (gCO2/kWh)": 110},
    ])
    best = find_best_slot(df)
    assert best["Carbon (gCO2/kWh)"] == 45

def test_find_best_slot_empty_raises_error():
    empty_df = pd.DataFrame(columns=["Time", "Carbon (gCO2/kWh)"])
    with pytest.raises(ValueError):
        find_best_slot(empty_df)
