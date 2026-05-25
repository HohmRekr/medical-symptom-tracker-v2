from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {
        "message": "Medical Symptom Tracker V2 API",
        "description": (
            "A FastAPI backend for logging symptoms, tracking severity, "
            "viewing summaries, analyzing trends, and generating structured reports."
        ),
        "docs_url": "/docs",
        "valid_symptoms": ["Pain", "Swelling", "Fatigue", "Nausea", "Appetite", "Sleep"],
        "severity_scale": "1-10",
        "available_routes": {
            "health": "GET /health",
            "log_symptom": "POST /symptoms",
            "view_all_symptoms": "GET /symptoms",
            "view_one_symptom": "GET /symptoms/{symptom_id}",
            "delete_symptom": "DELETE /symptoms/{symptom_id}",
            "summary": "GET /summary",
            "trends": "GET /trends",
            "report": "GET /report",
        },
        "disclaimer": (
            "This application is for personal symptom tracking only "
            "and is not a medical diagnosis."
        ),
    }


@router.get("/health")
def health():
    return {"status": "ok"}