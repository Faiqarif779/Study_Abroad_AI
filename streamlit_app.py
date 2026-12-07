
import sys
import json
import sqlite3
from pathlib import Path

import streamlit as st
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.database import (
    initialize_database,
    save_profile,
    load_profile,
    save_roadmap,
    load_roadmap,
    add_application,
    get_applications,
    update_application,
    delete_application
)

from src.ai_services import (
    analyze_student,
    generate_roadmap,
    chat_with_advisor
)

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Study Abroad AI",
    page_icon="🌍",
    layout="wide"
)

initialize_database()

with open(ROOT / "data" / "scholarships.json",
          encoding="utf-8") as f:
    SCHOLARSHIPS = json.load(f)

with open(ROOT / "data" / "countries.json",
          encoding="utf-8") as f:
    COUNTRIES = json.load(f)

STATUSES = [
    "Researching",
    "Preparing Documents",
    "Ready to Apply",
    "Applied",
    "Under Review",
    "Interview",
    "Accepted",
    "Rejected"
]

# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "analysis" not in st.session_state:
    st.session_state.analysis = None

profile = load_profile()
roadmap = load_roadmap()

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def completion_score(data):
    required = [
        "nationality",
        "residence_country",
        "education_level",
        "degree",
        "university",
        "cgpa",
        "completed_semesters",
        "expected_graduation_year",
        "monthly_budget_pkr",
        "target_degree",
        "career_goals"
    ]

    completed = sum(
        1 for key in required
        if data.get(key) is not None
        and data.get(key) != ""
    )

    return int(completed / len(required) * 100)


def match_scholarships(student):
    degree = student.get("target_degree", "")
    countries = student.get("preferred_countries", [])

    results = []

    for scholarship in SCHOLARSHIPS:
        degree_match = (
            degree in scholarship["degrees"]
        )

        country_match = (
            not countries
            or "Any" in countries
            or scholarship["country"] in countries
            or scholarship["country"] == "Europe"
        )

        nationality_match = (
            "Pakistani" in scholarship.get("nationalities", [])
        )

        if degree_match and country_match and nationality_match:
            results.append(scholarship)

    return results


def show_scholarship(item):
    with st.expander(
        f"{item['name']} — {item['country']}"
    ):
        st.write("**Funding:**", item["funding_type"])
        st.write("**Degree levels:**", ", ".join(item["degrees"]))
        st.write("**CGPA:**", item["cgpa_requirement"])
        st.write("**Language:**", item["language"])
        st.write("**Deadline:**",
                 item["deadline"] or "Not verified")
        st.write("**Benefits:**", item["benefits"])
        st.write("**Verification:**", item["verification"])
        st.markdown(
            f"[Official scholarship website]({item['official_url']})"
        )


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🌍 Study Abroad AI")
st.sidebar.caption("Your international scholarship assistant")


pages = [
    "Dashboard",
    "My Profile",
    "AI Scholarship Analyzer",
    "Find Scholarships",
    "My Roadmap",
    "Country Comparison",
    "AI Advisor",
    "Application Tracker",
    "Settings"
]

if "selected_page" not in st.session_state:
    st.session_state.selected_page = "Dashboard"

if st.session_state.pop("go_profile", False):
    st.session_state.selected_page = "My Profile"

page = st.sidebar.radio(
    "Navigation",
    pages,
    key="selected_page"
)


st.sidebar.divider()
st.sidebar.caption("Powered by Groq AI")

# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("🌍 Student Dashboard")
    st.write("Your personalized study-abroad control center.")

    if not profile:
        st.info("Start by completing your student profile.")
        if st.button("Create My Profile"):
            st.session_state["go_profile"] = True
            st.rerun()
    else:
        applications = get_applications()
        completion = completion_score(profile)

        c1, c2, c3 = st.columns(3)

        c1.metric("Profile Completion", f"{completion}%")
        c2.metric("Applications", len(applications))

        c3.metric(
            "Roadmap",
            "Created" if roadmap else "Not created"
        )

        st.subheader("Profile Overview")

        st.write(
            f"**Student:** {profile.get('full_name') or 'Student'}"
        )
        st.write(
            f"**Degree:** {profile.get('degree', 'Not provided')}"
        )
        st.write(
            f"**CGPA:** {profile.get('cgpa', 'Not provided')}"
        )
        st.write(
            f"**Target:** {profile.get('target_degree', 'Not provided')}"
        )

        st.progress(completion / 100)

        st.subheader("Recommended Scholarships")

        recommendations = match_scholarships(profile)

        if recommendations:
            for item in recommendations[:4]:
                show_scholarship(item)
        else:
            st.info("Complete your profile and select your target degree.")

        st.subheader("Application Overview")

        if applications:
            for app in applications[:5]:
                st.write(
                    f"**{app[1]}** — {app[4]}"
                )
        else:
            st.write("No applications tracked yet.")

# ==========================================
# STUDENT PROFILE
# ==========================================

elif page == "My Profile":

    st.title("👤 My Student Profile")
    st.write("Enter your academic, financial and career information.")

    with st.form("profile_form"):

        st.subheader("Personal Information")

        name = st.text_input(
            "Full Name (optional)",
            profile.get("full_name", "")
        )

        nationality = st.text_input(
            "Nationality",
            profile.get("nationality", "Pakistani")
        )

        residence = st.text_input(
            "Current Country",
            profile.get("residence_country", "Pakistan")
        )

        st.subheader("Academic Background")

        education = st.selectbox(
            "Current Education Level",
            ["Undergraduate", "Graduate", "Completed Bachelor's",
             "Completed Master's", "Other"],
            index=0
        )

        degree = st.text_input(
            "Degree / Major",
            profile.get("degree", "BS Computer Science")
        )

        university = st.text_input(
            "University",
            profile.get("university", "")
        )

        cgpa = st.number_input(
            "Current CGPA",
            min_value=0.0,
            max_value=10.0,
            value=float(profile.get("cgpa") or 0.0),
            step=0.01
        )

        cgpa_scale = st.number_input(
            "CGPA Scale",
            min_value=1.0,
            max_value=10.0,
            value=float(profile.get("cgpa_scale") or 4.0),
            step=0.5
        )

        semesters = st.number_input(
            "Completed Semesters",
            min_value=0,
            max_value=20,
            value=int(profile.get("completed_semesters") or 0)
        )

        graduation = st.number_input(
            "Expected Graduation Year",
            min_value=2026,
            max_value=2040,
            value=int(profile.get("expected_graduation_year") or 2028)
        )

        achievements = st.text_area(
            "Academic Achievements",
            profile.get("academic_achievements_text", "")
        )

        research = st.text_area(
            "Research Experience",
            profile.get("research_experience", "")
        )

        publications = st.text_area(
            "Publications (if any)",
            profile.get("publications_text", "")
        )

        skills = st.text_area(
            "Technical and Professional Skills",
            profile.get("skills_text", "")
        )

        st.subheader("Language and Documents")

        english = st.selectbox(
            "English Proficiency",
            ["Beginner", "Intermediate", "Upper Intermediate",
             "Advanced", "Not Assessed"],
            index=1
        )

        ielts = st.selectbox(
            "IELTS / TOEFL Status",
            ["Not Taken", "Preparing", "IELTS Available",
             "TOEFL Available", "University Waiver"],
        )

        passport = st.selectbox(
            "Do you have a passport?",
            ["No", "Yes", "Applied"]
        )

        st.subheader("Financial Background")

        budget = st.number_input(
            "Available Monthly Budget (PKR)",
            min_value=0,
            value=int(profile.get("monthly_budget_pkr") or 0),
            step=1000
        )

        funding = st.selectbox(
            "Funding Preference",
            ["Fully Funded Only", "Fully or Partially Funded",
             "Any Scholarship"]
        )

        st.subheader("Study Preferences")

        target_degree = st.selectbox(
            "Target Degree",
            ["Masters", "PhD", "Undergraduate", "Semester Exchange"]
        )

        countries = st.multiselect(
            "Preferred Countries",
            [
                "Germany", "China", "Japan", "South Korea",
                "Italy", "Hungary", "Türkiye", "Kazakhstan",
                "Uzbekistan", "Russia", "France", "Europe", "Any"
            ],
            default=profile.get("preferred_countries", [])
        )

        fields = st.text_input(
            "Preferred Fields",
            profile.get("fields_text", "Computer Science, AI, Machine Learning")
        )

        goals = st.text_area(
            "Career Goals",
            profile.get("career_goals", "")
        )

        submitted = st.form_submit_button(
            "Save Student Profile",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if cgpa > cgpa_scale:
                st.error("CGPA cannot exceed its scale.")
            elif not nationality.strip() or not degree.strip():
                st.error("Nationality and degree are required.")
            else:
                new_profile = {
                    "full_name": name.strip() or None,
                    "nationality": nationality,
                    "residence_country": residence,
                    "education_level": education,
                    "degree": degree,
                    "university": university,
                    "cgpa": cgpa,
                    "cgpa_scale": cgpa_scale,
                    "completed_semesters": int(semesters),
                    "expected_graduation_year": int(graduation),
                    "academic_achievements_text": achievements,
                    "research_experience": research,
                    "publications_text": publications,
                    "skills_text": skills,
                    "english_proficiency": english,
                    "ielts_status": ielts,
                    "passport_available": passport,
                    "monthly_budget_pkr": budget,
                    "funding_preference": funding,
                    "target_degree": target_degree,
                    "preferred_countries": countries,
                    "fields_text": fields,
                    "career_goals": goals
                }

                save_profile(new_profile)
                st.success("Student profile saved successfully!")
                st.rerun()

# ==========================================
# AI SCHOLARSHIP ANALYZER
# ==========================================

elif page == "AI Scholarship Analyzer":

    st.title("🧠 AI Scholarship Analyzer")

    if not profile:
        st.warning("Complete your student profile first.")
    else:
        st.write("Analyze your academic and financial readiness.")

        if st.button("Analyze My Profile", type="primary"):

            with st.spinner("AI is analyzing your profile..."):
                try:
                    result = analyze_student(
                        profile,
                        SCHOLARSHIPS
                    )

                    st.session_state.analysis = result

                except Exception as e:
                    st.error(f"Analysis failed: {e}")

        result = st.session_state.analysis

        if result:
            st.subheader("Readiness Assessment")

            a, b = st.columns(2)

            a.metric(
                "Readiness Score",
                f"{result.get('readiness_score', 'N/A')}/100"
            )

            b.metric(
                "Readiness Level",
                result.get("readiness_level", "Not assessed")
            )

            st.info(
                "This is an AI-generated preparation assessment, "
                "not a probability of receiving a scholarship."
            )

            st.subheader("Academic Assessment")
            st.write(result.get("academic_assessment", ""))

            st.subheader("Financial Assessment")
            st.write(result.get("financial_assessment", ""))

            for title, key in [
                ("Strengths", "strengths"),
                ("Weaknesses", "weaknesses"),
                ("Suitable Countries", "suitable_countries"),
                ("Recommended Actions", "recommended_actions"),
                ("Important Warnings", "important_warnings")
            ]:
                st.subheader(title)

                for item in result.get(key, []):
                    st.write("•", item)

# ==========================================
# SCHOLARSHIP DISCOVERY
# ==========================================

elif page == "Find Scholarships":

    st.title("🎓 Find Scholarships")

    degree_filter = st.selectbox(
        "Filter by Degree",
        ["All", "Undergraduate", "Masters", "PhD"]
    )

    country_filter = st.selectbox(
        "Filter by Country",
        ["All"] + sorted(set(
            s["country"] for s in SCHOLARSHIPS
        ))
    )

    funding_filter = st.selectbox(
        "Funding Type",
        ["All", "Fully funded", "Partially funded",
         "Tuition only", "Funded; coverage varies",
         "Program dependent", "Fully funded or program-specific"]
    )

    results = []

    for scholarship in SCHOLARSHIPS:

        if degree_filter != "All":
            if degree_filter not in scholarship["degrees"]:
                continue

        if country_filter != "All":
            if scholarship["country"] != country_filter:
                continue

        if funding_filter != "All":
            if scholarship["funding_type"] != funding_filter:
                continue

        results.append(scholarship)

    st.write(f"Found {len(results)} catalog records.")

    for item in results:
        show_scholarship(item)

    st.caption(
        "Catalog records are not necessarily open for applications. "
        "Verify current requirements and dates through official sources."
    )

# ==========================================
# PERSONALIZED ROADMAP
# ==========================================

elif page == "My Roadmap":

    st.title("🗺️ My Study Abroad Roadmap")

    if not profile:
        st.warning("Complete your profile first.")
    else:

        if st.button("Generate My Roadmap", type="primary"):

            with st.spinner("Generating personalized roadmap..."):
                try:
                    result = generate_roadmap(
                        profile,
                        match_scholarships(profile)
                    )

                    save_roadmap(result)
                    st.success("Roadmap generated and saved!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Roadmap generation failed: {e}")

        roadmap = load_roadmap()

        if roadmap:
            st.write(roadmap.get("summary", ""))

            phases = roadmap.get("phases", [])

            for i, phase in enumerate(phases):

                with st.expander(
                    f"Phase {i+1}: {phase['name']}",
                    expanded=(i == 0)
                ):
                    for j, task in enumerate(phase.get("tasks", [])):

                        st.markdown(f"**{task['task']}**")
                        st.write(task.get("description", ""))
                        st.write(
                            "Priority:",
                            task.get("priority", "Not specified")
                        )
                        st.write(
                            "Target date:",
                            task.get("target_date") or "Not specified"
                        )

                        st.divider()
        else:
            st.info("Generate your first personalized roadmap.")

# ==========================================
# COUNTRY COMPARISON
# ==========================================

elif page == "Country Comparison":

    st.title("🌏 Country Comparison")

    df = pd.DataFrame(COUNTRIES)

    selected = st.multiselect(
        "Select Countries",
        df["country"].tolist(),
        default=["Germany", "China", "Japan"]
    )

    comparison = df[df["country"].isin(selected)]

    if not comparison.empty:
        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Official Information")

        for _, country in comparison.iterrows():
            st.markdown(
                f"- **{country['country']}:** "
                f"[Official website]({country['official_url']})"
            )

    st.caption(
        "Visa, work, financial proof and living-cost information "
        "must be checked against current official rules."
    )

# ==========================================
# AI SCHOLARSHIP ADVISOR
# ==========================================

elif page == "AI Advisor":

    st.title("💬 AI Scholarship Advisor")

    if not profile:
        st.warning("Save your student profile before chatting.")
    else:

        st.write(
            "Ask questions about scholarships, countries, "
            "IELTS, research, documentation and applications."
        )

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask your scholarship advisor..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        answer = chat_with_advisor(
                            profile,
                            match_scholarships(profile),
                            st.session_state.chat_history[:-1],
                            question
                        )

                        st.markdown(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:
                        st.error(f"Chat failed: {e}")
                        st.session_state.chat_history.pop()

        if st.button("Clear Conversation"):
            st.session_state.chat_history = []
            st.rerun()

# ==========================================
# APPLICATION TRACKER
# ==========================================

elif page == "Application Tracker":

    st.title("📋 Scholarship Application Tracker")

    with st.form("application_form"):

        scholarship = st.text_input("Scholarship Name")
        university = st.text_input("University")

        deadline = st.text_input(
            "Deadline (YYYY-MM-DD or leave blank)"
        )

        status = st.selectbox("Application Status", STATUSES)
        notes = st.text_area("Notes")

        add = st.form_submit_button("Add Application")

        if add:
            if scholarship.strip():
                add_application(
                    scholarship.strip(),
                    university,
                    deadline or None,
                    status,
                    notes
                )
                st.success("Application added!")
                st.rerun()
            else:
                st.error("Enter a scholarship name.")

    st.divider()
    st.subheader("My Applications")

    applications = get_applications()

    if applications:

        for app in applications:

            with st.expander(
                f"{app[1]} — {app[4]}"
            ):
                st.write("University:", app[2] or "Not specified")
                st.write("Deadline:", app[3] or "Not specified")
                st.write("Notes:", app[5] or "None")

                new_status = st.selectbox(
                    "Update status",
                    STATUSES,
                    index=STATUSES.index(app[4]),
                    key=f"status_{app[0]}"
                )

                c1, c2 = st.columns(2)

                if c1.button(
                    "Save Status",
                    key=f"save_{app[0]}"
                ):
                    update_application(app[0], new_status)
                    st.success("Status updated!")
                    st.rerun()

                if c2.button(
                    "Delete",
                    key=f"delete_{app[0]}"
                ):
                    delete_application(app[0])
                    st.rerun()

    else:
        st.info("You have not added any applications.")

# ==========================================
# SETTINGS
# ==========================================

elif page == "Settings":

    st.title("⚙️ Settings")

    st.subheader("Application Information")

    st.write("Application: Study Abroad AI")
    st.write("AI Provider: Groq")
    st.write("Configured model: openai/gpt-oss-120b")
    st.write("Database: SQLite")
    st.write("Scholarship catalog: JSON")

    st.subheader("Data Management")

    st.write(
        "Your profile and applications are stored in "
        "the local SQLite database."
    )

    if st.button("Clear Chat History"):
        st.session_state.chat_history = []
        st.success("Conversation cleared.")

    st.caption(
        "Back up your SQLite database before resetting "
        "your Colab runtime."
    )

# ==========================================
# FOOTER
# ==========================================

st.sidebar.divider()
st.sidebar.caption("Study Abroad AI · MVP")
st.sidebar.caption("Scholarship facts require official verification.")
