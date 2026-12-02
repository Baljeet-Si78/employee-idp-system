import pandas as pd
import json

class SkillGapEngine:
    def __init__(self, employees_path, benchmarks_path):
        # Load datasets created in Step 1
        self.df_employees = pd.read_csv(employees_path)
        with open(benchmarks_path, 'r') as f:
            self.role_benchmarks = json.load(f)

    def calculate_gap_for_employee(self, employee_id):
        # 1. Fetch employee baseline
        emp_data = self.df_employees[self.df_employees['employee_id'] == employee_id]
        if emp_data.empty:
            return f"Employee ID {employee_id} not found."
            
        emp = emp_data.iloc[0]
        emp_name = emp['name']
        target_role = emp['target_role']
        current_skills = json.loads(emp['current_skills_json'])
        
        # 2. Fetch target role requirements
        target_skills = self.role_benchmarks.get(target_role, {})
        
        # 3. Compute Delta (Skill Gap = Target - Current)
        gap_report = []
        for skill, req_level in target_skills.items():
            curr_level = current_skills.get(skill, 0)
            gap_score = max(0, req_level - curr_level) # Ensures no negative gaps
            
            # Prioritize gaps for IDP recommendation engine
            priority = "Critical" if gap_score >= 3 else ("Moderate" if gap_score > 0 else "Proficient")
            
            gap_report.append({
                "Skill": skill,
                "Current_Proficiency": curr_level,
                "Target_Proficiency": req_level,
                "Skill_Gap_Score": gap_score,
                "Priority": priority
            })
            
        df_gap = pd.DataFrame(gap_report)
        return emp_name, target_role, df_gap.sort_values(by="Skill_Gap_Score", ascending=False)

# --- RUN ENGINE TEST ---
if __name__ == "__main__":
    engine = SkillGapEngine("employees_baseline.csv", "role_benchmarks.json")
    
    # Analyze Employee EMP_001
    emp_id = "EMP_001"
    name, role, gap_df = engine.calculate_gap_for_employee(emp_id)
    
    print(f"==================================================")
    print(f"   SKILL GAP ANALYSIS: {name}")
    print(f"   Target Career Goal: {role}")
    print(f"==================================================")
    print(gap_df.to_string(index=False))