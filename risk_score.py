
import re
from model import model


# RISK SEVERITY MAPPING
SEVERITY_MAPPING = {
    "Privacy Risk": "High",
    "Payment Risk": "Medium",
    "Cancellation Risk": "High",
    "Liability Risk": "Medium",
    "Account Termination Risk": "High",
    "Data Security Risk": "High",
    "Data Sharing Risk": "High",
    "Location Tracking Risk": "Medium",
    "Data Retention Risk": "Medium",
    "Policy Change Risk": "Medium",
    "Advertising Risk": "Low",
    "Arbitration Risk": "High"
}


# RECOMMENDATIONS
RECOMMENDATIONS = {
    "Privacy Risk": "Review how personal information is collected and used.",
    "Payment Risk": "Check payment terms and recurring charges.",
    "Cancellation Risk": "Review cancellation and refund conditions.",
    "Liability Risk": "Check the company's limits of responsibility.",
    "Account Termination Risk": "Review account suspension and termination conditions.",
    "Data Security Risk": "Check how personal information is protected.",
    "Data Sharing Risk": "Review third-party data-sharing conditions.",
    "Location Tracking Risk": "Review location tracking permissions.",
    "Data Retention Risk": "Check how long personal data is stored.",
    "Policy Change Risk": "Check how policy changes are communicated.",
    "Advertising Risk": "Review marketing and advertising permissions.",
    "Arbitration Risk": "Review dispute resolution conditions."
}


# IGNORE COMMON HEADINGS AND REPORT TEXT
IGNORE_PHRASES = [
    "riskradder",
    "introduction",
    "conclusion",
    "recommendations",
    "sample risk analysis report",
    "risk analysis",
    "risk findings",
    "sample findings",
    "risk score",
    "risk level",
    "report status",
    "report actions",
    "medium risk",
    "high risk",
    "low risk"
]


# ANALYZE ONE CLAUSE
def analyze_clause(clause):

    category = str(model.predict([clause])[0]).strip()

    if category not in SEVERITY_MAPPING:
        return None

    severity = SEVERITY_MAPPING[category]

    recommendation = RECOMMENDATIONS[category]

    return category, severity, recommendation


# ANALYZE COMPLETE DOCUMENT
def analyze_risks(text):

    risks = []

    if not text or not text.strip():
        return risks

    sentences = re.split(
        r'(?<=[.!?])\s+|\n+',
        text
    )

    seen_clauses = set()

    for sentence in sentences:

        sentence = sentence.strip()

        if len(sentence) < 25:
            continue

        normalized = re.sub(
            r'\s+',
            ' ',
            sentence.lower()
        ).strip()

        # Ignore repeated sentences
        if normalized in seen_clauses:
            continue

        seen_clauses.add(normalized)

        # Ignore ordinary report headings
        if any(
            phrase in normalized
            for phrase in IGNORE_PHRASES
        ):
            continue

        # Ignore sentences without meaningful text
        if not re.search(r'[a-zA-Z]{3,}', sentence):
            continue

        result = analyze_clause(sentence)

        # Only accept recognized risk categories
        if result is None:
            continue

        category, severity, recommendation = result

        risks.append({
            "category": category,
            "level": severity,
            "keyword": category,
            "description": recommendation,
            "clause": sentence
        })

    return risks


# CALCULATE RISK SCORE
def calculate_risk_score(risks):

    if not risks:
        return 0, "Low"

    points = {
        "High": 10,
        "Medium": 5,
        "Low": 2
    }

    total = sum(
        points.get(risk.get("level"), 2)
        for risk in risks
    )

    score = round(
        (total / (len(risks) * 10)) * 100
    )

    if score >= 70:
        level = "High"
    elif score >= 40:
        level = "Medium"
    else:
        level = "Low"

    return score, level


# GROUP RISKS BY CATEGORY
def group_risks_by_clause(risks):

    grouped = {}

    for risk in risks:

        category = risk.get(
            "category",
            "Other Risk"
        )

        grouped.setdefault(category, []).append(risk)

    return grouped


# HIGH / MEDIUM / LOW STATISTICS
def get_category_statistics(risks):

    statistics = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for risk in risks:

        level = risk.get("level")

        if level in statistics:
            statistics[level] += 1

    return statistics


# INDIVIDUAL RISK CATEGORY COUNTS
def get_risk_category_statistics(risks):

    statistics = {
        category: 0
        for category in SEVERITY_MAPPING
    }

    for risk in risks:

        category = risk.get("category")

        if category in statistics:
            statistics[category] += 1

    return statistics
