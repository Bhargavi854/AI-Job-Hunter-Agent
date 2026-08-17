import sqlite3
import pandas as pd
import streamlit as st
from job_analyzer import analyze_job, save_analyzed_job
from application_assistant import generate_application_package
from run_agent import run_agent
# ---------------------------------------
# Page configuration
# ---------------------------------------

st.set_page_config(
    page_title="AI Job Hunter",
    
    page_icon="🤖",
    layout="wide"
)


# ---------------------------------------
# Database connection
# ---------------------------------------

DATABASE_NAME = "jobs.db"

# ---------------------------------------
# Delete job
# ---------------------------------------

def delete_job(job_id):

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM jobs
        WHERE id = ?
        """,
        (int(job_id),)
    )

    connection.commit()
    connection.close()


# ---------------------------------------
# Update application status
# ---------------------------------------

def update_job_status(job_id, new_status):

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE jobs
        SET status = ?
        WHERE id = ?
        """,
        (
            new_status,
            int(job_id)
        )
    )

    connection.commit()
    connection.close()


def load_jobs():

    connection = sqlite3.connect(DATABASE_NAME)

    query = """
        SELECT
            id,
            title,
            company,
            location,
            experience,
            match_score,
            decision,
            status,
            url
        FROM jobs
        ORDER BY match_score DESC
    """

    dataframe = pd.read_sql_query(
        query,
        connection
    )

    connection.close()

    return dataframe


# ---------------------------------------
# Load data
# ---------------------------------------

jobs = load_jobs()


# ---------------------------------------
# Title
# ---------------------------------------

st.title("🤖 AI Job Hunter")

# ---------------------------------------
# Run AI Job Hunter
# ---------------------------------------

st.divider()

st.subheader("🚀 Run Job Hunter")

st.write(
    "Automatically find new jobs and analyze them "
    "against your candidate profile."
)

if st.button(
    "🔎 Find & Analyze New Jobs",
    type="primary"
):

    with st.spinner(
        "🤖 AI Job Hunter is working..."
    ):

        try:

            run_agent()

            st.success(
                "✅ Job hunting completed! "
                "New jobs have been collected and analyzed."
            )

            st.rerun()

        except Exception as error:

            st.error(
                f"❌ Job Hunter failed: {error}"
            )

st.write(
    "Your personal AI-powered job search and matching assistant."
)


# ---------------------------------------
# Metrics
# ---------------------------------------

total_jobs = len(jobs)

strong_matches = len(
    jobs[jobs["match_score"] >= 80]
)

apply_jobs = len(
    jobs[jobs["decision"] == "APPLY"]
)

review_jobs = len(
    jobs[jobs["decision"] == "REVIEW"]
)


# ---------------------------------------
# Application statistics
# ---------------------------------------

shortlisted_jobs = len(
    jobs[jobs["status"] == "SHORTLISTED"]
)

applied_jobs = len(
    jobs[jobs["status"] == "APPLIED"]
)

interview_jobs = len(
    jobs[jobs["status"] == "INTERVIEW"]
)

offer_jobs = len(
    jobs[jobs["status"] == "OFFER"]
)

rejected_jobs = len(
    jobs[jobs["status"] == "REJECTED"]
)


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💼 Total Jobs",
    total_jobs
)

col2.metric(
    "🔥 Strong Matches",
    strong_matches
)

col3.metric(
    "🟢 Apply",
    apply_jobs
)

col4.metric(
    "🟡 Review",
    review_jobs
)


col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "⭐ Shortlisted",
    shortlisted_jobs
)

col6.metric(
    "📨 Applied",
    applied_jobs
)

col7.metric(
    "🎤 Interviews",
    interview_jobs
)

col8.metric(
    "🏆 Offers",
    offer_jobs
)

st.divider()

# ---------------------------------------
# LinkedIn Job Analyzer
# ---------------------------------------

st.subheader("🔗 Analyze a LinkedIn Job")

st.write(
    "Paste a LinkedIn job description and let the AI evaluate it against your profile."
)

linkedin_description = st.text_area(
    "Job Description",
    height=250,
    placeholder="Paste the complete LinkedIn job description here..."
)


if st.button("🤖 Analyze Job", type="primary"):

    if not linkedin_description.strip():

        st.warning(
            "Please paste a job description first."
        )

    else:

        with st.spinner(
            "🤖 Gemini is analyzing the job..."
        ):

            try:

                result = analyze_job(
                    linkedin_description
                )

                save_analyzed_job(
                    result,
                    linkedin_description
                )
                

                st.success(
                    "✅ Job analyzed and saved!"
                )

                # -----------------------------
                # Display result
                # -----------------------------

                st.markdown(
                    f"### {result['title']}"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Match Score",
                    f"{result['match_score']}/100"
                )

                col2.metric(
                    "Decision",
                    result["decision"]
                )

                col3.metric(
                    "Location",
                    result["location"]
                )

                st.write(
                    "**Company:**",
                    result["company"]
                )

                st.write(
                    "**Experience:**",
                    result["experience"]
                )

                st.write(
                    "### ✅ Matching Skills"
                )

                for skill in result["matching_skills"]:

                    st.write(
                        f"✓ {skill}"
                    )

                st.write(
                    "### ❌ Missing Skills"
                )

                for skill in result["missing_skills"]:

                    st.write(
                        f"• {skill}"
                    )

                st.write(
                    "### 💡 Why?"
                )

                for reason in result["reasons"]:

                    st.write(
                        f"• {reason}"
                    )

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )

# ---------------------------------------
# Filters
# ---------------------------------------

st.subheader("🔎 Filter Jobs")


col1, col2, col3 = st.columns(3)


with col1:

    decision_filter = st.selectbox(
        "Decision",
        [
            "ALL",
            "APPLY",
            "REVIEW",
            "SKIP"
        ]
    )


with col2:

    location_options = ["ALL"]

    if not jobs.empty:

        location_options += sorted(
            jobs["location"]
            .dropna()
            .unique()
            .tolist()
        )

    location_filter = st.selectbox(
        "Location",
        location_options
    )


with col3:

    minimum_score = st.slider(
        "Minimum Match Score",
        min_value=0,
        max_value=100,
        value=0
    )


# ---------------------------------------
# Apply filters
# ---------------------------------------

filtered_jobs = jobs.copy()


if decision_filter != "ALL":

    filtered_jobs = filtered_jobs[
        filtered_jobs["decision"] == decision_filter
    ]


if location_filter != "ALL":

    filtered_jobs = filtered_jobs[
        filtered_jobs["location"] == location_filter
    ]


filtered_jobs = filtered_jobs[
    filtered_jobs["match_score"] >= minimum_score
]


# ---------------------------------------
# Display jobs
# ---------------------------------------

st.subheader(
    f"💼 Jobs ({len(filtered_jobs)})"
)


if filtered_jobs.empty:

    st.info(
        "No jobs match your current filters."
    )

else:

    display_columns = [
        "title",
        "company",
        "location",
        "experience",
        "match_score",
        "decision",
        "status"
    ]

    st.dataframe(
        filtered_jobs[display_columns],
        use_container_width=True,
        hide_index=True
    )


# ---------------------------------------
# Job details
# ---------------------------------------

st.divider()

st.subheader("📄 Job Details")


if not filtered_jobs.empty:

    selected_id = st.selectbox(
        "Select a job",
        filtered_jobs["id"].tolist()
    )

    selected_job = filtered_jobs[
        filtered_jobs["id"] == selected_id
    ].iloc[0]


# ---------------------------------------
# Job Details
# ---------------------------------------

st.write(
    f"**Company:** {selected_job['company']}"
)

st.write(
    f"**Location:** {selected_job['location']}"
)

st.write(
    f"**Experience:** {selected_job['experience']}"
)

st.write(
    f"**Match Score:** {selected_job['match_score']}/100"
)

st.write(
    f"**Decision:** {selected_job['decision']}"
)

st.write(
    f"**Status:** {selected_job['status']}"
)

if selected_job["url"]:

    st.link_button(
        "🔗 Open Job",
        selected_job["url"]
    )

st.divider()

st.subheader("🗑️ Manage Job")

if st.button(
    "🗑️ Delete This Job",
    type="secondary"
):

    delete_job(
        selected_job["id"]
    )

    st.success(
        "✅ Job deleted successfully."
    )

    st.rerun()

# ---------------------------------------
# Application Status Tracker
# ---------------------------------------

st.divider()

st.subheader("📌 Application Status")

status_options = [
    "NEW",
    "SHORTLISTED",
    "APPLIED",
    "ASSESSMENT",
    "INTERVIEW",
    "OFFER",
    "REJECTED",
    "WITHDRAWN",
    "SKIPPED"
]

current_status = selected_job["status"]

if current_status not in status_options:

    current_status = "NEW"


new_status = st.selectbox(
    "Update application status",
    status_options,
    index=status_options.index(current_status),
    key="status_selector"
)


if st.button(
    "💾 Update Status",
    key="update_status"
):

    update_job_status(
        selected_job["id"],
        new_status
    )

    st.success(
        f"✅ Status updated to {new_status}"
    )

    st.rerun()

# ---------------------------------------
# AI Application Assistant
# ---------------------------------------

st.divider()

st.subheader("🤖 AI Application Assistant")

if not jobs.empty:

    st.write(
        "Select a job and generate a personalized application package."
    )

    # Create user-friendly job names
    job_options = {
        f"{row['title']} — {row['company']} — {row['match_score']:.0f}/100":
        row["id"]
        for _, row in jobs.iterrows()
    }

    selected_job_label = st.selectbox(
        "Choose a job",
        list(job_options.keys()),
        key="application_job"
    )

    application_job_id = job_options[selected_job_label]

    application_job = jobs[
        jobs["id"] == application_job_id
    ].iloc[0]

    st.write(
        f"**Selected Job:** {application_job['title']}"
    )

    st.write(
        f"**Company:** {application_job['company']}"
    )

    # ---------------------------------------
    # Generate application
    # ---------------------------------------

    if st.button(
        "🚀 Generate Application Package",
        type="primary"
    ):

        with st.spinner(
            "🤖 Gemini is preparing your application..."
        ):

            try:

                # Connect to database
                connection = sqlite3.connect(
                    DATABASE_NAME
                )

                cursor = connection.cursor()

                # Get complete job description
                cursor.execute(
                    """
                    SELECT description
                    FROM jobs
                    WHERE id = ?
                    """,
                    (int(application_job_id),)
                )

                row = cursor.fetchone()

                connection.close()

                # ---------------------------------------
                # Check job description
                # ---------------------------------------

                if row is None:

                    st.error(
                        "❌ Job description not found."
                    )

                else:

                    job_description = row[0]

                    # ---------------------------------------
                    # Generate application package
                    # ---------------------------------------

                    application_package = (
                        generate_application_package(
                            job_description
                        )
                    )

                    st.success(
                        "✅ Application package generated!"
                    )

                    # ---------------------------------------
                    # Why You're a Good Fit
                    # ---------------------------------------

                    st.subheader(
                        "🎯 Why You're a Good Fit"
                    )

                    for reason in application_package[
                        "why_fit"
                    ]:

                        st.write(
                            f"✓ {reason}"
                        )

                    # ---------------------------------------
                    # Resume Improvements
                    # ---------------------------------------

                    st.subheader(
                        "📝 Resume Improvements"
                    )

                    for improvement in application_package[
                        "resume_improvements"
                    ]:

                        st.write(
                            f"• {improvement}"
                        )

                    # ---------------------------------------
                    # Application Questions
                    # ---------------------------------------

                    st.subheader(
                        "💬 Application Questions"
                    )

                    for item in application_package[
                        "application_questions"
                    ]:

                        st.markdown(
                            f"**Q: {item['question']}**"
                        )

                        st.write(
                            item["answer"]
                        )

                        st.divider()

                    # ---------------------------------------
                    # Cover Letter
                    # ---------------------------------------

                    st.subheader(
                        "✉️ Cover Letter"
                    )

                    st.text_area(
                        "Your tailored cover letter",
                        application_package[
                            "cover_letter"
                        ],
                        height=300
                    )

                    # ---------------------------------------
                    # Interview Preparation
                    # ---------------------------------------

                    st.subheader(
                        "📚 Interview Preparation"
                    )

                    for topic in application_package[
                        "interview_preparation"
                    ]:

                        st.write(
                            f"• {topic}"
                        )

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )

else:

    st.info(
        "Analyze or add a job first."
    )