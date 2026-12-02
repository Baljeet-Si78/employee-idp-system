import pandas as pd
import random
import json

random.seed(42)

# 1. ROLE BENCHMARKS
role_benchmarks = {
    "Senior Data Scientist": {
        "Python": 5, "SQL": 4, "Machine Learning": 5, 
        "Data Visualization": 4, "Cloud Computing": 3
    },
    "Lead Backend Engineer": {
        "Python": 4, "System Design": 5, "Docker & Kubernetes": 4, 
        "Database Optimization": 5, "Leadership": 3
    },
    "Product Manager": {
        "Product Strategy": 5, "Data Analysis": 4, "User Research": 4, 
        "Agile Frameworks": 4, "Leadership": 4
    }
}

# 2. GENERATE EMPLOYEES
employees = []
roles = list(role_benchmarks.keys())

for i in range(1, 51):
    target_role = random.choice(roles)
    current_skills = {
        skill: max(1, req_level - random.randint(1, 3))
        for skill, req_level in role_benchmarks[target_role].items()
    }
    
    employees.append({
        "employee_id": f"EMP_{i:03d}",
        "name": f"Employee_{i}",
        "current_role": "Junior Specialist",
        "target_role": target_role,
        "current_skills_json": json.dumps(current_skills)
    })

df_employees = pd.DataFrame(employees)

# 3. EXPANDED LEARNING CATALOG (Covers all baseline skills)
catalog_items = [
    # Product Manager Skills
    {"resource_id": "RES_01", "title": "User Research & UX Methodologies", "skill": "User Research", "type": "Online Course", "level_boost": 3},
    {"resource_id": "RES_02", "title": "Agile & Scrum Master Certification", "skill": "Agile Frameworks", "type": "Certification", "level_boost": 2},
    {"resource_id": "RES_03", "title": "Product Strategy & Market Positioning", "skill": "Product Strategy", "type": "Internal Workshop", "level_boost": 2},
    {"resource_id": "RES_04", "title": "Advanced Data Analytics for Managers", "skill": "Data Analysis", "type": "Online Course", "level_boost": 2},
    {"resource_id": "RES_05", "title": "Engineering Leadership & Mentorship Program", "skill": "Leadership", "type": "Mentorship", "level_boost": 2},
    
    # Tech / Engineering Skills
    {"resource_id": "RES_06", "title": "Applied Machine Learning Specialization", "skill": "Machine Learning", "type": "Online Course", "level_boost": 3},
    {"resource_id": "RES_07", "title": "System Design & Distributed Systems", "skill": "System Design", "type": "Internal Workshop", "level_boost": 3},
    {"resource_id": "RES_08", "title": "AWS & Cloud Architecture Fundamentals", "skill": "Cloud Computing", "type": "Certification", "level_boost": 2},
    {"resource_id": "RES_09", "title": "Advanced Python & Software Architecture", "skill": "Python", "type": "Online Course", "level_boost": 2},
    {"resource_id": "RES_10", "title": "Docker & Kubernetes Operations", "skill": "Docker & Kubernetes", "type": "Internal Project", "level_boost": 2}
]

df_catalog = pd.DataFrame(catalog_items)

# Save datasets
df_employees.to_csv("employees_baseline.csv", index=False)
df_catalog.to_csv("learning_catalog.csv", index=False)
with open("role_benchmarks.json", "w") as f:
    json.dump(role_benchmarks, f, indent=4)

print("✅ Expanded Data Architecture Created Successfully!")