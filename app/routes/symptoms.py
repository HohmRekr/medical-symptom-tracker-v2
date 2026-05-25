from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.schemas import (
    SymptomLogRequest,
    SymptomLogResponse,
    SymptomListResponse,
    SymptomEntryResponse,
)
from app.database import get_db
from app.models import SymptomEntry

router = APIRouter()


@router.post("/symptoms", response_model=SymptomLogResponse)
def log_symptom(request: SymptomLogRequest, db: Session = Depends(get_db)):
    entry = SymptomEntry(
        symptom=request.symptom,
        severity=request.severity,
        logged_at=datetime.now(),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return {
        "message": "Symptom logged successfully.",
        "entry": {
            "id": entry.id,
            "symptom": entry.symptom,
            "severity": entry.severity,
            "logged_at": entry.logged_at.isoformat(),
        },
    }


@router.get("/symptoms", response_model=SymptomListResponse)
def get_symptoms(db: Session = Depends(get_db)):
    entries = db.query(SymptomEntry).all()
    return {
        "entries": [
            {
                "id": e.id,
                "symptom": e.symptom,
                "severity": e.severity,
                "logged_at": e.logged_at.isoformat(),
            }
            for e in entries
        ]
    }


@router.get("/symptoms/{symptom_id}", response_model=SymptomEntryResponse)
def get_symptom(symptom_id: int, db: Session = Depends(get_db)):
    entry = db.query(SymptomEntry).filter(SymptomEntry.id == symptom_id).first()
    if entry is None:
        raise HTTPException(status_code=404, detail="Symptom entry not found.")
    return {
        "id": entry.id,
        "symptom": entry.symptom,
        "severity": entry.severity,
        "logged_at": entry.logged_at.isoformat(),
    }


@router.delete("/symptoms/{symptom_id}")
def delete_symptom(symptom_id: int, db: Session = Depends(get_db)):
    entry = db.query(SymptomEntry).filter(SymptomEntry.id == symptom_id).first()
    if entry is None:
        raise HTTPException(status_code=404, detail="Symptom entry not found.")
    db.delete(entry)
    db.commit()
    return {
        "message": "Symptom entry deleted successfully.",
        "deleted_id": symptom_id,
    }