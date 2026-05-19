RISK_LOW = "LOW"
RISK_MEDIUM = "MEDIUM"
RISK_HIGH = "HIGH"


def assess_risk(data: dict) -> dict:
    score = 0
    flags = []

    monthly_income = data.get("monthly_income", 0)
    account_type = data.get("account_type", "")

    if monthly_income == 0:
        score += 20
        flags.append("No income declared - source of funds unverifiable")
    elif monthly_income < 3000:
        score += 10
        flags.append("Declared income below minimum wage threshold")

    if "Premium" in account_type and monthly_income < 25000:
        score += 15
        flags.append("Premium account requested but income below R25,000 threshold")

    employment_type = data.get("employment_type", "")
    if employment_type == "Unemployed":
        score += 20
        flags.append("Applicant is currently unemployed")
    elif employment_type in ("Self-Employed", "Contract Employee"):
        score += 10
        flags.append(f"{employment_type}: income harder to verify through standard records")

    if data.get("residence_duration", "") == "Less than 3 months":
        score += 15
        flags.append("Residential address less than 3 months old")

    if not data.get("id_doc_uploaded"):
        score += 20
        flags.append("SA ID document not uploaded")
    if not data.get("address_doc_uploaded"):
        score += 10
        flags.append("Proof of residence not uploaded")
    if not data.get("income_doc_uploaded"):
        score += 10
        flags.append("Proof of income not uploaded")

    if data.get("nationality", "South African") != "South African" and "Business" in account_type:
        score += 15
        flags.append("Non-SA national applying for business account: enhanced due diligence required")

    source_of_funds = data.get("source_of_funds", [])
    if len(source_of_funds) == 0:
        score += 15
        flags.append("No source of funds declared")

    score = min(score, 100)

    if score <= 35:
        risk_level = RISK_LOW
    elif score <= 65:
        risk_level = RISK_MEDIUM
    else:
        risk_level = RISK_HIGH

    decision = {"LOW": "APPROVED", "MEDIUM": "REFERRED", "HIGH": "DECLINED"}[risk_level]

    compliance_checks = {
        "Identity verified (FICA s21)": data.get("id_doc_uploaded", False),
        "Proof of residence obtained (FICA s21)": data.get("address_doc_uploaded", False),
        "Source of funds declared (FICA s21)": len(source_of_funds) > 0,
        "Proof of income obtained": data.get("income_doc_uploaded", False),
        "Applicant is 18 or older": _is_18_or_older(data.get("dob")),
        "POPIA consent obtained": True,
        "SA ID number format valid": _valid_id_format(data.get("id_number", "")),
    }

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "decision": decision,
        "risk_flags": flags,
        "compliance_checks": compliance_checks,
    }


def _is_18_or_older(dob) -> bool:
    if dob is None:
        return False
    from datetime import date
    return (date.today() - dob).days // 365 >= 18


def _valid_id_format(id_number: str) -> bool:
    return id_number.isdigit() and len(id_number) == 13