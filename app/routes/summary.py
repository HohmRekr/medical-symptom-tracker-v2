from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import SymptomEntry
from app.schemas import SummaryResponse

router = APIRouter()


@router.get("/summary", response_model=SummaryResponse)
def get_summary(db: Session = Depends(get_db)):
    entries = db.query(SymptomEntry).all()

    if not entries:
        return {
            "total_entries": 0,
            "average_severity": None,
            "highest_severity": None,
            "most_common_symptom": None,
            "latest_entry": None,
        }

    total_entries = len(entries)
    average_severity = round(sum(e.severity for e in entries) / total_entries, 1)
    highest_severity = max(e.severity for e in entries)

    symptom_counts = Counter(e.symptom for e in entries)
    most_common_symptom = symptom_counts.most_common(1)[0][0]

    latest = max(entries, key=lambda e: e.logged_at)

    return {
        "total_entries": total_entries,
        "average_severity": average_severity,
        "highest_severity": highest_severity,
        "most_common_symptom": most_common_symptom,
        "latest_entry": {
            "id": latest.id,
            "symptom": latest.symptom,
            "severity": latest.severity,
            "logged_at": latest.logged_at.isoformat(),
        },
    }