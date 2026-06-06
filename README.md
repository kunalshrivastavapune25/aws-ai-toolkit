# ☁️ Kunal's AWS AI Toolkit

AI-powered tools for AWS architects & DevOps engineers at Zensar.
**Powered entirely by Claude — no OpenAI, no LangChain, no CrewAI needed.**

## 🛠️ Tools Included

| Tool | What it does |
|---|---|
| 🏗️ Infra Builder | Upload architecture diagram → get Terraform + CloudFormation code |
| 📄 PDF Chat | Chat with your HLD/architecture PDFs (your 64-page backup doc!) |
| 🔧 Code Analyzer | Paste CF/Terraform/Boto3 → get explanation + improved code |
| ⚙️ CF Multi-Account | Generate files for all 28 accounts automatically |

## 🚀 Setup (5 minutes)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your API key
Create a `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```
Or enter it directly in the sidebar of each tool.

### 3. Run the app
```bash
streamlit run app.py
```

## 📁 Project Structure

```
aws_toolkit/
├── app.py                          # Homepage
├── requirements.txt                # Minimal dependencies
├── .env                            # Your API key (create this)
└── pages/
    ├── 01_🏗️_Infra_Builder.py      # Diagram → IaC code
    ├── 02_📄_PDF_Chat.py           # Chat with PDF docs
    ├── 03_🔧_Code_Analyzer.py      # Code review + improvements
    └── 04_⚙️_CF_MultiAccount.py   # 28-account file generator
```

## 💡 Why This is Simpler Than Your Previous Code

| Before | Now |
|---|---|
| OpenAI + Anthropic + Groq + DeepSeek | Claude only |
| LangChain + ChromaDB + FAISS | Direct Claude API |
| CrewAI agents | Simple Claude calls |
| LangGraph state machines | Straightforward Python |
| ~15 dependencies | 5 dependencies |

## ⚙️ CF Multi-Account Tool — Your 8-Hour Task in Seconds

1. Paste your kms.yaml, vault.yaml, ims.yaml templates
2. Use `{{ACCOUNT_ID}}`, `{{ACCOUNT_NAME}}`, `{{ORG_ID}}` as placeholders
3. Enter your 28 accounts in CSV format
4. Click Generate → Download ZIP with all files
