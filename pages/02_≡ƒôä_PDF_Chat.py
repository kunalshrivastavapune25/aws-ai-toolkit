import streamlit as st
import anthropic
import base64
import os
import fitz  # PyMuPDF
import tempfile
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="PDF Chat", page_icon="📄", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400&family=Syne:wght@400;700;800&display=swap');
    .stApp { background: #0a0e1a; color: #e2e8f0; font-family: 'Syne', sans-serif; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .stButton>button { background: #1e40af; color: white; border: none; border-radius: 8px; font-weight: 700; }
    .stChatMessage { background: #0f172a !important; border: 1px solid #1e293b; border-radius: 8px; }
    .stChatInputContainer { background: #0f172a !important; border-color: #334155 !important; }
</style>
""", unsafe_allow_html=True)

st.title("📄 PDF Chat")
st.caption("Upload your HLD, architecture docs, or any PDF and ask questions in plain English")

# API Key
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    api_key = st.sidebar.text_input("🔑 Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.warning("Enter your Anthropic API key in the sidebar.")
        st.stop()

client = anthropic.Anthropic(api_key=api_key)

# Session state
if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = None
if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar upload
with st.sidebar:
    st.header("📤 Upload PDF")
    uploaded_pdf = st.file_uploader("Choose a PDF", type=["pdf"])

    if uploaded_pdf:
        if uploaded_pdf.name != st.session_state.pdf_name:
            with st.spinner("Extracting text from PDF..."):
                # Save to temp file and extract
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
                    f.write(uploaded_pdf.getvalue())
                    tmp_path = f.name

                doc = fitz.open(tmp_path)
                text_parts = []
                for page_num, page in enumerate(doc, 1):
                    text = page.get_text("text").strip()
                    if text:
                        text_parts.append(f"[Page {page_num}]\n{text}")
                doc.close()
                os.unlink(tmp_path)

                full_text = "\n\n".join(text_parts)
                st.session_state.pdf_text = full_text
                st.session_state.pdf_name = uploaded_pdf.name
                st.session_state.messages = []  # Reset chat for new doc

            st.success(f"✅ Loaded: {uploaded_pdf.name}")
            st.caption(f"~{len(full_text):,} characters extracted")

    if st.session_state.pdf_name:
        st.markdown("---")
        st.markdown(f"**Active doc:** {st.session_state.pdf_name}")
        if st.button("🗑️ Clear Document"):
            st.session_state.pdf_text = None
            st.session_state.pdf_name = None
            st.session_state.messages = []
            st.rerun()

    st.markdown("---")
    st.markdown("**💡 Try asking:**")
    st.markdown("""
- Summarize this document
- What AWS services are used?
- Explain the backup architecture
- What is the RPO and RTO?
- List all components and their purpose
    """)

# Main chat area
if not st.session_state.pdf_text:
    st.info("👈 Upload a PDF from the sidebar to start chatting with it.")
    st.markdown("""
    **Perfect for your use case:**
    - 📋 64-page AWS Backup HLD → ask specific questions
    - 🏗️ CloudFormation templates → explain architecture
    - 📖 AWS documentation → quick answers
    """)
else:
    st.success(f"📄 **{st.session_state.pdf_name}** is loaded and ready!")

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input("Ask anything about the document..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Reading document..."):
                # Build context - truncate if too large (Claude handles ~200k tokens)
                doc_context = st.session_state.pdf_text[:150000]  # safe limit

                # Build conversation history for multi-turn
                history = []
                for m in st.session_state.messages[:-1]:  # exclude current
                    history.append({"role": m["role"], "content": m["content"]})

                # Add current question with document context
                history.append({
                    "role": "user",
                    "content": f"""You are an expert AWS Solutions Architect analyzing a document.

DOCUMENT CONTENT:
{doc_context}

QUESTION: {prompt}

Answer based only on the document content. Be clear, structured, and specific.
If the answer isn't in the document, say so clearly."""
                })

                resp = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=2000,
                    messages=history
                )
                answer = resp.content[0].text
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})

    # Quick action buttons
    if st.session_state.pdf_text:
        st.markdown("---")
        st.markdown("**⚡ Quick Actions:**")
        qcol1, qcol2, qcol3, qcol4 = st.columns(4)

        quick_actions = [
            ("📋 Summarize", "Give me a concise summary of this document in bullet points"),
            ("🔧 AWS Services", "List all AWS services mentioned and their purpose"),
            ("⚠️ Risks & Gaps", "Identify any risks, gaps, or missing components in this architecture"),
            ("📊 Key Metrics", "Extract any RPO, RTO, SLA, or performance metrics mentioned")
        ]

        for col, (label, action) in zip([qcol1, qcol2, qcol3, qcol4], quick_actions):
            with col:
                if st.button(label, use_container_width=True):
                    st.session_state.messages.append({"role": "user", "content": action})
                    st.rerun()
