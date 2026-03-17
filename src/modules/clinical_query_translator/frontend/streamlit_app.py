import streamlit as st
import json
import pandas as pd
import plotly.express as px
import time
import sys
import os

# Add backend to path so we can import modules directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))
from query_parser import QueryParser
from mongo_query_generator import MongoQueryGenerator
from database import db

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
            start_time = time.time()
            
            # 1. Parse and validate the query payload
            ast = QueryParser.parse(payload)
            
            # 2. Generate MongoDB Pipeline mapped from AST
            pipeline = MongoQueryGenerator.generate_pipeline(ast)
            
            if db is None:
                st.error("Database connection not initialized.")
            else:
                # 3. Execute Pipeline against LabResult collection
                results = list(db["lab_results"].aggregate(pipeline))
                patient_ids = [str(r["_id"]) for r in results if "_id" in r]
                
                execution_ms = int((time.time() - start_time) * 1000)
                
                st.success(f"Query Successful! Found {len(patient_ids)} patients in {execution_ms}ms.")
                
                st.subheader("Query Payload")
                st.json(payload)
                
                if len(patient_ids) > 0:
                    st.subheader("Matching Patient IDs Cohort")
                    st.write(patient_ids)
        except ValueError as ve:
            st.error(f"Validation Error: {ve}")
        except Exception as e:
            st.error(f"Execution Error: {e}")

st.markdown("---")

# Alerts Section
st.header(" Active Clinical Alerts")
col1, col2 = st.columns([1, 2])

with col1:
    alert_test = st.text_input("Check Critical Spikes For:", value="CREATININE").upper()
    if st.button("Check Alerts"):
        with st.spinner("Checking anomalies..."):
            try:
                if db is None:
                    st.error("Database connection not initialized.")
                else:
                    simulated_query = {
                        "query_type": "pattern",
                        "conditions": [{"type": "pattern", "test_code": alert_test, "pattern_type": "critical_spike"}]
                    }
                    ast = QueryParser.parse(simulated_query)
                    pipeline = MongoQueryGenerator.generate_pipeline(ast)
                    
                    results = list(db["lab_results"].aggregate(pipeline))
                    patient_ids = [str(r["_id"]) for r in results if "_id" in r]
                    
                    st.warning(f"Found {len(patient_ids)} patients with recent critical spikes in {alert_test}.")
                    if len(patient_ids) > 0:
                        st.write(patient_ids)
            except Exception as e:
                st.error(f"Execution failed: {e}")

with col2:
    st.info("System automatically executes $shift window queries looking for >50% anomalous jumps between consecutive tests.")
