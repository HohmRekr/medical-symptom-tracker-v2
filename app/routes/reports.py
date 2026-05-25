from collections import Counter
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SymptomEntry
from app.schemas import ReportResponse

router = APIRouter()

PERIOD_DAYS = 5
DISCLAIMER = "This report is for personal symptom tracking only and is not a medical diagnosis."

RECOMMENDATIONS = {
    "Pain": (
        "Monitor pain severity and consider contacting a healthcare professional "
        "if it persists, worsens, or becomes severe."
    ),
    "Swelling": (
        "Monitor swelling location and duration, and consider contacting a healthcare "
        "professional if it spreads, worsens, or appears suddenly."
    ),
    "Fatigue": (
        "Monitor fatigue patterns, prioritize rest and hydration, and consider contacting "
        "a healthcare professional if it persists or interferes with daily activities."
    ),
    "Nausea": (
        "Monitor nausea frequency, stay hydrated, and consider contacting a healthcare "
        "professional if it persists, worsens, or prevents normal eating or drinking."
    ),
    "Appetite": (
        "Monitor appetite changes and consider contacting a healthcare professional "
        "if appetite loss persists or is paired with weight changes."
    ),
    "Sleep": (
        "Monitor sleep quality and duration, and consider contacting a healthcare "
        "professional if sleep disruption persists or affects daily functioning."
    ),
}


@router.get("/report", response_model=ReportResponse)
def get_report(db: Session = Depends(get_db)):
    generated_at = datetime.now()
    all_entries = db.query(SymptomEntry).all()

    # Build entries list
    entries = [
        {
            "id": e.id,
            "symptom": e.symptom,
            "severity": e.severity,
            "logged_at": e.logged_at.isoformat(),
        }
        for e in all_entries
    ]

    # Build summary block
    if not all_entries:
        summary = {
            "total_entries": 0,
            "average_severity": None,
            "highest_severity": None,
            "most_common_symptom": None,
            "latest_entry": None,
        }
    else:
        total = len(all_entries)
        latest = max(all_entries, key=lambda e: e.logged_at)
        symptom_counts = Counter(e.symptom for e in all_entries)
        summary = {
            "total_entries": total,
            "average_severity": round(sum(e.severity for e in all_entries) / total, 1),
            "highest_severity": max(e.severity for e in all_entries),
            "most_common_symptom": symptom_counts.most_common(1)[0][0],
            "latest_entry": {
                "id": latest.id,
                "symptom": latest.symptom,
                "severity": latest.severity,
                "logged_at": latest.logged_at.isoformat(),
            },
        }

    # Build trend block
    cutoff = generated_at - timedelta(days=PERIOD_DAYS)
    recent_entries = [e for e in all_entries if e.logged_at >= cutoff]

    if not recent_entries:
        trend = {
            "period_days": PERIOD_DAYS,
            "dominant_symptom": None,
            "occurrence_count": 0,
            "average_severity": None,
            "recommendation": "No trend available because no symptoms were logged during this period.",
        }
    else:
        recent_counts = Counter(e.symptom for e in recent_entries)
        dominant_symptom = recent_counts.most_common(1)[0][0]
        dominant_entries = [e for e in recent_entries if e.symptom == dominant_symptom]
        trend = {
            "period_days": PERIOD_DAYS,
            "dominant_symptom": dominant_symptom,
            "occurrence_count": recent_counts[dominant_symptom],
            "average_severity": round(
                sum(e.severity for e in dominant_entries) / len(dominant_entries), 1
            ),
            "recommendation": RECOMMENDATIONS.get(
                dominant_symptom,
                "Monitor your symptoms and consider contacting a healthcare professional "
                "if they persist or worsen.",
            ),
        }

    return {
        "generated_at": generated_at.isoformat(),
        "entries": entries,
        "summary": summary,
        "trend": trend,
        "disclaimer": DISCLAIMER,
    }