import streamlit as st

st.set_page_config(
    page_title="Kunal's AWS AI Toolkit",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Syne', sans-serif; }

    .stApp { background: #0a0e1a; color: #e2e8f0; }

    .hero {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 3rem 2rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 30% 50%, rgba(56,189,248,0.05) 0%, transparent 50%),
                    radial-gradient(circle at 70% 50%, rgba(99,102,241,0.05) 0%, transparent 50%);
        pointer-events: none;
    }
    .hero h1 {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.5rem 0;
    }
    .hero p { color: #94a3b8; font-size: 1.1rem; margin: 0; }

    .tool-card {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s;
    }
    .tool-card:hover { border-color: #38bdf8; }
    .tool-card h3 { color: #38bdf8; font-size: 1.1rem; margin: 0 0 0.5rem 0; }
    .tool-card p { color: #64748b; font-size: 0.9rem; margin: 0; }

    .badge {
        display: inline-block;
        background: #1e293b;
        color: #38bdf8;
        border: 1px solid #334155;
        border-radius: 20px;
        padding: 0.2rem 0.8rem;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        margin: 0.2rem;
    }
    .stat { text-align: center; padding: 1.5rem; background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; }
    .stat .num { font-size: 2rem; font-weight: 800; color: #38bdf8; }
    .stat .lbl { font-size: 0.8rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.1em; }
</style>
""", unsafe_allow_html=True)

# Hero
st.markdown("""
<div class="hero">
    <h1>☁️ Kunal's AWS AI Toolkit</h1>
    <p>AI-powered tools for AWS architects & DevOps engineers · Powered by Claude</p>
</div>
""", unsafe_allow_html=True)

# Stats
c1, c2, c3, c4 = st.columns(4)
for col, (num, lbl) in zip([c1,c2,c3,c4], [("18+","Years Exp"), ("4","AI Tools"), ("Claude","Powered"), ("AWS","Focused")]):
    with col:
        st.markdown(f'<div class="stat"><div class="num">{num}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown("### 🧰 Available Tools")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="tool-card">
        <h3>🏗️ 1 · Infra Builder</h3>
        <p>Upload an architecture diagram → get Terraform & CloudFormation code instantly</p>
        <span class="badge">Vision AI</span><span class="badge">CloudFormation</span><span class="badge">Terraform</span>
    </div>
    <div class="tool-card">
        <h3>📄 2 · PDF Chat (RAG)</h3>
        <p>Upload your HLD/architecture PDFs and ask questions in plain English</p>
        <span class="badge">RAG</span><span class="badge">Vector Search</span><span class="badge">HLD Docs</span>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="tool-card">
        <h3>🔧 3 · Code Analyzer</h3>
        <p>Paste CloudFormation/Terraform/Boto3 code → get architecture explanation + improvements</p>
        <span class="badge">Code Review</span><span class="badge">Best Practices</span><span class="badge">IAC</span>
    </div>
    <div class="tool-card">
        <h3>⚙️ 4 · CF Multi-Account Generator</h3>
        <p>Generate CloudFormation files for all 28 accounts automatically from a template</p>
        <span class="badge">Automation</span><span class="badge">28 Accounts</span><span class="badge">YAML/JSON</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#334155; font-size:0.85rem;">
    👈 Navigate using the sidebar · All tools use Claude AI · No OpenAI required
</div>
""", unsafe_allow_html=True)
