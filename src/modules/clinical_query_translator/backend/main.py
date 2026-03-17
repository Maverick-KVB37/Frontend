from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import time
import hashlib
import json
from datetime import datetime, timedelta

from database import db
from models import LabQueryRequest
from query_parser import QueryParser
from mongo_query_generator import MongoQueryGenerator

app = FastAPI(title="Clinical Query Translator API")

# Setup CORS for frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analytics/lab-query")
async def execute_lab_query(request_body: dict):
    try:
        start_time = time.time()
        
        # 1. Parse and validate the query payload
        ast = QueryParser.parse(request_body)
        
        # 2. Generate MongoDB Pipeline mapped from AST
        pipeline = MongoQueryGenerator.generate_pipeline(ast)
        
        # 3. Execute Pipeline against LabResult collection
        if db is None:
            raise HTTPException(status_code=500, detail="Database connection not initialized")
            
        # Standard PyMongo synchronous aggregation
        results = list(db["lab_results"].aggregate(pipeline))
        patient_ids = [str(r["_id"]) for r in results if "_id" in r]
        
        execution_ms = int((time.time() - start_time) * 1000)

        # Optional Validation: Hash and Log query execution for auditing
        query_str = json.dumps(request_body, sort_keys=True)
        query_hash = hashlib.sha256(query_str.encode('utf-8')).hexdigest()
        
        db["lab_queries"].insert_one({
            "query_hash": query_hash,
            "raw_query": request_body,
            "executed_by": "anonymous",
            "execution_time_ms": execution_ms,
            "result_count": len(patient_ids),
            "created_at": datetime.utcnow()
        })

        return {
            "status": "success",
            "count": len(patient_ids),
            "patients": patient_ids,
            "execution_ms": execution_ms
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/patients/cohort")
async def get_patients_cohort(criteria_hash: str = Query(..., description="Hash of the cohort criteria")):
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Database connection not initialized")
            
        cohort = db["patient_cohorts"].find_one({"criteria_hash": criteria_hash})
        if not cohort:
            raise HTTPException(status_code=404, detail="Cohort not found or auto-expired by TTL.")

        return {
            "status": "success",
            "cohort_name": cohort.get("cohort_name"),
            "count": len(cohort.get("patient_ids", [])),
            "patients": cohort.get("patient_ids", [])
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/alerts/critical")
async def get_critical_alerts(test_code: str = Query(..., description="Test code to check for critical spikes")):
    try:
        if db is None:
            raise HTTPException(status_code=500, detail="Database connection not initialized")

        # Programmatically trigger a critical spike query
        simulated_query = {
            "query_type": "pattern",
            "conditions": [{"type": "pattern", "test_code": test_code, "pattern_type": "critical_spike"}]
        }
        ast = QueryParser.parse(simulated_query)
        pipeline = MongoQueryGenerator.generate_pipeline(ast)
        
        results = list(db["lab_results"].aggregate(pipeline))
        patient_ids = [str(r["_id"]) for r in results if "_id" in r]
        
        return {
            "status": "success",
            "count": len(patient_ids),
            "patients": patient_ids
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Optional execution entry point for testing
    uvicorn.run("main:app", host="0.0.0.0", port=3000, reload=True)
