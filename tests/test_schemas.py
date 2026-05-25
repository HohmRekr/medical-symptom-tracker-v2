import pytest
from pydantic import ValidationError
from app.schemas import SymptomLogRequest


def test_valid_symptom_and_severity():
    request = SymptomLogRequest(symptom="Pain", severity=7)
    assert request.symptom == "Pain"
    assert request.severity == 7


def test_lowercase_symptom_normalizes():
    request = SymptomLogRequest(symptom="pain", severity=7)
    assert request.symptom == "Pain"


def test_whitespace_symptom_normalizes():
    request = SymptomLogRequest(symptom=" pain ", severity=7)
    assert request.symptom == "Pain"


def test_invalid_symptom_raises():
    with pytest.raises(ValidationError):
        SymptomLogRequest(symptom="Headache", severity=7)


def test_severity_below_minimum_raises():
    with pytest.raises(ValidationError):
        SymptomLogRequest(symptom="Pain", severity=0)


def test_severity_above_maximum_raises():
    with pytest.raises(ValidationError):
        SymptomLogRequest(symptom="Pain", severity=11)