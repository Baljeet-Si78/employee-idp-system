import pandas as pd
from skill_gap_engine import SkillGapEngine
from recommendation_engine import IDPRecommender

class IDPGenerator:
    def __init__(self):
        pass

    def build_timeline_plan(self, rec_df):
        if rec_df.empty:
            return "No skill gaps identified. IDP not required."

        idp_schedule = []
        quarter_map = {
            "Critical": "Q1 (Immediate)", 
            "High": "Q1 (Immediate)", 
            "Moderate": "Q2 (Short-Term)"
        }

        for idx, row in rec_df.iterrows():
            priority = row["Priority"]
            target_quarter = quarter_map.get(priority, "Q3 (Long-Term)")
            
            idp_schedule.append({
                "Milestone": f"Goal {idx + 1}",
                "Target_Quarter": target_quarter,
                "Skill_To_Develop": row["skill"],
                "Action_Item": row["title"],
                "Type": row["type"],
                "Status": "Not Started",
                "Priority": priority
            })

        df_idp = pd.DataFrame(idp_schedule)
        return df_idp

# --- EXECUTION TEST ---
if __name__ == "__main__":
    gap_engine = SkillGapEngine("employees_baseline.csv", "role_benchmarks.json")
    emp_id = "EMP_001"
    name, role, gap_df = gap_engine.calculate_gap_for_employee(emp_id)

    recommender = IDPRecommender("learning_catalog.csv")
    rec_plan = recommender.generate_recommendations(gap_df)

    builder = IDPGenerator()
    final_idp = builder.build_timeline_plan(rec_plan)

    print(f"==========================================================================")
    print(f"   INDIVIDUAL DEVELOPMENT PLAN (IDP): {name}")
    print(f"   Target Designation: {role}")
    print(f"==========================================================================")
    print(final_idp.to_string(index=False))