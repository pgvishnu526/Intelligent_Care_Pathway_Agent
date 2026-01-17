import streamlit as st
import requests
from datetime import datetime
import time

# ================= CONFIG =================
API_BASE_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Intelligent Care Pathway Agent",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ================= MODERN PROFESSIONAL CSS =================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 0 !important;
    }
    
    .block-container {
        padding: 2rem 3rem !important;
        max-width: 100% !important;
    }
    
    /* Remove all white borders and lines */
    .stApp, section, div[data-testid="stVerticalBlock"], div[data-testid="stHorizontalBlock"] {
        background: transparent !important;
        border: none !important;
    }
    
    hr {
        display: none !important;
    }
    
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        color: #f8fafc; /* Fallback color */
        margin-bottom: 10px;
    }

    .gradient-text {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: #94a3b8;
        font-weight: 400;
    }
    
    /* Global Reset for Borders */
    .stApp, header, section, footer {
        border: none !important;
    }

    .glass-card {
        background: rgba(17, 25, 40, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-radius: 20px;
        padding: 30px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #e2e8f0;
        margin-bottom: 25px;
    }

    /* Style input fields to seem "floating" without harsh borders */
    .stTextInput > div > div, .stNumberInput > div > div, .stTextArea > div > div {
        background: rgba(30, 41, 59, 0.6) !important;
        border: none !important;
        border-bottom: 2px solid rgba(102, 126, 234, 0.5) !important;
        border-radius: 8px 8px 0 0 !important;
        color: white !important;
    }
    
    .stTextInput input, .stNumberInput input, .stTextArea textarea {
        color: white !important;
    }

    .section-title {
        color: #f8fafc;
    }
    
    .upload-zone {
        border: 2px dashed rgba(255, 255, 255, 0.2);
        background: rgba(30, 41, 59, 0.4);
        border-radius: 16px;
        padding: 40px;
        text-align: center;
    }
    
    .care-plan-box {
        background: rgba(30, 41, 59, 0.6);
        padding: 30px;
        border-radius: 16px;
        color: #e2e8f0;
        line-height: 1.8;
        border-left: 5px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# ================= SESSION STATE =================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "auth"
if "results" not in st.session_state:
    st.session_state.results = None
if "input_mode" not in st.session_state:
    st.session_state.input_mode = "report"
if "form_data" not in st.session_state:
    st.session_state.form_data = {
        "symptoms_preset": [],
        "symptoms_custom": "",
        "report_file": None,
        "age": 35,
        "bp": 120,
        "glucose": 100,
        "chol": 200,
        "bmi": 22.5
    }

# ================= UTILS =================
def reset_app():
    st.session_state.results = None
    st.session_state.input_mode = "report"
    st.session_state.form_data = {
        "symptoms_preset": [],
        "symptoms_custom": "",
        "report_file": None,
        "age": 35,
        "bp": 120,
        "glucose": 100,
        "chol": 200,
        "bmi": 22.5
    }
    st.session_state.current_page = "assessment"
    st.rerun()

# ================= AUTH PAGE =================
def show_auth_page():
    st.markdown("<div style='text-align: center; margin-bottom: 50px; margin-top: 80px;'>", unsafe_allow_html=True)
    st.markdown("<h1 class='main-header'>🏥 <span class='gradient-text'>Intelligent Care Pathway</span></h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>AI-Driven Personalized Healthcare Orchestration</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<div class='glass-card auth-container'>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])

        with tab1:
            with st.form("login_form"):
                st.markdown("#### Welcome Back")
                email = st.text_input("📧 Email Address", placeholder="your.email@example.com")
                password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
                st.write("")
                submit = st.form_submit_button("Sign In", use_container_width=True)

                if submit:
                    try:
                        res = requests.post(f"{API_BASE_URL}/auth/login", json={"email": email, "password": password})
                        if res.status_code == 200:
                            st.session_state.user = res.json()
                            st.session_state.authenticated = True
                            st.session_state.current_page = "assessment"
                            st.toast("✅ Login successful!", icon="🎉")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials")
                    except Exception as e:
                        st.error(f"⚠️ Connection error: {e}")

        with tab2:
            with st.form("signup_form"):
                st.markdown("#### Create Your Account")
                name = st.text_input("👤 Full Name", placeholder="John Doe")
                email = st.text_input("📧 Email Address", placeholder="your.email@example.com")
                password = st.text_input("🔒 Password", type="password", placeholder="Choose a strong password")
                st.write("")
                submit = st.form_submit_button("Create Account", use_container_width=True)

                if submit:
                    try:
                        res = requests.post(f"{API_BASE_URL}/auth/signup", json={"name": name, "email": email, "password": password})
                        if res.status_code == 200:
                            st.session_state.user = res.json()
                            st.session_state.authenticated = True
                            st.session_state.current_page = "assessment"
                            st.toast("🎉 Account created successfully!", icon="✅")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(f"❌ {res.json().get('detail', 'Signup failed')}")
                    except Exception as e:
                        st.error(f"⚠️ Connection error: {e}")
        
        st.markdown("</div>", unsafe_allow_html=True)

# ================= ASSESSMENT PAGE =================
def show_assessment_page():
    user = st.session_state.user
    
    # Header with user info
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"<h1 class='main-header'><span class='gradient-text'>Health Assessment</span></h1>", unsafe_allow_html=True)
        st.markdown(f"<p class='sub-header'>Welcome back, {user.get('name', 'User')}! Let's analyze your health today.</p>", unsafe_allow_html=True)
    with col2:
        st.write("")
        st.write("")
        if st.button("🚪 Logout", key="logout"):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.current_page = "auth"
            st.rerun()
    
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    
    # Input Mode Selector
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>📋 Choose Input Method</div>", unsafe_allow_html=True)
    
    mode_col1, mode_col2 = st.columns(2)
    with mode_col1:
        if st.button("📄 Report Upload + Symptoms", use_container_width=True, 
                     type="primary" if st.session_state.input_mode == "report" else "secondary"):
            st.session_state.input_mode = "report"
            st.rerun()
    with mode_col2:
        if st.button("✍️ Manual Entry + Symptoms", use_container_width=True,
                     type="primary" if st.session_state.input_mode == "manual" else "secondary"):
            st.session_state.input_mode = "manual"
            st.rerun()
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    
    # Main Input Area
    if st.session_state.input_mode == "report":
        show_report_mode()
    else:
        show_manual_mode()

# ================= REPORT MODE =================
def show_report_mode():
    data = st.session_state.form_data
    
    col1, col2 = st.columns([1, 1])
    
    # Left: Document Upload
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>📤 Upload Medical Report</div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div class='upload-zone'>
            <p style='font-size: 3rem; margin: 0;'>📄</p>
            <p style='font-size: 1.1rem; font-weight: 600; color: #e2e8f0; margin: 10px 0;'>
                Drop your PDF file here
            </p>
            <p style='font-size: 0.9rem; color: #94a3b8;'>
                Supported format: PDF Only
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded = st.file_uploader(
            "Choose file", 
            type=["pdf"],
            label_visibility="collapsed"
        )
        
        if uploaded:
            data["report_file"] = uploaded
            st.success(f"✅ **{uploaded.name}** uploaded successfully")
            st.info("💡 System will auto-extract vitals from your report")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Right: Symptoms
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🤒 Describe Your Symptoms</div>", unsafe_allow_html=True)
        
        st.markdown("**Common Symptoms** (Select all that apply)")
        
        common_symptoms = [
            "Chest pain", "Fatigue", "Headache", "Dizziness", 
            "Shortness of breath", "Nausea", "Frequent urination", 
            "Excessive thirst", "Sweating", "Irregular heartbeat"
        ]
        
        selected = st.multiselect(
            "symptoms_select",
            common_symptoms,
            default=data["symptoms_preset"],
            label_visibility="collapsed"
        )
        data["symptoms_preset"] = selected
        
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        st.markdown("**Additional Symptoms** (Type to describe)")
        
        custom_text = st.text_area(
            "custom_symptoms",
            value=data["symptoms_custom"],
            placeholder="Example: Sharp pain in left arm, dizziness when standing up, occasional numbness...",
            height=120,
            label_visibility="collapsed"
        )
        data["symptoms_custom"] = custom_text
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Submit Button
    st.markdown("<div style='text-align: center; margin-top: 30px;'>", unsafe_allow_html=True)
    if st.button("🚀 Analyze My Health", use_container_width=False, type="primary"):
        if not data["report_file"] and not selected and not custom_text.strip():
            st.error("⚠️ Please upload a report OR describe symptoms")
        else:
            process_submission_report()
    st.markdown("</div>", unsafe_allow_html=True)

# ================= MANUAL MODE =================
def show_manual_mode():
    data = st.session_state.form_data
    
    col1, col2 = st.columns([1, 1])
    
    # Left: Vitals Input
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🩺 Enter Your Vitals</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='input-group'>", unsafe_allow_html=True)
        age = st.number_input("👤 Age (years)", 1, 120, value=data["age"], step=1)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='input-group'>", unsafe_allow_html=True)
        bp = st.number_input("💓 Blood Pressure - Systolic (mmHg)", 80, 250, value=data["bp"], step=1)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='input-group'>", unsafe_allow_html=True)
        glucose = st.number_input("🩸 Blood Glucose (mg/dL)", 50, 500, value=data["glucose"], step=1)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='input-group'>", unsafe_allow_html=True)
        chol = st.number_input("🧪 Cholesterol (mg/dL)", 100, 500, value=data["chol"], step=1)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='input-group'>", unsafe_allow_html=True)
        bmi = st.number_input("⚖️ BMI (Body Mass Index)", 10.0, 60.0, value=data["bmi"], step=0.1, format="%.1f")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Save to state
        data["age"] = age
        data["bp"] = bp
        data["glucose"] = glucose
        data["chol"] = chol
        data["bmi"] = bmi
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Right: Symptoms
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🤒 Describe Your Symptoms</div>", unsafe_allow_html=True)
        
        st.markdown("**Common Symptoms** (Select all that apply)")
        
        common_symptoms = [
            "Chest pain", "Fatigue", "Headache", "Dizziness", 
            "Shortness of breath", "Nausea", "Frequent urination", 
            "Excessive thirst", "Sweating", "Irregular heartbeat"
        ]
        
        selected = st.multiselect(
            "symptoms_select_manual",
            common_symptoms,
            default=data["symptoms_preset"],
            label_visibility="collapsed"
        )
        data["symptoms_preset"] = selected
        
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        st.markdown("**Additional Symptoms** (Type to describe)")
        
        custom_text = st.text_area(
            "custom_symptoms_manual",
            value=data["symptoms_custom"],
            placeholder="Example: Sharp pain in left arm, dizziness when standing up, occasional numbness...",
            height=180,
            label_visibility="collapsed"
        )
        data["symptoms_custom"] = custom_text
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Submit Button
    st.markdown("<div style='text-align: center; margin-top: 30px;'>", unsafe_allow_html=True)
    if st.button("🚀 Analyze My Health", use_container_width=False, type="primary", key="manual_submit"):
        if not selected and not custom_text.strip():
            st.error("⚠️ Please describe at least one symptom")
        else:
            process_submission_manual()
    st.markdown("</div>", unsafe_allow_html=True)

# ================= SUBMISSION LOGIC =================
def process_submission_report():
    data = st.session_state.form_data
    user_id = st.session_state.user["user_id"]
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    # Combine symptoms
    all_symptoms = ", ".join(data["symptoms_preset"])
    if data["symptoms_custom"]:
        all_symptoms += f" | {data['symptoms_custom']}"
    
    with st.status("🤖 AI Agents analyzing your health...", expanded=True) as status:
        st.write("📄 Document Agent extracting vitals...")
        time.sleep(1)
        st.write("🔬 Medical Extractor processing data...")
        time.sleep(1)
        st.write("🧠 Knowledge Graph validation...")
        
        try:
            if data['report_file']:
                files = {"file": (data['report_file'].name, data['report_file'].getvalue(), "application/pdf")}
                payload = {
                    "user_id": user_id,
                    "symptoms": all_symptoms,
                    "report_date": today
                }
                
                res = requests.post(f"{API_BASE_URL}/run_care_pathway_with_pdf", files=files, data=payload)
            else:
                payload = {
                    "user_id": user_id,
                    "symptoms": all_symptoms,
                    "report_date": today
                }
                
                res = requests.post(f"{API_BASE_URL}/run_care_pathway", json=payload)
            
            if res.status_code == 200:
                st.session_state.results = res.json()
                st.session_state.current_page = "results"
                status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
                time.sleep(0.5)
                st.rerun()
            else:
                status.update(label="❌ Error occurred", state="error")
                st.error(res.text)
                
        except Exception as e:
            st.error(f"⚠️ Connection failed: {e}")

def process_submission_manual():
    data = st.session_state.form_data
    user_id = st.session_state.user["user_id"]
    today = datetime.utcnow().strftime("%Y-%m-%d")
    
    # Combine symptoms
    all_symptoms = ", ".join(data["symptoms_preset"])
    if data["symptoms_custom"]:
        all_symptoms += f" | {data['symptoms_custom']}"
    
    with st.status("🤖 AI Agents analyzing your health...", expanded=True) as status:
        st.write("🔬 Medical Extractor processing vitals...")
        time.sleep(1)
        st.write("🧠 Knowledge Graph validation...")
        time.sleep(1)
        st.write("📊 Risk assessment in progress...")
        
        try:
            payload = {
                "user_id": user_id,
                "symptoms": all_symptoms,
                "report_date": today,
                "age": data['age'],
                "bp": data['bp'],
                "glucose": data['glucose'],
                "chol": data['chol'],
                "bmi": data['bmi']
            }
            
            res = requests.post(f"{API_BASE_URL}/run_care_pathway", json=payload)
            
            if res.status_code == 200:
                st.session_state.results = res.json()
                st.session_state.current_page = "results"
                status.update(label="✅ Analysis Complete!", state="complete", expanded=False)
                time.sleep(0.5)
                st.rerun()
            else:
                status.update(label="❌ Error occurred", state="error")
                st.error(res.text)
                
        except Exception as e:
            st.error(f"⚠️ Connection failed: {e}")

# ================= RESULTS DASHBOARD =================
def show_results_page():
    r = st.session_state.results
    
    st.markdown("<h1 class='main-header'>📊 Your Health Analysis Report</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>AI-powered comprehensive health assessment</p>", unsafe_allow_html=True)
    
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    
    # Risk Level Badge
    risk = r.get("risk_level", "Unknown")
    risk_class = "low"
    if risk == "High": risk_class = "high"
    elif risk == "Medium": risk_class = "medium"
    
    st.markdown(f"""
    <div style='text-align: center; margin-bottom: 30px;'>
        <span class='risk-badge risk-{risk_class}'>Overall Risk: {risk}</span>
    </div>
    """, unsafe_allow_html=True)

    # Metrics Row
    col1, col2, col3 = st.columns(3)
    
    def get_risk_display(val):
        if isinstance(val, (int, float)):
            percentage = f"{val:.1%}"
            return percentage
        return val if val else "N/A"
    
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Diabetes Risk</div>
            <div class='metric-value'>{get_risk_display(r.get('diabetes_risk'))}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Heart Disease Risk</div>
            <div class='metric-value'>{get_risk_display(r.get('heart_disease_risk'))}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        needs_hosp = "Required 🏥" if r.get("needs_hospital") else "Not Required ✅"
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Hospitalization(Only for Outdated condition)</div>
            <div class='metric-value' style='font-size: 1.5rem;'>{needs_hosp}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin: 40px 0;'></div>", unsafe_allow_html=True)

    # Care Plan
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🩺 Personalized Care Plan</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='care-plan-box'>{r.get('care_plan', 'No plan generated.')}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Agent Logs
    with st.expander("🤖 View AI Agent Processing Details"):
        st.json(r.get("agent_logs", []))

    st.markdown("<div style='text-align: center; margin-top: 40px;'>", unsafe_allow_html=True)
    if st.button("🔄 Start New Assessment", use_container_width=False):
        reset_app()
    st.markdown("</div>", unsafe_allow_html=True)

# ================= MAIN ROUTER =================
def main():
    if not st.session_state.authenticated:
        show_auth_page()
    elif st.session_state.current_page == "assessment":
        show_assessment_page()
    elif st.session_state.current_page == "results":
        show_results_page()

if __name__ == "__main__":
    main()