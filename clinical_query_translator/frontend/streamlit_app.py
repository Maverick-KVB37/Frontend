import streamlit as st
import requests
import json
import pandas as pd
import plotly.express as px

# Configuration
NODE_API_URL = "http://localhost:3000/analytics"

st.set_page_config(page_title="Clinical Query Translator", layout="wide")
st.title("🧪 Clinical Query Translator")
st.markdown("Translate clinical queries into MongoDB pipelines to find patient cohorts and lab anomalies.")

# Sidebar for querying
st.sidebar.header("Execute Lab Query")
query_type = st.sidebar.selectbox(
    "Query Type",
    ["value", "trend", "pattern", "combination"]
)

st.sidebar.markdown("---")

test_code = st.sidebar.text_input("Test Code (e.g., GLU, CREATININE, HBA1C)", value="GLU").upper()

conditions = []

if query_type == "value":
    operator = st.sidebar.selectbox("Operator", [">", "<", ">=", "<=", "="])
    value = st.sidebar.number_input("Threshold Value", value=150)
    conditions.append({"type": "value", "test_code": test_code, "operator": operator, "value": value})

elif query_type == "trend":
    trend_type = st.sidebar.selectbox("Trend Type", ["continuous_increase", "rate_of_change", "moving_average"])
    window = st.sidebar.number_input("Window (Number of tests or days)", min_value=1, value=3)
    conditions.append({"type": "trend", "test_code": test_code, "trend_type": trend_type, "window": window})

elif query_type == "pattern":
    pattern_type = st.sidebar.selectbox("Pattern", ["critical_spike", "continuous_increase", "continuous_decrease"])
    conditions.append({"type": "pattern", "test_code": test_code, "pattern_type": pattern_type})
    
elif query_type == "combination":
    st.sidebar.info("Combination query sends a pre-defined complex payload.")
    conditions = [
        {"type": "value", "test_code": "HBA1C", "operator": ">", "value": 7},
        {"type": "trend", "test_code": "GLU", "trend_type": "continuous_increase", "window": 3}
    ]

# Execute Query
if st.sidebar.button("Execute Query", type="primary"):
    payload = {
        "query_type": query_type,
        "conditions": conditions
    }
    
    with st.spinner("Translating and executing query..."):
        try:
            response = requests.post(f"{NODE_API_URL}/lab-query", json=payload)
            if response.status_code == 200:
                data = response.json()
                st.success(f"Query Successful! Found {data['count']} patients in {data.get('execution_ms', 0)}ms.")
                
                st.subheader("Query Payload")
                st.json(payload)
                
                if data['count'] > 0:
                    st.subheader("Matching Patient IDs Cohort")
                    st.write(data['patients'])
            else:
                st.error(f"Error: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("Failed to connect to the Node.js API. Is the server running on port 3000?")

st.markdown("---")

# Alerts Section
st.header("🚨 Active Clinical Alerts")
col1, col2 = st.columns([1, 2])

with col1:
    alert_test = st.text_input("Check Critical Spikes For:", value="CREATININE").upper()
    if st.button("Check Alerts"):
        with st.spinner("Checking anomalies..."):
            try:
                res = requests.get(f"{NODE_API_URL}/alerts/critical", params={"test_code": alert_test})
                if res.status_code == 200:
                    alert_data = res.json()
                    st.warning(f"Found {alert_data['count']} patients with recent critical spikes in {alert_test}.")
                    if alert_data['count'] > 0:
                        st.write(alert_data['patients'])
                else:
                    st.error(res.text)
            except Exception as e:
                st.error(f"Connection failed: {e}")

with col2:
    st.info("System automatically executes $shift window queries looking for >50% anomalous jumps between consecutive tests.")
