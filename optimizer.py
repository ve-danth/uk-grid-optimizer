import pandas as pd

# Typical UK household appliance/EV energy usage in kWh
APPLIANCE_KWH = {
    "EV Full Charge (60 kWh)": 60.0,
    "EV Top-Up (20 kWh)": 20.0,
    "Washing Machine Cycle (2.0 kWh)": 2.0,
    "Tumble Dryer Cycle (3.5 kWh)": 3.5,
    "Dishwasher Cycle (1.5 kWh)": 1.5,
}

def calculate_savings(current_carbon: int, best_carbon: int, kwh_needed: float) -> dict:
    """
    Calculates CO2 grams saved and percentage reduction by waiting 
    for the optimal green energy window.
    """
    if current_carbon <= 0 or kwh_needed <= 0:
        return {"grams_saved": 0.0, "kg_saved": 0.0, "percent_reduction": 0}
        
    current_emissions = current_carbon * kwh_needed
    optimal_emissions = best_carbon * kwh_needed
    
    grams_saved = max(0.0, current_emissions - optimal_emissions)
    kg_saved = round(grams_saved / 1000, 2)
    percent_reduction = max(0, round(((current_carbon - best_carbon) / current_carbon) * 100))
    
    return {
        "grams_saved": round(grams_saved, 1),
        "kg_saved": kg_saved,
        "percent_reduction": percent_reduction,
    }

def find_best_slot(df: pd.DataFrame) -> pd.Series:
    """Finds the 30-minute forecast slot with the lowest carbon intensity."""
    if df.empty:
        raise ValueError("Forecast DataFrame cannot be empty.")
    return df.loc[df["Carbon (gCO2/kWh)"].idxmin()]
