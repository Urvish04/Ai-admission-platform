import streamlit as st
import requests

# --- Page Configuration ---
st.set_page_config(page_title="AI Admission Predictor", page_icon="🎓", layout="centered")

st.title("🎓 AI Graduate Admission Predictor")
st.write("Enter your academic profile below to predict your chances of admission to a graduate program.")
st.markdown("---")

# --- Input Form ---
with st.form("prediction_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        gre = st.number_input("GRE Score", min_value=290, max_value=340, value=320)
        toefl = st.number_input("TOEFL Score", min_value=92, max_value=120, value=110)
        rating = st.slider("Target University Rating", 1, 5, 4)
        research = st.selectbox("Research Experience", options=[0, 1], format_func=lambda x: "Yes" if x == 1 else "No")
        
    with col2:
        cgpa = st.number_input("Undergraduate CGPA (out of 10)", min_value=6.8, max_value=10.0, value=8.5, step=0.1)
        sop = st.slider("Statement of Purpose (Strength)", 1.0, 5.0, 4.0, step=0.5)
        lor = st.slider("Letter of Recommendation (Strength)", 1.0, 5.0, 4.0, step=0.5)
        
    # Submit button
    submit = st.form_submit_button("Predict Admission Chance", type="primary", use_container_width=True)

# --- Logic & API Connection ---
if submit:
    # 1. Package the data exactly how our FastAPI server expects it
    payload = {
        "gre_score": gre,
        "toefl_score": toefl,
        "university_rating": rating,
        "sop": sop,
        "lor": lor,
        "cgpa": cgpa,
        "research": research
    }
    
    try:
        # 2. Send the data to the live backend API on Render
        with st.spinner("Analyzing profile..."):
            response = requests.post("https://admission-predictor-hj4s.onrender.com/predict", json=payload)
            response.raise_for_status()
            
            # 3. Process the results
            result = response.json()
            chance = result["admission_chance"] * 100
            
            st.markdown("---")
            st.success(f"### Predicted Admission Chance: **{chance:.1f}%**")
            
            # Visual flair
            st.progress(int(chance))
            
            if chance > 80:
                st.balloons()
                
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to connect to the backend prediction server. Is your FastAPI app running? (Error: {e})")