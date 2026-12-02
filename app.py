import streamlit as st
import pandas as pd
import json

# Import backend engines directly
from skill_gap_engine import SkillGapEngine
from recommendation_engine import IDPRecommender
from idp_generator import IDPGenerator

st.set_page_config(page_title="Employee IDP Recommendation System", layout="wide")

st.title("🚀 Intelligent Individual Development Plan (IDP) Generator")
st.markdown("Automate skill gap analysis and generate personalized quarterly learning paths.")

# Load role benchmarks directly from local file
@st.cache_data
def load_benchmarks():
    try:
        with open("role_benchmarks.json", "r") as f:
            benchmarks = json.load(f)
        return list(benchmarks.keys()), benchmarks
    except Exception:
        return [], {}

roles, role_benchmarks = load_benchmarks()

if not roles:
    st.error("⚠️ Could not load `role_benchmarks.json`. Make sure the file is in your repository.")
else:
    with st.form("idp_form"):
        st.subheader("Employee Profile Input")
        col1, col2 = st.columns(2)
        
        with col1:
            employee_name = st.text_input("Employee Name", "Alex Smith")
        with col2:
            target_role = st.selectbox("Target Role Benchmark", roles)

        st.markdown("---")
        st.subheader(f"Current Skill Proficiencies for: {target_role} (Scale 1-5)")
        st.markdown("Rate your current proficiency across core competencies for this role:")

        current_skills = {}
        if target_role in role_benchmarks:
            required_skills = role_benchmarks[target_role]
            for skill, req_level in required_skills.items():
                current_skills[skill] = st.slider(
                    label=f"{skill} (Target Level: {req_level})",
                    min_value=1,
                    max_value=5,
                    value=1,
                    step=1
                )

        submitted = st.form_submit_button("Generate IDP Roadmap")

    if submitted:
        with st.spinner("Analyzing skill gaps and sequencing quarterly roadmap..."):
            try:
                # Initialize engines locally
                gap_engine = SkillGapEngine(benchmarks_path="role_benchmarks.json", employees_path="employees_baseline.csv")
                rec_engine = IDPRecommender(catalog_path="learning_catalog.csv")
                idp_engine = IDPGenerator()

                # Compute Gaps
                target_skills = gap_engine.role_benchmarks.get(target_role, {})
                gaps = []
                for skill, req_level in target_skills.items():
                    curr_level = current_skills.get(skill, 1)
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

                # Generate Recommendations
                recs = rec_engine.generate_recommendations(gaps_df)
                recs_df = pd.DataFrame(recs) if isinstance(recs, list) else recs

                # Build Quarterly Schedule
                idp_result = idp_engine.build_timeline_plan(recs_df)
                
                schedule = {}
                if isinstance(idp_result, pd.DataFrame) and not idp_result.empty:
                    for quarter, group in idp_result.groupby("Target_Quarter"):
                        schedule[quarter] = group.to_dict(orient="records")
                else:
                    schedule = {"Q1 (Immediate)": []}

                recs_output = recs_df.to_dict(orient="records") if isinstance(recs_df, pd.DataFrame) and not recs_df.empty else []

                st.success("IDP Generated Successfully!")

                # Display Results in Tabs
                tab1, tab2, tab3 = st.tabs(["📊 Skill Gaps", "⭐ Recommendations", "📅 Quarterly Roadmap (Q1-Q4)"])

                with tab1:
                    st.subheader("Detected Skill Deficiencies")
                    st.dataframe(gaps_df, use_container_width=True)

                with tab2:
                    st.subheader("Ranked Training Catalog Matches")
                    st.dataframe(pd.DataFrame(recs_output), use_container_width=True)

                with tab3:
                    st.subheader("Chronological Execution Schedule")
                    for quarter, items in schedule.items():
                        with st.expander(f"📌 {quarter} Roadmap Items ({len(items)} assigned)"):
                            if items:
                                for item in items:
                                    action_title = item.get('Action_Item', item.get('title', item.get('Resource_Name', '')))
                                    skill_name = item.get('Skill_To_Develop', item.get('Skill', ''))
                                    st.markdown(f"- **{skill_name}**: {action_title} *(Type: {item.get('Type')}, Priority: {item.get('Priority')})*")
                            else:
                                st.write("No modules scheduled for this quarter.")

            except Exception as e:
                st.error(f"Error generating IDP: {e}")