import streamlit as st
import time
from datetime import datetime, date
from risk_engine import assess_risk, RISK_LOW, RISK_MEDIUM, RISK_HIGH
from report_generator import generate_report

SA_PROVINCES = [
    "Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape",
    "Limpopo", "Mpumalanga", "North West", "Free State", "Northern Cape"
]

EMPLOYMENT_TYPES = [
    "Permanently Employed",
    "Contract Employee",
    "Self-Employed",
    "Business Owner",
    "Student",
    "Unemployed",
    "Retired",
]

ACCOUNT_TYPES = [
    "Everyday Transactional Account",
    "Savings Account",
    "Student Account",
    "Premium Private Banking Account",
    "Business Account",
]


def run_onboarding():
    if "onboarding_step" not in st.session_state:
        st.session_state.onboarding_step = 1
        st.session_state.applicant_data = {}
        st.session_state.decision_made = False

    _render_progress_bar(st.session_state.onboarding_step)

    if st.session_state.decision_made:
        _render_decision()
        return

    if st.session_state.onboarding_step == 1:
        _step_personal_details()
    elif st.session_state.onboarding_step == 2:
        _step_address_contact()
    elif st.session_state.onboarding_step == 3:
        _step_employment_income()
    elif st.session_state.onboarding_step == 4:
        _step_documents_review()


def _render_progress_bar(current_step: int):
    steps = [
        "Personal Details",
        "Address & Contact",
        "Employment & Income",
        "Documents & Review"
    ]

    cols = st.columns(len(steps))
    for i, (col, label) in enumerate(zip(cols, steps)):
        step_num = i + 1
        with col:
            if step_num < current_step:
                st.markdown(f'<p class="step-done">✓ {label}</p>', unsafe_allow_html=True)
            elif step_num == current_step:
                st.markdown(f'<p class="step-active">● {label}</p>', unsafe_allow_html=True)
            else:
                st.markdown(f'<p class="step-pending">○ {label}</p>', unsafe_allow_html=True)

    st.markdown("<hr style='border-color: #E2E8F0; margin: 8px 0 24px 0'>", unsafe_allow_html=True)


def _step_personal_details():
    st.markdown('<p class="section-heading">Personal Details</p>', unsafe_allow_html=True)
    st.markdown(
        "We need to verify your identity in line with FICA requirements. "
        "Your information is encrypted and processed securely.")
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        first_name = st.text_input("First Name", placeholder="e.g. Thabo")
        id_number = st.text_input("SA ID Number", placeholder="13-digit SA ID number", max_chars=13)
        gender = st.selectbox("Gender", ["Select", "Male", "Female", "Non-binary", "Prefer not to say"])

    with col2:
        last_name = st.text_input("Last Name", placeholder="e.g. Nkosi")
        nationality = st.selectbox(
            "Nationality",
            ["South African", "Zimbabwean", "Mozambican", "Zambian",
             "Lesotho", "Swazi", "Namibian", "Other"])
        account_type = st.selectbox("Account Type", ACCOUNT_TYPES)

    if st.button("Continue to Address Details"):
        errors = []

        if not first_name.strip():
            errors.append("First name is required.")
        if not last_name.strip():
            errors.append("Last name is required.")
        if gender == "Select":
            errors.append("Please select a gender.")

        id_valid, id_error, dob = _validate_sa_id(id_number)
        if not id_valid:
            errors.append(id_error)

        if errors:
            for e in errors:
                st.error(e)
        else:
            st.session_state.applicant_data.update({
                "first_name": first_name.strip(),
                "last_name": last_name.strip(),
                "id_number": id_number,
                "gender": gender,
                "nationality": nationality,
                "account_type": account_type,
                "dob": dob,
            })
            st.session_state.onboarding_step = 2
            st.rerun()


def _validate_sa_id(id_number: str):
    if not id_number.isdigit() or len(id_number) != 13:
        return False, "ID number must be exactly 13 digits.", None

    try:
        year = int(id_number[0:2])
        month = int(id_number[2:4])
        day = int(id_number[4:6])

        full_year = 2000 + year if year <= 24 else 1900 + year
        dob = date(full_year, month, day)
        age = (date.today() - dob).days // 365

        if age < 18:
            return False, "Applicant must be at least 18 years old.", None

        return True, "", dob

    except ValueError:
        return False, "ID number contains an invalid date.", None


def _step_address_contact():
    st.markdown('<p class="section-heading">Address & Contact Details</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        street_address = st.text_input("Street Address", placeholder="e.g. 123 Main Street")
        city = st.text_input("City / Town", placeholder="e.g. Johannesburg")
        province = st.selectbox("Province", SA_PROVINCES)

    with col2:
        postal_code = st.text_input("Postal Code", placeholder="e.g. 2000", max_chars=4)
        phone = st.text_input("Mobile Number", placeholder="e.g. 0821234567")
        email = st.text_input("Email Address", placeholder="e.g. thabo@email.com")

    residence_duration = st.selectbox(
        "How long have you lived at this address?",
        ["Less than 3 months", "3 to 12 months", "1 to 3 years", "More than 3 years"])

    col_back, col_next = st.columns([1, 5])

    with col_back:
        if st.button("Back"):
            st.session_state.onboarding_step = 1
            st.rerun()

    with col_next:
        if st.button("Continue to Employment Details"):
            errors = []

            if not street_address.strip():
                errors.append("Street address is required.")
            if not city.strip():
                errors.append("City is required.")
            if not postal_code.isdigit() or len(postal_code) != 4:
                errors.append("Postal code must be 4 digits.")
            if not phone.isdigit() or len(phone) != 10:
                errors.append("Mobile number must be 10 digits.")
            if "@" not in email or "." not in email:
                errors.append("Please enter a valid email address.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state.applicant_data.update({
                    "street_address": street_address.strip(),
                    "city": city.strip(),
                    "province": province,
                    "postal_code": postal_code,
                    "phone": phone,
                    "email": email,
                    "residence_duration": residence_duration,
                })
                st.session_state.onboarding_step = 3
                st.rerun()


def _step_employment_income():
    st.markdown('<p class="section-heading">Employment & Income</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        employment_type = st.selectbox("Employment Status", EMPLOYMENT_TYPES)
        employer_name = st.text_input("Employer / Business Name", placeholder="Leave blank if not applicable")
        monthly_income = st.number_input("Monthly Income (ZAR)", min_value=0, max_value=10000000, step=500, value=0)

    with col2:
        industry = st.selectbox(
            "Industry",
            ["Finance & Banking", "Technology", "Healthcare", "Education", "Retail",
             "Construction", "Government", "Mining & Resources", "Agriculture", "Other", "Not Employed"])
        years_employed = st.selectbox(
            "Years at Current Employer",
            ["Less than 1 year", "1 to 3 years", "3 to 5 years", "More than 5 years", "Not Applicable"])
        existing_account = st.radio("Do you currently have an account with us?", ["No", "Yes"])

    source_of_funds = st.multiselect(
        "Source of Funds (select all that apply)",
        ["Salary / Wages", "Business Income", "Investments", "Rental Income",
         "Pension / Retirement Fund", "Family Support", "Student Loan / NSFAS", "Other"])

    col_back, col_next = st.columns([1, 5])

    with col_back:
        if st.button("Back"):
            st.session_state.onboarding_step = 2
            st.rerun()

    with col_next:
        if st.button("Continue to Document Upload"):
            if not source_of_funds:
                st.error("Please select at least one source of funds.")
            else:
                st.session_state.applicant_data.update({
                    "employment_type": employment_type,
                    "employer_name": employer_name.strip(),
                    "monthly_income": monthly_income,
                    "industry": industry,
                    "years_employed": years_employed,
                    "existing_account": existing_account,
                    "source_of_funds": source_of_funds,
                })
                st.session_state.onboarding_step = 4
                st.rerun()


def _step_documents_review():
    st.markdown('<p class="section-heading">Document Upload & Verification</p>', unsafe_allow_html=True)
    st.markdown("Upload the required documents. Accepted formats: PDF, JPG, PNG.")
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Required Documents**")
        id_doc = st.file_uploader("SA ID Document / Passport", type=["pdf", "jpg", "jpeg", "png"])
        proof_income = st.file_uploader("Proof of Income (payslip or bank statement)", type=["pdf", "jpg", "jpeg", "png"])

    with col2:
        st.markdown("**Supporting Documents**")
        proof_address = st.file_uploader("Proof of Residence (utility bill or lease agreement)", type=["pdf", "jpg", "jpeg", "png"])
        st.file_uploader("Additional Documents (optional)", type=["pdf", "jpg", "jpeg", "png"])

    declaration = st.checkbox(
        "I confirm that all information provided is true and accurate. "
        "I consent to Absatively Bank processing my personal information "
        "for KYC and compliance purposes in terms of POPIA and FICA.")

    col_back, col_submit = st.columns([1, 5])

    with col_back:
        if st.button("Back"):
            st.session_state.onboarding_step = 3
            st.rerun()

    with col_submit:
        if st.button("Submit Application"):
            if not declaration:
                st.error("You must accept the declaration to submit your application.")
                return

            progress = st.progress(0)
            status = st.empty()

            stages = [
                (20, "Verifying identity against Home Affairs..."),
                (40, "Running credit bureau check..."),
                (60, "Screening against sanctions and PEP lists..."),
                (80, "Assessing source of funds..."),
                (100, "Finalising risk assessment..."),
            ]

            for pct, message in stages:
                status.markdown(f"*{message}*")
                progress.progress(pct)
                time.sleep(0.8)

            status.empty()
            progress.empty()

            st.session_state.applicant_data.update({
                "id_doc_uploaded": id_doc is not None,
                "income_doc_uploaded": proof_income is not None,
                "address_doc_uploaded": proof_address is not None,
                "submission_timestamp": datetime.now().isoformat(),
            })

            st.session_state.decision_made = True
            st.rerun()


def _render_decision():
    data = st.session_state.applicant_data
    result = assess_risk(data)

    applicant_name = f"{data.get('first_name', '')} {data.get('last_name', '')}"

    if result["decision"] == "APPROVED":
        st.success(f"Application Approved: {applicant_name}")
        decision_color = "#2E7D32"
    elif result["decision"] == "REFERRED":
        st.warning(f"Application Referred for Manual Review: {applicant_name}")
        decision_color = "#F57F17"
    else:
        st.error(f"Application Declined: {applicant_name}")
        decision_color = "#C62828"

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("**Application Summary**")

        for label, value in [
            ("Applicant", applicant_name),
            ("ID Number", data.get("id_number", "")),
            ("Account Type", data.get("account_type", "")),
            ("Submitted", data.get("submission_timestamp", "")[:19]),
        ]:
            st.markdown(
                f"<div style='display:flex; justify-content:space-between; padding: 8px 0; border-bottom: 1px solid #E2E8F0;'>"
                f"<span style='color:#64748B; font-size:13px'>{label}</span>"
                f"<span style='font-size:13px; font-weight:500'>{value}</span>"
                f"</div>",
                unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**KYC Compliance Checklist**")

        for check_name, passed in result["compliance_checks"].items():
            icon = "✓" if passed else "✗"
            color = "#2E7D32" if passed else "#C62828"
            st.markdown(
                f"<div style='padding: 6px 0;'>"
                f"<span style='color:{color}; font-weight:600'>{icon}</span>"
                f"&nbsp; <span style='font-size:13px'>{check_name}</span>"
                f"</div>",
                unsafe_allow_html=True)

    with col2:
        st.markdown("**Risk Assessment**")

        badge_class = {RISK_LOW: "badge-low", RISK_MEDIUM: "badge-medium", RISK_HIGH: "badge-high"}.get(result["risk_level"], "badge-medium")

        st.markdown(
            f"<div style='text-align:center; padding: 24px; background:white; border-radius:8px; border:1px solid #E2E8F0'>"
            f"<div style='font-size:48px; font-weight:700; color:{decision_color}'>{result['risk_score']}</div>"
            f"<div style='color:#64748B; font-size:12px; margin-bottom:12px'>Risk Score (0 = lowest risk)</div>"
            f"<span class='{badge_class}'>{result['risk_level']} RISK</span>"
            f"</div>",
            unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Risk Factors Identified**")

        if result["risk_flags"]:
            for flag in result["risk_flags"]:
                st.markdown(f"<div style='padding: 6px 0; font-size:13px; color:#C62828'>▲ {flag}</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='color:#2E7D32; font-size:13px'>No significant risk factors identified.</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Download Decision Letter"):
            pdf_bytes = generate_report(data, result)
            st.download_button(
                label="Save as PDF",
                data=pdf_bytes,
                file_name=f"Absatively_Decision_{data.get('id_number', '')}.pdf",
                mime="application/pdf"
            )

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("Start New Application"):
        for key in ["onboarding_step", "applicant_data", "decision_made"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()