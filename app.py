import streamlit as st
import pandas as pd
import json
from datetime import datetime
from io import BytesIO

# --- CONFIG & STYLING ---
st.set_page_config(page_title="SSC (ER) Allocation System", layout="wide")

# Custom CSS to mimic your blue/white theme
st.markdown("""
    <style>
    .main { background-color: #f0f8ff; }
    .stButton>button { background-color: #4169e1; color: white; width: 100%; }
    h1 { color: #00008b; text-align: center; }
    </style>
    """, unsafe_allow_index=True)

# --- SESSION STATE INITIALIZATION ---
if 'exam_data' not in st.session_state:
    st.session_state.exam_data = {}
if 'current_exam' not in st.session_state:
    st.session_state.current_exam = None

# --- HELPER FUNCTIONS ---
def save_data():
    # In a web environment, we often download the data as a backup
    return json.dumps(st.session_state.exam_data, indent=4)

# --- HEADER ---
st.title("STAFF SELECTION COMMISSION (ER), KOLKATA")
st.subheader("Centre Coordinator & Flying Squad Allocation System")

# --- SIDEBAR: EXAM MANAGEMENT ---
with st.sidebar:
    st.header("📋 Exam Management")
    new_exam_name = st.text_input("New Exam Name")
    new_exam_year = st.selectbox("Exam Year", range(2024, 2030))
    
    if st.button("Create/Select Exam"):
        exam_key = f"{new_exam_name} ({new_exam_year})"
        if exam_key not in st.session_state.exam_data:
            st.session_state.exam_data[exam_key] = {"allocations": []}
        st.session_state.current_exam = exam_key
        st.success(f"Active Exam: {exam_key}")

    st.divider()
    
    # Backup Management
    st.header("💾 Data Backup")
    json_data = save_data()
    st.download_button(
        label="Download Allocation Data (JSON)",
        data=json_data,
        file_name=f"ssc_backup_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json"
    )
    
    uploaded_file = st.file_uploader("Restore from Backup", type="json")
    if uploaded_file:
        st.session_state.exam_data = json.load(uploaded_file)
        st.success("Backup Restored!")

# --- MAIN CONTENT ---
if st.session_state.current_exam:
    current_key = st.session_state.current_exam
    st.info(f"Currently Managing: **{current_key}**")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.write("### Add New Allocation")
        with st.form("allocation_form"):
            date = st.date_input("Exam Date")
            venue = st.text_input("Venue Name")
            io_name = st.text_input("IO Name")
            role = st.selectbox("Role", ["Centre Coordinator", "Flying Squad", "EY Personnel"])
            shifts = st.number_input("No. of Shifts", min_value=1, value=1)
            
            # Calculate Remuneration (Your logic)
            rate = 450 if shifts == 1 else 750
            if role == "EY Personnel": rate = 5000
            
            submit = st.form_submit_button("Add to List")
            
            if submit:
                new_entry = {
                    "Date": str(date),
                    "Venue": venue,
                    "IO Name": io_name,
                    "Role": role,
                    "Shifts": shifts,
                    "Remuneration": rate,
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                st.session_state.exam_data[current_key]["allocations"].append(new_entry)
                st.toast("Allocation Added!")

    with col2:
        st.write("### Allocation Records")
        allocations = st.session_state.exam_data[current_key]["allocations"]
        if allocations:
            df = pd.DataFrame(allocations)
            st.dataframe(df, use_container_width=True)
            
            if st.button("Clear All Allocations"):
                st.session_state.exam_data[current_key]["allocations"] = []
                st.rerun()
        else:
            st.warning("No allocations recorded yet for this exam.")

else:
    st.warning("Please create or select an exam from the sidebar to begin.")

st.markdown("---")
st.caption("Designed by Bijay Paswan | SSC (ER) Kolkata")