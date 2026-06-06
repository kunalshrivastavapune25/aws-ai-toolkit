import streamlit as st
import anthropic
import base64
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Infra Builder", page_icon="🏗️", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@700;800&display=swap');
    .stApp { background: #0a0e1a; color: #e2e8f0; }
    .stApp, .stApp p, .stApp div { font-family: 'Syne', sans-serif; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .stButton>button { background: #1e40af; color: white; border: none; border-radius: 8px; font-weight: 700; }
    .stButton>button:hover { background: #2563eb; }
    .stDownloadButton>button { background: #065f46; color: white; border: none; border-radius: 8px; }
    pre, code { font-family: 'JetBrains Mono', monospace !important; background: #0f172a !important; }
    .stTabs [data-baseweb="tab"] { color: #64748b; }
    .stTabs [aria-selected="true"] { color: #38bdf8 !important; }
</style>
""", unsafe_allow_html=True)

st.title("🏗️ Infra Builder")
st.caption("Upload an AWS architecture diagram → get Terraform + CloudFormation code using Claude Vision")

# API Key check
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    api_key = st.sidebar.text_input("🔑 Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.warning("Enter your Anthropic API key in the sidebar to continue.")
        st.stop()

client = anthropic.Anthropic(api_key=api_key)

# Upload
uploaded = st.file_uploader("Upload Architecture Diagram (PNG/JPG)", type=["png", "jpg", "jpeg"])

if uploaded:
    st.image(uploaded, caption="Your Architecture Diagram", use_container_width=True)

    if st.button("🚀 Generate Infrastructure Code", type="primary", use_container_width=True):
        # Encode image
        img_data = base64.standard_b64encode(uploaded.read()).decode("utf-8")
        media_type = "image/png" if uploaded.name.endswith(".png") else "image/jpeg"

        with st.spinner("🔍 Step 1/3 — Analyzing architecture diagram..."):
            analysis_resp = client.messages.create(
                model="claude-opus-4-6",
                max_tokens=1500,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": img_data}},
                        {"type": "text", "text": """Analyze this AWS architecture diagram. Identify:
1. All AWS services (VPCs, EC2, S3, RDS, Lambda, etc.)
2. How they connect to each other
3. Any subnets, security groups, or networking components
4. Data flow direction

Be specific and structured."""}
                    ]
                }]
            )
            analysis = analysis_resp.content[0].text
            st.session_state.analysis = analysis

        with st.spinner("📝 Step 2/3 — Generating Terraform code..."):
            tf_resp = client.messages.create(
                model="claude-opus-4-6",
                max_tokens=3000,
                messages=[{
                    "role": "user",
                    "content": f"""Based on this AWS architecture analysis, write complete Terraform HCL code (main.tf):

{analysis}

Requirements:
- Include all identified AWS resources
- Use variables for account-specific values
- Add proper tags
- Include outputs for key resource IDs
- Output ONLY the HCL code, no explanations"""
                }]
            )
            st.session_state.terraform = tf_resp.content[0].text

        with st.spinner("☁️ Step 3/3 — Generating CloudFormation YAML..."):
            cfn_resp = client.messages.create(
                model="claude-opus-4-6",
                max_tokens=3000,
                messages=[{
                    "role": "user",
                    "content": f"""Based on this AWS architecture analysis, write complete CloudFormation YAML:

{analysis}

Requirements:
- Include all identified AWS resources
- Use Parameters for account-specific values
- Add proper Tags
- Include Outputs section
- Output ONLY the YAML code, no explanations"""
                }]
            )
            st.session_state.cloudformation = cfn_resp.content[0].text

        st.success("✅ All 3 steps complete!")

# Results
if "analysis" in st.session_state:
    st.markdown("---")
    tab1, tab2, tab3 = st.tabs(["🔍 Architecture Analysis", "🔧 Terraform (main.tf)", "☁️ CloudFormation (main.yml)"])

    with tab1:
        st.markdown(st.session_state.analysis)

    with tab2:
        # Clean code block markers
        tf_code = st.session_state.terraform.replace("```hcl","").replace("```","").strip()
        st.code(tf_code, language="hcl")
        st.download_button("📥 Download main.tf", tf_code, "main.tf", "text/plain", use_container_width=True)

    with tab3:
        cfn_code = st.session_state.cloudformation.replace("```yaml","").replace("```","").strip()
        st.code(cfn_code, language="yaml")
        st.download_button("📥 Download main.yml", cfn_code, "main.yml", "text/plain", use_container_width=True)

    if st.button("🔄 Clear & Start Over"):
        for k in ["analysis","terraform","cloudformation"]:
            st.session_state.pop(k, None)
        st.rerun()
