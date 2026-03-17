from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional, Any
from datetime import datetime

# --- MongoDB Document Models ---

class LabResult(BaseModel):
    patient_id: str
    test_code: str
    test_name: Optional[str] = None
    value: float
    unit: Optional[str] = None
    timestamp: datetime
    is_abnormal: bool = False

    model_config = ConfigDict(populate_by_name=True)

class LabQueryRecord(BaseModel):
    query_hash: str
    raw_query: dict
    executed_by: str = "anonymous"
    execution_time_ms: int = 0
    result_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = ConfigDict(populate_by_name=True)

class PatientCohortRecord(BaseModel):
    cohort_name: str
    criteria_hash: str
    patient_ids: List[str]
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    
    model_config = ConfigDict(populate_by_name=True)

# --- Request Models for the API ---

class ConditionNode(BaseModel):
    type: str # 'value', 'trend', 'pattern'
    test_code: str
    operator: Optional[str] = None
    value: Optional[float] = None
    trend_type: Optional[str] = None
    window: Optional[int] = None
    pattern_type: Optional[str] = None

class LabQueryRequest(BaseModel):
    query_type: str # 'value', 'trend', 'pattern', 'combination'
    conditions: List[ConditionNode]
