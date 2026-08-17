from pydantic import BaseModel
from typing import List


class Feature(BaseModel):
    name: str
    description: str
    priority: str  # "must" | "should" | "could"


class FeatureList(BaseModel):
    features: List[Feature]


class Finding(BaseModel):
    severity: str  # "critical" | "high" | "medium" | "low"
    location: str
    description: str
    suggested_fix: str


class ReviewFindings(BaseModel):
    findings: List[Finding]


class RunRequest(BaseModel):
    requirements: str
