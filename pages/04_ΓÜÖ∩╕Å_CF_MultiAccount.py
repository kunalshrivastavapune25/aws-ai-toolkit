import streamlit as st
import anthropic
import os
import io
import zipfile
import json
import yaml
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="CF Multi-Account Generator", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');
    .stApp { background: #0a0e1a; color: #e2e8f0; font-family: 'Syne', sans-serif; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .stButton>button { background: #1e40af; color: white; border: none; border-radius: 8px; font-weight: 700; }
    .stDownloadButton>button { background: #065f46; color: white; border: none; border-radius: 8px; font-weight: 700; }
    pre, code { font-family: 'JetBrains Mono', monospace !important; background: #0f172a !important; }
    .stTextArea textarea { background: #0f172a !important; color: #e2e8f0 !important; font-family: 'JetBrains Mono', monospace; }
    .stDataFrame { background: #0f172a !important; }
    .highlight { background: #1e293b; border-left: 3px solid #38bdf8; padding: 1rem; border-radius: 0 8px 8px 0; margin: 0.5rem 0; }
    .success-badge { background: #065f46; color: #6ee7b7; padding: 0.2rem 0.8rem; border-radius: 20px; font-size: 0.8rem; }
</style>
""", unsafe_allow_html=True)

st.title("⚙️ CF Multi-Account Generator")
st.caption("Automate CloudFormation file generation for multiple AWS accounts — what used to take 8 hours now takes seconds")

st.markdown("""
<div class="highlight">
    💡 <strong>Your use case:</strong> Generate kms.yaml, vault.yaml, ims.yaml + param.json for each of your 28 accounts by 
    just changing AccountID, AccountName, and OrgID per account.
</div>
""", unsafe_allow_html=True)

# API Key
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    api_key = st.sidebar.text_input("🔑 Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.warning("Enter your Anthropic API key in the sidebar.")
        st.stop()

client = anthropic.Anthropic(api_key=api_key)

st.markdown("---")

# ─── Step 1: Template Input ───
st.header("Step 1 · Paste Your Templates")
st.caption("Paste your existing CloudFormation templates. Use {{ACCOUNT_ID}}, {{ACCOUNT_NAME}}, {{ORG_ID}} as placeholders for values that change per account.")

col1, col2 = st.columns(2)

with col1:
    kms_template = st.text_area(
        "kms.yaml template",
        height=200,
        placeholder="""AWSTemplateFormatVersion: '2010-09-09'
Description: KMS Key for account {{ACCOUNT_NAME}}
Parameters:
  AccountId:
    Default: {{ACCOUNT_ID}}
  OrgId:
    Default: {{ORG_ID}}
Resources:
  KMSKey:
    Type: AWS::KMS::Key
    ...""",
        help="Use {{ACCOUNT_ID}}, {{ACCOUNT_NAME}}, {{ORG_ID}} as placeholders"
    )

    vault_template = st.text_area(
        "vault.yaml template",
        height=200,
        placeholder="""AWSTemplateFormatVersion: '2010-09-09'
Description: Backup Vault for {{ACCOUNT_NAME}}
Resources:
  BackupVault:
    Type: AWS::Backup::BackupVault
    Properties:
      BackupVaultName: !Sub 'vault-{{ACCOUNT_NAME}}'
      ..."""
    )

with col2:
    ims_template = st.text_area(
        "ims.yaml template",
        height=200,
        placeholder="""AWSTemplateFormatVersion: '2010-09-09'
Description: IMS config for {{ACCOUNT_NAME}} ({{ACCOUNT_ID}})
Resources:
  ..."""
    )

    param_template = st.text_area(
        "param.json template",
        height=200,
        placeholder="""[
  {"ParameterKey": "AccountId", "ParameterValue": "{{ACCOUNT_ID}}"},
  {"ParameterKey": "AccountName", "ParameterValue": "{{ACCOUNT_NAME}}"},
  {"ParameterKey": "OrgId", "ParameterValue": "{{ORG_ID}}"}
]"""
    )

st.markdown("---")

# ─── Step 2: Account List ───
st.header("Step 2 · Enter Account Details")
st.caption("Add all your accounts. Each row = one account.")

# Default example accounts
default_accounts = """AccountID,AccountName,OrgID
123456789001,prod-account-01,o-abc123def456
123456789002,prod-account-02,o-abc123def456
123456789003,dev-account-01,o-abc123def456"""

accounts_csv = st.text_area(
    "Account list (CSV format)",
    value=default_accounts,
    height=200,
    help="Format: AccountID, AccountName, OrgID — one account per line"
)

# Parse accounts
accounts = []
try:
    lines = [l.strip() for l in accounts_csv.strip().split("\n") if l.strip()]
    headers = [h.strip() for h in lines[0].split(",")]
    for line in lines[1:]:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 3:
            accounts.append({
                "account_id": parts[0],
                "account_name": parts[1],
                "org_id": parts[2]
            })
    if accounts:
        st.success(f"✅ {len(accounts)} accounts loaded")
        with st.expander("Preview accounts"):
            st.dataframe(accounts, use_container_width=True)
except Exception as e:
    st.error(f"CSV parse error: {e}")

st.markdown("---")

# ─── Step 3: Generate ───
st.header("Step 3 · Generate Files")

use_ai = st.checkbox(
    "🤖 Use Claude AI to intelligently fill templates (recommended if templates have complex logic)",
    value=False,
    help="If unchecked, uses simple string replacement — faster for straightforward templates"
)

def simple_replace(template, account):
    """Simple placeholder replacement"""
    return (template
        .replace("{{ACCOUNT_ID}}", account["account_id"])
        .replace("{{ACCOUNT_NAME}}", account["account_name"])
        .replace("{{ORG_ID}}", account["org_id"])
    )

def ai_fill_template(template, account, template_name):
    """Use Claude to intelligently fill template"""
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": f"""Fill in this CloudFormation template for the following account.
Replace all placeholders with actual values. Return ONLY the filled template, no explanations.

Account Details:
- AccountID: {account['account_id']}
- AccountName: {account['account_name']}
- OrgID: {account['org_id']}

Template ({template_name}):
{template}"""}]
    )
    return resp.content[0].text.replace("```yaml","").replace("```json","").replace("```","").strip()

if st.button("🚀 Generate All Files", type="primary", use_container_width=True,
             disabled=not (accounts and any([kms_template, vault_template, ims_template, param_template]))):

    templates = {
        "kms.yaml": kms_template,
        "vault.yaml": vault_template,
        "ims.yaml": ims_template,
        "param.json": param_template
    }
    # Remove empty templates
    templates = {k: v for k, v in templates.items() if v.strip()}

    if not templates:
        st.error("Please paste at least one template.")
        st.stop()

    progress = st.progress(0)
    status = st.empty()

    generated = {}
    total = len(accounts) * len(templates)
    done = 0

    for account in accounts:
        account_files = {}
        for fname, template in templates.items():
            status.text(f"Generating {fname} for {account['account_name']}...")
            if use_ai:
                content = ai_fill_template(template, account, fname)
            else:
                content = simple_replace(template, account)
            account_files[fname] = content
            done += 1
            progress.progress(done / total)
        generated[account["account_name"]] = account_files

    st.session_state.generated = generated
    st.session_state.accounts_used = accounts
    progress.empty()
    status.empty()
    st.success(f"✅ Generated {len(accounts)} account folders × {len(templates)} files = **{total} files total**")

# ─── Results ───
if "generated" in st.session_state:
    st.markdown("---")
    st.header("📁 Generated Files")

    gen = st.session_state.generated

    # Preview
    preview_account = st.selectbox("Preview account:", list(gen.keys()))
    if preview_account:
        files = gen[preview_account]
        tabs = st.tabs(list(files.keys()))
        for tab, (fname, content) in zip(tabs, files.items()):
            with tab:
                lang = "yaml" if fname.endswith(".yaml") else "json"
                st.code(content, language=lang)

    st.markdown("---")

    # Download as ZIP
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for account_name, files in gen.items():
            for fname, content in files.items():
                zf.writestr(f"{account_name}/{fname}", content)
    zip_buffer.seek(0)

    st.download_button(
        "📦 Download All Files (ZIP)",
        zip_buffer.getvalue(),
        "cloudformation_accounts.zip",
        "application/zip",
        use_container_width=True
    )

    st.caption(f"ZIP contains {len(gen)} folders, each with kms.yaml, vault.yaml, ims.yaml, param.json")

    if st.button("🔄 Start Over"):
        st.session_state.pop("generated", None)
        st.session_state.pop("accounts_used", None)
        st.rerun()
