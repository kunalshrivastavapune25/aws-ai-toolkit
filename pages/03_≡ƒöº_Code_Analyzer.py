import streamlit as st
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Code Analyzer", page_icon="🔧", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');
    .stApp { background: #0a0e1a; color: #e2e8f0; font-family: 'Syne', sans-serif; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .stButton>button { background: #1e40af; color: white; border: none; border-radius: 8px; font-weight: 700; }
    .stDownloadButton>button { background: #065f46; color: white; border: none; border-radius: 8px; }
    pre, code { font-family: 'JetBrains Mono', monospace !important; background: #0f172a !important; }
    .stTabs [data-baseweb="tab"] { color: #64748b; }
    .stTabs [aria-selected="true"] { color: #38bdf8 !important; }
    .stTextArea textarea { background: #0f172a !important; color: #e2e8f0 !important; font-family: 'JetBrains Mono', monospace; }
    .stSelectbox div { background: #0f172a !important; }
</style>
""", unsafe_allow_html=True)

st.title("🔧 Code Analyzer")
st.caption("Paste your CloudFormation / Terraform / Boto3 code → get architecture explanation, improvements, and documentation")

# API Key
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    api_key = st.sidebar.text_input("🔑 Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.warning("Enter your Anthropic API key in the sidebar.")
        st.stop()

client = anthropic.Anthropic(api_key=api_key)

# Sidebar options
with st.sidebar:
    st.header("⚙️ Options")
    code_type = st.selectbox("Code Type", ["CloudFormation (YAML)", "Terraform (HCL)", "Boto3 (Python)", "AWS CDK", "Other"])
    analysis_depth = st.selectbox("Analysis Depth", ["Standard", "Deep (Slower but thorough)"])
    st.markdown("---")
    st.markdown("**💡 What you get:**")
    st.markdown("""
- 🏗️ Architecture explanation
- 🔧 AWS services breakdown
- ⚠️ Issues & improvements
- 🚀 Advanced version of code
- 📝 README documentation
    """)

# Main input
code_input = st.text_area(
    "Paste your code here:",
    height=300,
    placeholder=f"Paste your {code_type} code here...",
    help="Supports CloudFormation YAML, Terraform HCL, Boto3 Python, CDK"
)

if st.button("🔍 Analyze Code", type="primary", use_container_width=True, disabled=not code_input):
    max_tokens = 4000 if analysis_depth == "Deep (Slower but thorough)" else 2000

    results = {}

    # Run all 4 analyses
    prompts = {
        "architecture": f"""Act as an AWS Solutions Architect. Analyze this {code_type} code:

{code_input}

Provide:
1. High-level architecture overview
2. Step-by-step component interaction flow
3. Key AWS services and their purpose
4. Simple ASCII diagram of the architecture""",

        "improvements": f"""Act as a senior AWS Solutions Architect. Review this {code_type} code:

{code_input}

Suggest improvements for:
1. Security (IAM, encryption, networking)
2. Cost optimization
3. High availability & fault tolerance
4. Performance
5. AWS best practices compliance
Be specific and actionable.""",

        "improved_code": f"""Act as a senior AWS DevOps engineer. Rewrite this {code_type} code with all best practices applied:

{code_input}

Produce an improved, production-ready version. Include comments explaining key changes. Output ONLY the code.""",

        "readme": f"""Generate a README.md for this {code_type} code:

{code_input}

Include: Overview, Architecture, Prerequisites, How to Deploy, Parameters/Variables, Outputs, and Troubleshooting."""
    }

    labels = {
        "architecture": "🏗️ Analyzing architecture...",
        "improvements": "⚠️ Finding improvements...",
        "improved_code": "✨ Generating improved code...",
        "readme": "📝 Writing documentation..."
    }

    progress = st.progress(0)
    for i, (key, prompt) in enumerate(prompts.items()):
        with st.spinner(labels[key]):
            resp = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            results[key] = resp.content[0].text
        progress.progress((i + 1) / len(prompts))

    st.session_state.code_results = results
    st.session_state.analyzed_code = code_input
    progress.empty()
    st.success("✅ Analysis complete!")

# Display results
if "code_results" in st.session_state:
    st.markdown("---")
    r = st.session_state.code_results

    tab1, tab2, tab3, tab4 = st.tabs(["🏗️ Architecture", "⚠️ Improvements", "✨ Improved Code", "📝 README"])

    with tab1:
        st.markdown(r["architecture"])

    with tab2:
        st.markdown(r["improvements"])

    with tab3:
        clean_code = r["improved_code"].replace("```yaml","").replace("```hcl","").replace("```python","").replace("```","").strip()
        ext = "yaml" if "CloudFormation" in st.session_state.get("code_type","") else "tf"
        st.code(clean_code, language="yaml")
        st.download_button("📥 Download Improved Code", clean_code, f"improved.{ext}", use_container_width=True)

    with tab4:
        st.markdown(r["readme"])
        st.download_button("📥 Download README.md", r["readme"], "README.md", use_container_width=True)

    if st.button("🔄 Clear & Start Over"):
        st.session_state.pop("code_results", None)
        st.session_state.pop("analyzed_code", None)
        st.rerun()
