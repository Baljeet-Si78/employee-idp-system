import pandas as pd
from skill_gap_engine import SkillGapEngine
from recommendation_engine import IDPRecommender
from idp_generator import IDPGenerator

def run_project_demo(employee_id):
    print("\n" + "="*70)
    print(f" INTELLIGENT IDP RECOMMENDATION SYSTEM — DEMO FOR {employee_id.upper()}")
    print("="*70)

    # Phase 1: Skill Gap Engine
    gap_engine = SkillGapEngine("employees_baseline.csv", "role_benchmarks.json")
    name, role, gap_df = gap_engine.calculate_gap_for_employee(employee_id.upper())

    if name is None:
        print(f"❌ Error: {gap_df}")
        return

    print(f"\n[PHASE 1] Employee Profile Loaded: {name}")
    print(f"Target Career Goal: {role}")
    print("\nCalculated Skill Gaps (Deltas):")
    print("-" * 60)
    print(gap_df.to_string(index=False))

    # Phase 2: Recommendation Engine
    recommender = IDPRecommender("learning_catalog.csv")
    rec_plan = recommender.generate_recommendations(gap_df)

    print(f"\n[PHASE 2] Recommendation Pipeline Output (Scored & Ranked):")
    print("-" * 60)
    if not rec_plan.empty:
        print(rec_plan[["resource_id", "title", "skill", "Priority", "Match_Score"]].to_string(index=False))
    else:
        print("No recommendations required.")

    # Phase 3: IDP Generator
    builder = IDPGenerator()
    final_idp = builder.build_timeline_plan(rec_plan)

    print(f"\n[PHASE 3] Final Generated Individual Development Plan (IDP):")
    print("-" * 60)
    if isinstance(final_idp, pd.DataFrame):
        print(final_idp.to_string(index=False))
    else:
        print(final_idp)
    print("="*70 + "\n")

if __name__ == "__main__":
    print("\n🚀 WELCOME TO THE IDP SYSTEM INTERACTIVE DEMO")
    print("Available Employee IDs: EMP_001 to EMP_050")
    
    while True:
        user_input = input("\nEnter Employee ID to evaluate (or type 'exit' to quit): ").strip()
        
        if user_input.lower() == 'exit':
            print("Exiting demo. Good luck with your evaluation!")
            break
        elif not user_input:
            continue
        else:
            run_project_demo(user_input)