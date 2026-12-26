import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timezone
from database import init_db, log_reading, get_recent_logs
from optimizer import APPLIANCE_KWH, calculate_savings, find_best_slot

init_db()

st.set_page_config(page_title="UK Smart Grid Optimizer", page_icon="⚡", layout="wide")

st.title("⚡ UK Smart Grid & EV Charging Optimizer")
st.markdown("Real-time National Grid carbon intensity tracker, SQLite data logger, and 48-hour green energy scheduler.")

UK_REGIONS = {
    "East England (Southend, Chelmsford, Cambridge)": 10,
    "London": 13,
    "South East England": 14,
    "South England": 12,
    "South West England": 11,
    "West Midlands": 8,
    "East Midlands": 9,
    "North West England": 3,
    "North East England": 4,
    "Yorkshire": 5,
    "North Wales & Merseyside": 6,
    "South Wales": 7,
    "North Scotland": 1,
    "South Scotland": 2,
}

st.sidebar.header("1. Location Settings")
search_mode = st.sidebar.radio("Search By:", ["UK Postcode Prefix", "UK Region"])

host = "api." + "carbonintensity.org.uk"

def fetch_grid_data(mode, query):
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    if mode == "UK Postcode Prefix":
        url = f"https://{host}/regional/intensity/{now_utc}/fw48h/postcode/{query}"
    else:
        url = f"https://{host}/regional/intensity/{now_utc}/fw48h/regionid/{query}"
        
    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            return None
        payload = res.json()
        if not payload or not payload.get("data"):
            return None
        return payload["data"]
    except requests.RequestException:
        return None

if search_mode == "UK Postcode Prefix":
    user_input = st.sidebar.text_input("Enter Outward Postcode (e.g., SS0, CM0, SW1, M1):", value="SS0").strip().upper()
    outcode = user_input.split(" ")[0] if user_input else ""
    grid_data = fetch_grid_data(search_mode, outcode) if outcode else None
    location_label = outcode
else:
    selected_region = st.sidebar.selectbox("Select Your UK Region:", list(UK_REGIONS.keys()))
    region_id = UK_REGIONS[selected_region]
    grid_data = fetch_grid_data(search_mode, region_id)
    location_label = selected_region

st.sidebar.divider()
st.sidebar.header("2. Appliance / EV Simulator")
selected_appliance = st.sidebar.selectbox("Select Load to Schedule:", list(APPLIANCE_KWH.keys()))
kwh_needed = APPLIANCE_KWH[selected_appliance]

if not grid_data:
    st.error(f"⚠️ Could not find grid data for **'{location_label}'**. Check that you used numbers instead of letters (e.g., **CM0** with a zero), or switch to **UK Region** in the sidebar.")
else:
    region_name = grid_data["shortname"]
    slots = grid_data["data"]
    current = slots[0]
    
    curr_carbon = current["intensity"]["forecast"]
    curr_rating = current["intensity"]["index"].upper()
    
    log_reading(region_name, curr_carbon, curr_rating, current["generationmix"])
    
    records = []
    for slot in slots:
        start_time = datetime.strptime(slot["from"], "%Y-%m-%dT%H:%MZ")
        records.append({
            "Time": start_time,
            "Carbon (gCO2/kWh)": slot["intensity"]["forecast"],
            "Rating": slot["intensity"]["index"]
        })
    df = pd.DataFrame(records)
    
    best_slot = find_best_slot(df)
    savings = calculate_savings(curr_carbon, best_slot["Carbon (gCO2/kWh)"], kwh_needed)
    
    st.subheader(f"Live Status: {region_name} ({location_label})")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Current Carbon", f"{curr_carbon} gCO2/kWh", delta=curr_rating, delta_color="inverse")
    col2.metric("Optimal Green Window", best_slot["Time"].strftime("%a %H:%M"), f"{best_slot['Carbon (gCO2/kWh)']} gCO2/kWh")
    col3.metric("Carbon Reduction", f"{savings['percent_reduction']}%", "By scheduling smartly")
    col4.metric(f"CO₂ Saved ({kwh_needed} kWh)", f"{savings['kg_saved']} kg", f"{savings['grams_saved']} g saved")
    
    if curr_rating in ["VERY LOW", "LOW"]:
        st.success(f"✅ **Great time to run your {selected_appliance}!** Grid carbon in {region_name} is currently **{curr_rating}**.")
    else:
        st.warning(f"⏳ **Delay your {selected_appliance}.** Wait until **{best_slot['Time'].strftime('%A at %H:%M')}** to save **{savings['kg_saved']} kg of CO₂**.")

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("48-Hour Carbon Forecast")
        st.line_chart(df.set_index("Time")["Carbon (gCO2/kWh)"])
        
    with chart_col2:
        st.subheader("Current Power Generation Mix (%)")
        mix_df = pd.DataFrame(current["generationmix"])
        mix_df = mix_df[mix_df["perc"] > 0].sort_values(by="perc", ascending=False)
        st.bar_chart(mix_df.set_index("fuel")["perc"])

    st.divider()
    st.subheader("🗄️ Historical Database Audit Log (SQLite)")
    history_df = get_recent_logs(15)
    st.dataframe(history_df, use_container_width=True)
