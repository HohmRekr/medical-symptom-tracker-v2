from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

VALID_SYMPTOMS = {"Pain", "Swelling", "Fatigue", "Nausea", "Appetite", "Sleep"}
_SYMPTOM_LOOKUP = {s.lower(): s for s in VALID_SYMPTOMS}


class SymptomLogRequest(BaseModel):
    symptom: str
    severity: int = Field(..., ge=1, le=10)

    @field_validator("symptom", mode="before")
    @classmethod
    def validate_symptom(cls, value: str) -> str:
        cleaned = value.strip().lower()
        canonical = _SYMPTOM_LOOKUP.get(cleaned)
        if canonical is None:
            raise ValueError(
                f"Invalid symptom. Valid options: {', '.join(sorted(VALID_SYMPTOMS))}"
            )
        return canonical


class SymptomEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    symptom: str
    severity: int
    logged_at: datetime


class SymptomLogResponse(BaseModel):
    message: str
    entry: SymptomEntryResponse


class SymptomListResponse(BaseModel):
    entries: list[SymptomEntryResponse]


class LatestEntryResponse(BaseModel):
    id: int
    symptom: str
    severity: int
    logged_at: datetime


class SummaryResponse(BaseModel):
    total_entries: int
    average_severity: Optional[float] = None
    highest_severity: Optional[int] = None
    most_common_symptom: Optional[str] = None
    latest_entry: Optional[LatestEntryResponse] = None


class TrendResponse(BaseModel):
    period_days: int
    dominant_symptom: Optional[str] = None
    occurrence_count: int
    average_severity: Optional[float] = None
    recommendation: str


class ReportSummaryBlock(BaseModel):
    total_entries: int
    average_severity: Optional[float] = None
    highest_severity: Optional[int] = None
    most_common_symptom: Optional[str] = None
    latest_entry: Optional[LatestEntryResponse] = None


class ReportTrendBlock(BaseModel):
    period_days: int
    dominant_symptom: Optional[str] = None
    occurrence_count: int
    average_severity: Optional[float] = None
    recommendation: str


class ReportResponse(BaseModel):
    generated_at: datetime
    entries: list[SymptomEntryResponse]
    summary: ReportSummaryBlock
    trend: ReportTrendBlock
    disclaimer: str