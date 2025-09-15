import streamlit as st
import pandas as pd

# -------------------------------
# Load dataset
# -------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("internships_data.csv")

df = load_data()

# -------------------------------
# Scoring Function
# -------------------------------
def compute_score(row, user_skills, user_education, user_interests, user_location):
    score = 0

    # --- Skills Match ---
    job_skills = str(row["required_skills"]).lower().split(",")
    skill_matches = set(user_skills).intersection(set(job_skills))
    score += len(skill_matches) * 5  # weight skills more

    # --- Education Match ---
    job_desc = str(row["description"]).lower()
    if user_education and user_education.lower() in job_desc:
        score += 5

    # --- Interest Match ---
    job_title = str(row["title"]).lower()
    interest_matches = [i for i in user_interests if i in job_title]
    score += len(interest_matches) * 3

    # --- Location Match ---
    if user_location and user_location.lower() in str(row["location"]).lower():
        score += 2

    return score

# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="Internship Recommendation System", layout="wide")

st.title("🎯 Internship Recommendation System")

st.sidebar.header("Enter Your Profile")

skills_input = st.sidebar.text_input("Your Skills (comma separated)", "python, data analysis")
education_input = st.sidebar.text_input("Your Education (e.g., B.Tech, MBA)", "B.Tech")
interests_input = st.sidebar.text_input("Your Interests (comma separated)", "machine learning, web development")
location_input = st.sidebar.text_input("Preferred Location", "remote")

# Clean user inputs
user_skills = [s.strip().lower() for s in skills_input.split(",") if s.strip()]
user_interests = [i.strip().lower() for i in interests_input.split(",") if i.strip()]
user_education = education_input.strip()
user_location = location_input.strip()

if st.sidebar.button("Get Recommendations"):
    # Compute scores
    df["Score"] = df.apply(
        lambda row: compute_score(
            row, user_skills, user_education, user_interests, user_location
        ),
        axis=1,
    )

    recommendations = df.sort_values(by="Score", ascending=False).head(5)

    st.subheader("✅ Top 5 Recommended Internships")

    # -------------------------------
    # CSS for cards
    # -------------------------------
    st.markdown(
        """
        <style>
        .card {
            border: 2px solid #ddd;
            border-radius: 12px;
            padding: 16px;
            margin: 10px;
            background-color: var(--background-color);
            color: var(--text-color);
            box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
        }
        .card h3 {
            margin: 0;
            color: var(--text-color);
        }
        .apply-btn {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            margin-top: 10px;
        }
        .card-container {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
        }
        .card-item {
            flex: 0 0 calc(50% - 20px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # -------------------------------
    # Display recommendations in 2-column grid
    # -------------------------------
    st.markdown('<div class="card-container">', unsafe_allow_html=True)

    for _, row in recommendations.iterrows():
        st.markdown(
            f"""
            <div class="card-item">
                <div class="card">
                    <h3>{row['title']}</h3>
                    <p><b>📌 Company:</b> {row['company']}</p>
                    <p><b>📍 Location:</b> {row['location']}</p>
                    <p><b>🛠 Skills:</b> {row['required_skills']}</p>
                    <p><b>💰 Stipend:</b> {row['stipend']}</p>
                    <p><b>⏳ Duration:</b> {row['duration_weeks']} weeks</p>
                    <p><b>🗓 Deadline:</b> {row['deadline']}</p>
                    <a href="https://dummy-apply-link.com" target="_blank" class="apply-btn">Apply Now</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
