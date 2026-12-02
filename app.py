import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Employee IDP Recommendation System", layout="wide")

st.title("🚀 Intelligent Individual Development Plan (IDP) Generator")
st.markdown("Automate skill gap analysis and generate personalized quarterly learning paths.")

# FastAPI backend base URL
API_URL = "http://127.0.0.1:8000"

# Fetch available roles and benchmarks from backend API
@st.cache_data
def get_roles_and_benchmarks():
    try:
        res = requests.get(f"{API_URL}/api/roles")
        if res.status_code == 200:
            data = res.json()
            return data.get("roles", []), data.get("benchmarks", {})
    except Exception:
        pass
    return [], {}

roles, role_benchmarks = get_roles_and_benchmarks()

if not roles:
    st.error("⚠️ Could not connect to FastAPI backend or load roles. Make sure your server is running (`python -m uvicorn main:app --reload`).")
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

        # Dynamic interactive skill sliders based on the selected role's benchmark requirements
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
        payload = {
            "name": employee_name,
            "target_role": target_role,
            "current_skills": current_skills
        }

        with st.spinner("Analyzing skill gaps and sequencing quarterly roadmap..."):
            try:
                response = requests.post(f"{API_URL}/api/generate-idp", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    st.success("IDP Generated Successfully!")

                    # Display results in tabs
                    tab1, tab2, tab3 = st.tabs(["📊 Skill Gaps", "⭐ Recommendations", "📅 Quarterly Roadmap (Q1-Q4)"])

                    with tab1:
                        st.subheader("Detected Skill Deficiencies")
                        gaps_df = pd.DataFrame(data.get("skill_gaps", []))
                        if not gaps_df.empty:
                            st.dataframe(gaps_df, use_container_width=True)
                        else:
                            st.info("No skill gaps detected! You meet or exceed all benchmarks.")

                    with tab2:
                        st.subheader("Ranked Training Catalog Matches")
                        recs_df = pd.DataFrame(data.get("recommendations", []))
                        if not recs_df.empty:
                            st.dataframe(recs_df, use_container_width=True)
                        else:
                            st.info("No recommendations required.")

                    with tab3:
                        st.subheader("Chronological Execution Schedule")
                        schedule = data.get("quarterly_schedule", {})
                        for quarter, items in schedule.items():
                            with st.expander(f"📌 {quarter} Roadmap Items ({len(items)} assigned)"):
                                if items:
                                    for item in items:
                                        action_title = item.get('Action_Item', item.get('title', item.get('Resource_Name', '')))
                                        skill_name = item.get('Skill_To_Develop', item.get('Skill', ''))
                                        st.markdown(f"- **{skill_name}**: {action_title} *(Type: {item.get('Type')}, Priority: {item.get('Priority')})*")
                                else:
                                    st.write("No modules scheduled for this quarter.")
                else:
                    st.error(f"API Error: {response.json().get('detail', 'Unknown error')}")
            except Exception as e:
                    st.error(f"Failed to connect to backend API: {e}")