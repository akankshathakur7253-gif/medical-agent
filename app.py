"""
Medical Image Report Generator
Clean UI with PDF Download
"""

import streamlit as st
from io import BytesIO
from PIL import Image
import os

from report_generator import get_generator
from pdf_generator import generate_pdf


# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="MediReport AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================================
# CSS - CLEAN LIGHT THEME
# ============================================================================

st.markdown("""
<style>
    .stApp { background: #f8fafc; }
    
    h1 { color: #1e40af; text-align: center; font-weight: 800; }
    h2 { color: #1e293b; border-bottom: 3px solid #3b82f6; padding-bottom: 8px; }
    h3 { color: #334155; }
    
    .stButton > button {
        background: #2563eb; color: white; border: none;
        border-radius: 10px; padding: 14px; font-weight: 600; width: 100%;
    }
    .stButton > button:hover { background: #1d4ed8; }
    
    .stFileUploader { background: white; border: 2px dashed #94a3b8; border-radius: 16px; padding: 30px; }
    
    .stTextInput > div > div > input, .stNumberInput > div > div > input,
    .stSelectbox > div > div, .stTextArea > div > div > textarea {
        background: white; border: 2px solid #cbd5e1; border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# SIDEBAR
# ============================================================================

with st.sidebar:
    st.markdown("## 🏥 MediReport AI")
    st.markdown("AI-Powered Medical Imaging")
    st.markdown("---")
    st.markdown("### Navigation")
    st.markdown("- 📤 Upload Image")
    st.markdown("- 📋 View Report")
    st.markdown("- ℹ️ Help")
    st.markdown("---")
    
    if os.getenv("GROQ_API_KEY"):
        st.success("✅ AI Online")
    else:
        st.error("❌ API Key Missing")


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    st.title("🏥 MediReport AI")
    st.markdown("<p style='text-align:center;color:#64748b;'>Upload image → AI analyzes → Download PDF report</p>", unsafe_allow_html=True)
    
    if "report_data" not in st.session_state:
        st.session_state.report_data = None
    if "image_bytes" not in st.session_state:
        st.session_state.image_bytes = None
    
    tab1, tab2, tab3 = st.tabs(["📤 Upload & Analyze", "📋 View Report", "ℹ️ Help"])
    
    # ==================== TAB 1: UPLOAD ====================
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📤 Upload Image")
            uploaded_file = st.file_uploader("Choose image", type=["png", "jpg", "jpeg"])
            
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="Preview", use_container_width=True)
                
                img_byte_arr = BytesIO()
                image.save(img_byte_arr, format='PNG')
                st.session_state.image_bytes = img_byte_arr.getvalue()
            
            st.markdown("### 🔬 Imaging Details")
            image_type = st.selectbox("Type", ["X-Ray", "CT Scan", "MRI", "Ultrasound", "Mammography"])
            body_part = st.selectbox("Body Part", ["Chest", "Brain", "Abdomen", "Spine", "Knee", "Shoulder", "Other"])
        
        with col2:
            st.markdown("### 👤 Patient Info")
            col_n, col_a = st.columns(2)
            with col_n:
                name = st.text_input("Name", placeholder="John Doe")
            with col_a:
                age = st.number_input("Age", 0, 120, 30)
            
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            patient_id = st.text_input("Patient ID", placeholder="P-12345")
            history = st.text_area("Clinical History", placeholder="Symptoms...", height=80)
            
            st.markdown("---")
            require_review = st.checkbox("Require Doctor Review", True)
            
            if st.button("🔍 GENERATE REPORT"):
                if not st.session_state.image_bytes:
                    st.error("❌ Upload an image first!")
                elif not os.getenv("GROQ_API_KEY"):
                    st.error("❌ Add GROQ_API_KEY to .env")
                else:
                    with st.spinner("🧠 AI analyzing... (30-60 sec)"):
                        try:
                            gen = get_generator()
                            result = gen.generate_full_report(
                                image_bytes=st.session_state.image_bytes,
                                image_type=image_type,
                                body_part=body_part,
                                patient_info={
                                    "name": name or "Unknown",
                                    "age": str(age),
                                    "gender": gender,
                                    "id": patient_id or "N/A",
                                    "history": history or "None"
                                }
                            )
                            st.session_state.report_data = result
                            st.success("✅ Report generated!")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
    
    # ==================== TAB 2: REPORT ====================
    with tab2:
        if st.session_state.report_data is None:
            st.info("📋 No report yet. Go to Upload tab first.")
        else:
            data = st.session_state.report_data
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            confidence = data["findings"].get("confidence", "medium")
            with col1:
                st.metric("Confidence", confidence.upper())
            with col2:
                abnormalities = len(data["findings"].get("abnormalities", []))
                st.metric("Abnormalities", abnormalities)
            with col3:
                st.metric("Findings", len(data["findings"].get("findings", [])))
            with col4:
                status = "⚠️ Review" if data["report"]["needs_human_review"] else "✅ Ready"
                st.metric("Status", status)
            
            st.markdown("---")
            
            # Patient Info
            with st.expander("👤 Patient Info", expanded=True):
                p = data["patient_info"]
                st.write(f"**Name:** {p.get('name')} | **Age:** {p.get('age')} | **Gender:** {p.get('gender')}")
                st.write(f"**ID:** {p.get('id')} | **Exam:** {data['analysis']['image_type']} of {data['analysis']['body_part']}")
            
            # Findings
            with st.expander("📊 Findings", expanded=True):
                for i, f in enumerate(data["findings"].get("findings", []), 1):
                    sig = f.get("significance", "unknown")
                    color = "green" if sig == "normal" else "orange" if sig == "abnormal" else "red"
                    st.markdown(f"**#{i} {f.get('location', 'Unknown')}** ({sig})")
                    st.markdown(f"*{f.get('observation', 'No details')}*")
                    st.markdown("---")
                
                if data["findings"].get("abnormalities"):
                    st.error("🚨 Abnormalities: " + ", ".join(data["findings"]["abnormalities"]))
            
            # Full Report
            with st.expander("📋 Full Report", expanded=True):
                st.markdown(data["report"]["report_text"])
                
                if data["report"]["needs_human_review"]:
                    st.error("⚠️ CRITICAL: This report needs immediate physician review!")
            
            # PDF DOWNLOAD
            st.markdown("---")
            st.markdown("### 📥 Download Report")
            
            if st.button("📄 Generate PDF Report"):
                with st.spinner("Creating PDF..."):
                    pdf_bytes = generate_pdf(data, st.session_state.image_bytes)
                    
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_bytes,
                        file_name=f"MediReport_{data['patient_info'].get('id', 'unknown')}_{data['generated_at'][:10]}.pdf",
                        mime="application/pdf"
                    )
                    st.success("✅ PDF ready! Click Download.")
    
    # ==================== TAB 3: HELP ====================
    with tab3:
        st.markdown("## How to Use")
        st.info("1. Upload medical image\n2. Enter patient details\n3. Click Generate Report\n4. Review findings\n5. Download PDF")
        
        st.warning("⚠️ All AI reports must be reviewed by a doctor before clinical use.")
        
        st.markdown("### Supported Types")
        st.write("X-Ray, CT Scan, MRI, Ultrasound, Mammography")


if __name__ == "__main__":
    main()