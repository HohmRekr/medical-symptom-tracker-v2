from collections import Counter
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SymptomEntry
from app.schemas import TrendResponse

router = APIRouter()

PERIOD_DAYS = 5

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


@router.get("/trends", response_model=TrendResponse)
def get_trends(db: Session = Depends(get_db)):
    cutoff = datetime.now() - timedelta(days=PERIOD_DAYS)
    entries = db.query(SymptomEntry).filter(SymptomEntry.logged_at >= cutoff).all()

    if not entries:
        return {
            "period_days": PERIOD_DAYS,
            "dominant_symptom": None,
            "occurrence_count": 0,
            "average_severity": None,
            "recommendation": "No trend available because no symptoms were logged during this period.",
        }

    symptom_counts = Counter(e.symptom for e in entries)
    dominant_symptom = symptom_counts.most_common(1)[0][0]
    occurrence_count = symptom_counts[dominant_symptom]

    dominant_entries = [e for e in entries if e.symptom == dominant_symptom]
    average_severity = round(
        sum(e.severity for e in dominant_entries) / len(dominant_entries), 1
    )

    recommendation = RECOMMENDATIONS.get(
        dominant_symptom,
        "Monitor your symptoms and consider contacting a healthcare professional "
        "if they persist or worsen.",
    )

    return {
        "period_days": PERIOD_DAYS,
        "dominant_symptom": dominant_symptom,
        "occurrence_count": occurrence_count,
        "average_severity": average_severity,
        "recommendation": recommendation,
    }