import streamlit as st
import requests
import pandas as pd
import plotly.express as px

API_URL = "http://127.0.0.1:8000"

# Set page config for a professional look
st.set_page_config(page_title="EduPredict Dashboard", layout="wide")

st.title("EduPredict: Student Analytics Portal")
st.markdown("---")

# 1. Sidebar for Inputs
st.sidebar.header("Dashboard Filters")
top_n = st.sidebar.slider("Show Top Students", 5, 20, 5)

st.sidebar.markdown("---")
st.sidebar.subheader("Log New Test Result")

with st.sidebar.form("add_record_form"):
    s_id = st.number_input("Student ID", min_value=1, step=1)
    t_id = st.number_input("Test ID", min_value=1, step=1)
    score = st.number_input("Score Obtained", min_value=0.0, max_value=100.0)
    time_val = st.number_input("Time Spent (Mins)", min_value=1, step=1)
    
    submit_btn = st.form_submit_button("Save Record")

if submit_btn:
    payload = {
        "student_id": int(s_id),
        "test_id": int(t_id),
        "score_obtained": float(score),
        "time_spent_mins": int(time_val)
    }
    
    res = requests.post(f"{API_URL}/attempts/add", json=payload)
    if res.status_code == 200:
        st.sidebar.success("✅ Record stored successfully!")
        # Optional: Trigger a rerun to update the charts
        st.rerun()
    else:
        st.sidebar.error("❌ Failed to store record.")

# 2. Fetch Data from FastAPI
API_URL = "http://127.0.0.1:8000"

def get_data(endpoint):
    try:
        response = requests.get(f"{API_URL}/{endpoint}")
        return response.json()
    except:
        return None

# 3. Layout: Metrics Row
subject_perf = get_data("analytics/subject-performance")

if subject_perf:
    df_perf = pd.DataFrame(subject_perf)
    
    # KPIs in Columns
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Assessments", df_perf['total_attempts'].sum())
    with col2:
        st.metric("Avg. Platform Score", f"{round(df_perf['avg_score'].mean(), 2)}%")
    with col3:
        st.metric("Most Popular Subject", df_perf.loc[df_perf['total_attempts'].idxmax()]['subject'])

    st.markdown("---")

    # 4. Layout: Visualizations
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Performance by Subject")
        fig_score = px.bar(df_perf, x='subject', y='avg_score', 
                           color='subject', title="Average Score (%)")
        st.plotly_chart(fig_score, use_container_width=True)

    with col_right:
        st.subheader("Time Investment vs Score")
        fig_scatter = px.scatter(df_perf, x='avg_time', y='avg_score', 
                                 size='total_attempts', hover_name='subject',
                                 title="Time Spent (mins) vs Score")
        st.plotly_chart(fig_scatter, use_container_width=True)

# 5. Top Students Table
st.subheader(f"🏆 Top {top_n} Performers")
top_students = get_data(f"analytics/top-students?limit={top_n}")
if top_students:
    st.table(pd.DataFrame(top_students))

else:
    st.error("Could not connect to the Backend. Make sure your FastAPI server is running!")


st.markdown("---")
st.subheader("🚨 AI Risk Analysis (At-Risk Students)")

# 1. Fetch features
features = get_data("ml/student-features")
if features:
    # 2. In a real app, the Backend handles the ML logic
    # For now, we'll display the "At-Risk" students
    df_ml = pd.DataFrame(features)
    
    # Logic to flag risk (matches our personas)
    at_risk = df_ml[(df_ml['avg_score'] < 50)]
    
    if not at_risk.empty:
        st.warning(f"Found {len(at_risk)} students performing below 50%.")
        st.dataframe(at_risk[['student_id', 'avg_score', 'avg_time', 'total_tests']])
    else:
        st.success("No high-risk students detected today!")


