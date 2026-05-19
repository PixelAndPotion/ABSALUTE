# Absatively Bank: Digital Banking Onboarding Simulator

A Streamlit web application combining a full KYC customer onboarding flow with a Claude-powered banking assistant. Built to demonstrate digital banking product concepts for a graduate programme application.

## What it does

**Tab 1: Customer Onboarding**
A four-step digital account opening flow modelled on real FICA compliance requirements. Collects personal details, address, employment and income data, and document uploads. A risk engine scores each application across six weighted factors and produces an APPROVED, REFERRED, or DECLINED decision with a downloadable PDF decision letter.

**Tab 2: Absatively Assistant**
A Claude-powered chatbot grounded in South African banking context via a detailed system prompt covering products, FICA regulations, complaint handling procedures, and escalation rules. Maintains full conversation history per session and flags queries that require human escalation.

## Stack

- Python 3.10+
- Streamlit: web interface
- Anthropic Claude API: AI assistant
- fpdf2: PDF decision letter generation
- No database required: session state only

## Run it locally

```bash
pip install streamlit anthropic fpdf2
set ANTHROPIC_API_KEY=your_key_here        # Windows
export ANTHROPIC_API_KEY=your_key_here     # Mac / Linux
streamlit run app.py
```

Your browser opens automatically at http://localhost:8501

## File structure
absatively/
├── app.py                 Main Streamlit app and layout
├── onboarding.py          Four-step KYC onboarding flow
├── risk_engine.py         Risk scoring and approval engine
├── assistant.py           Claude-powered banking chatbot
├── report_generator.py    PDF decision letter generator
├── requirements.txt
└── README.md

## Risk scoring model

Six weighted factors scored 0 to 100:

| Factor | Max Score | Rationale |
|---|---|---|
| Income level | 35 | Zero income makes source of funds unverifiable |
| Employment stability | 20 | Unemployed applicants carry higher default risk |
| Residence duration | 15 | Short tenure increases address fraud likelihood |
| Document completeness | 40 | Missing docs are a direct FICA compliance failure |
| Nationality and account type | 15 | Non-SA nationals on business accounts need enhanced due diligence |
| Source of funds | 15 | Undeclared source of funds is an AML red flag |

Scores 0 to 35: APPROVED. 36 to 65: REFERRED. 66 and above: DECLINED.