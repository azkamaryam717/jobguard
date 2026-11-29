import streamlit as st
import pandas as pd
import joblib

st.set_page_config(page_title="JobGuard", page_icon="🛡️")

@st.cache_resource
def load_model():
    return joblib.load("job_fraud_model.joblib")

model = load_model()

st.title("JobGuard: Fake Job Posting Detector")
st.write("Paste a job posting to see whether it looks fraudulent. "
         "This is an educational tool, not a guarantee.")

title = st.text_input("Job title")
company_profile = st.text_area("Company profile (leave empty if none)", height=100)
description = st.text_area("Job description", height=200)
requirements = st.text_area("Requirements (leave empty if none)", height=100)
benefits = st.text_area("Benefits (leave empty if none)", height=80)
salary = st.text_input("Salary range (leave empty if none)")

c1, c2, c3 = st.columns(3)
telecommuting = c1.checkbox("Remote job")
has_logo = c2.checkbox("Has company logo")
has_questions = c3.checkbox("Has screening questions")

if st.button("Check posting"):
    if not description.strip():
        st.warning("Please enter a job description.")
    else:
        text = " ".join([title, company_profile, description, requirements, benefits])
        row = pd.DataFrame([{
            "text": text,
            "no_company_profile": int(company_profile.strip() == ""),
            "no_salary": int(salary.strip() == ""),
            "no_requirements": int(requirements.strip() == ""),
            "desc_length": len(description),
            "telecommuting": int(telecommuting),
            "has_company_logo": int(has_logo),
            "has_questions": int(has_questions),
        }])

        score = model.decision_function(row)[0]

        if score > 0:
            st.error("Likely FAKE. This posting shows patterns common in fraudulent listings.")
        else:
            st.success("Likely REAL. No strong fraud patterns detected.")

        st.caption(f"Risk score: {score:.2f} (above 0 means flagged as fake; "
                   "higher means stronger fraud signals)")