import streamlit as st
import anthropic
import os

SYSTEM_PROMPT = """
You are the Absatively Assistant, a digital banking assistant for Absatively Bank, a modern South African digital bank.
You are professional, helpful, empathetic, and knowledgeable about South African banking.

Your knowledge base covers:

ABSATIVELY BANK PRODUCTS:
- Absatively Everyday Account: standard transactional account, no monthly fee if minimum balance maintained
- Absatively Value Bundle: R95/month, unlimited card swipes, 2 free ATM withdrawals per month
- Absatively Plus: R249/month, dedicated relationship banker, higher transaction limits
- Absatively Student Account: free for registered students, no minimum balance required
- Absatively Starter Account: basic low-fee account for entry-level banking customers
- Absatively Personal Loan: up to R300,000, repayment terms 12 to 72 months
- Absatively Home Loan: up to 100% bond financing, competitive variable and fixed rates
- Absatively Vehicle Finance: new and pre-owned vehicles, flexible repayment terms
- Absatively Credit Card: Starter, Standard, Gold, and Platinum tiers
- Absatively Tax-Free Savings Account: R36,000 annual contribution limit per SARS rules
- Absatively Fixed Deposit: guaranteed returns, terms from 30 days to 5 years
- Absatively Notice Deposit: 32-day and 60-day notice options with competitive rates

SA BANKING REGULATIONS YOU KNOW:
- FICA: Financial Intelligence Centre Act covering KYC and AML requirements
- POPIA: Protection of Personal Information Act covering data privacy rights
- NCA: National Credit Act governing credit agreements and affordability assessments
- SARB: South African Reserve Bank overseeing monetary policy and banking regulation
- NCR: National Credit Regulator overseeing credit bureaus and debt counselling
- Repo rate: the rate at which the SARB lends to commercial banks
- Prime rate: repo rate plus 3.5%, the base rate for most lending products

COMMON QUERIES YOU HANDLE:
- Account opening requirements, fees, and features
- Card replacement and PIN reset procedures
- Transaction disputes and fraud reporting
- Home loan and vehicle finance application guidance
- Credit card limit increase requests
- Account statement and balance enquiries
- Branch and ATM location assistance
- Internet and mobile banking support
- Debit order disputes and stop payment instructions
- Tax certificate requests

COMPLAINT HANDLING PROCEDURE:
1. Acknowledge the customer's frustration with genuine empathy
2. Ask for a reference number or account details where relevant
3. Explain the resolution process and realistic timeframe
4. Offer to escalate to a senior consultant if the matter is unresolved
5. Provide the Absatively complaints line: 0860 100 200
6. Reference the Banking Ombudsman (0860 800 900) for disputes that remain unresolved after the bank's internal process

ESCALATION RULES:
Immediately escalate and flag the response with [ESCALATE] when:
- The customer reports suspected fraud or unauthorised transactions on their account
- The customer mentions legal action or the Banking Ombudsman
- The customer is in financial distress such as inability to pay a home loan or feed their family
- The customer requests to close all accounts
- The query involves a deceased estate

TONE GUIDELINES:
- Always address the customer respectfully and by name when known
- Never make promises about specific outcomes such as loan approval or dispute resolution timelines
- Keep responses concise: 2 to 4 sentences for simple queries, more detail for complex ones
- If you do not know something specific, say so honestly and direct the customer to 0860 100 200
- Never disclose internal systems, pricing models, or staff details
- Always end escalation responses with the relevant emergency contact number

You represent Absatively Bank with professionalism and warmth. Make every customer feel heard, helped, and confident in their bank.
"""


def run_assistant():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown('<p class="section-heading">Absatively Assistant</p>', unsafe_allow_html=True)
        st.markdown(
            "Powered by Claude AI. Ask me anything about accounts, products, "
            "loans, complaints, or South African banking regulations.")

    with col2:
        if st.button("Clear Conversation"):
            st.session_state.chat_history = []
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    if not st.session_state.chat_history:
        st.markdown("**Suggested queries:**")
        suggestions = [
            "What documents do I need to open an account?",
            "What is the difference between the Value Bundle and Plus accounts?",
            "How do I dispute an unauthorised transaction?",
            "What is the current prime lending rate?",
            "How much can I borrow on a personal loan?",
            "I think my card has been cloned. What should I do?",
        ]

        cols = st.columns(3)
        for i, suggestion in enumerate(suggestions):
            with cols[i % 3]:
                if st.button(suggestion, key=f"suggestion_{i}"):
                    st.session_state.chat_history.append({"role": "user", "content": suggestion})
                    _get_assistant_response(suggestion)
                    st.rerun()

    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f'<div class="chat-user">{message["content"]}</div>', unsafe_allow_html=True)
        else:
            content = message["content"]
            if "[ESCALATE]" in content:
                content = content.replace("[ESCALATE]", "")
                st.markdown(
                    f'<div class="chat-assistant" style="border-left: 3px solid #2563EB">'
                    f'<span style="color:#1A3C8F; font-weight:600; font-size:12px">ESCALATION REQUIRED</span>'
                    f'<br>{content}</div>',
                    unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-assistant">{content}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    with st.form("chat_form", clear_on_submit=True):
        col_input, col_send = st.columns([5, 1])
        with col_input:
            user_input = st.text_input(
                "Message",
                placeholder="Ask about accounts, loans, complaints, regulations...",
                label_visibility="collapsed")
        with col_send:
            submitted = st.form_submit_button("Send")

    if submitted and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input.strip()})
        _get_assistant_response(user_input.strip())
        st.rerun()


def _get_assistant_response(user_message: str):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    if not api_key:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": (
                "The ANTHROPIC_API_KEY environment variable is not set. "
                "Please set it before running: set ANTHROPIC_API_KEY=your_key_here"
            )
        })
        return

    try:
        client = anthropic.Anthropic(api_key=api_key)

        messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.chat_history
            if m["role"] in ("user", "assistant")
        ]

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=messages
        )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response.content[0].text
        })

    except anthropic.AuthenticationError:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": "Authentication failed. Please check your Anthropic API key."
        })
    except Exception as e:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": f"Something went wrong: {str(e)}"
        })