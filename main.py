from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
import pandas as pd
import json

# Import your existing backend logic
from skill_gap_engine import SkillGapEngine
from recommendation_engine import IDPRecommender
from idp_generator import IDPGenerator

app = FastAPI(
    title="IDP Recommendation Engine API",
    description="Backend API for Employee Growth & Individual Development Plan Generation",
    version="1.0.0"
)

# ---------------------------------------------------------
# Request / Response Pydantic Schemas
# ---------------------------------------------------------
class IDPRequest(BaseModel):
    employee_id: Optional[str] = "EMP_CUSTOM"
    name: str
    target_role: str
    current_skills: Dict[str, int] # e.g., {"Python": 2, "SQL": 3}

class IDPResponse(BaseModel):
    name: str
    target_role: str
    skill_gaps: List[Dict]
    recommendations: List[Dict]
    quarterly_schedule: Dict[str, List[Dict]]

# ---------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------
@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "IDP Recommendation Engine API is running."
    }

@app.get("/api/roles")
def get_available_roles():
    """Returns all benchmark target roles available in the system along with full benchmarks."""
    try:
        with open("role_benchmarks.json", "r") as f:
            benchmarks = json.load(f)
        return {
            "roles": list(benchmarks.keys()),
            "benchmarks": benchmarks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load role benchmarks: {str(e)}")

@app.post("/api/generate-idp", response_model=IDPResponse)
def generate_idp(request: IDPRequest):
    """
    Ingests employee input profile, computes skill gap vectors,
    calculates match scores, and builds a quarterly IDP.
    """
    try:
        # 1. Initialize Engines
        gap_engine = SkillGapEngine(
            benchmarks_path="role_benchmarks.json",
            employees_path="employees_baseline.csv"
        )
        rec_engine = IDPRecommender(catalog_path="learning_catalog.csv")
        idp_engine = IDPGenerator()

        # 2. Compute Skill Gaps directly from user sliders & role benchmarks
        target_skills = gap_engine.role_benchmarks.get(request.target_role, {})
        gaps = []
        for skill, req_level in target_skills.items():
            curr_level = request.current_skills.get(skill, 1)
            gap_score = max(0, req_level - curr_level)
            priority = "Critical" if gap_score >= 3 else ("Moderate" if gap_score > 0 else "Proficient")
            
            gaps.append({
                "Skill": skill,
                "Current_Proficiency": curr_level,
                "Target_Proficiency": req_level,
                "Skill_Gap_Score": gap_score,
                "Priority": priority
            })
        gaps_df = pd.DataFrame(gaps)

        # 3. Generate Recommendations
        recs = rec_engine.generate_recommendations(gaps_df)
        recs_df = pd.DataFrame(recs) if isinstance(recs, list) else recs

        # 4. Build Quarterly Schedule
        idp_result = idp_engine.build_timeline_plan(recs_df)
        
        # Handle schedule output whether it returns a DataFrame or a string
        schedule = {}
        if isinstance(idp_result, pd.DataFrame) and not idp_result.empty:
            for quarter, group in idp_result.groupby("Target_Quarter"):
                schedule[quarter] = group.to_dict(orient="records")
        else:
            schedule = {"Q1 (Immediate)": []}

        recs_output = recs_df.to_dict(orient="records") if isinstance(recs_df, pd.DataFrame) and not recs_df.empty else []

        return {
            "name": request.name,
            "target_role": request.target_role,
            "skill_gaps": gaps,
            "recommendations": recs_output,
            "quarterly_schedule": schedule
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))