
from model import model


# RISK SEVERITY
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
    "Privacy Risk":
        "Check how personal information is collected and used.",

    "Payment Risk":
        "Review payment terms and recurring charges.",

    "Cancellation Risk":
        "Check cancellation and refund conditions.",

    "Liability Risk":
        "Understand the company's limits of responsibility.",

    "Account Termination Risk":
        "Review account suspension and termination conditions.",

    "Data Security Risk":
        "Check how personal information is protected.",

    "Data Sharing Risk":
        "Check whether information is shared with third parties.",

    "Location Tracking Risk":
        "Review location tracking permissions.",

    "Data Retention Risk":
        "Check how long personal data is stored.",

    "Policy Change Risk":
        "Check how policy changes are communicated.",

    "Advertising Risk":
        "Review marketing and advertising permissions.",

    "Arbitration Risk":
        "Review dispute resolution conditions."
}


def analyze_clause(clause):

    if not clause or len(clause.strip()) < 20:
        return None

    category = str(model.predict([clause])[0]).strip()

    # Reject unknown categories
    if category not in SEVERITY_MAPPING:
        return None

    severity = SEVERITY_MAPPING[category]

    recommendation = RECOMMENDATIONS[category]

    return category, severity, recommendation
