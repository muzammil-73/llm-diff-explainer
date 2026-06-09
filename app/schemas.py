from pydantic import BaseModel
from typing import List

class DiffRequest(BaseModel):
    diff_text: str

class DiffAnalysisResponse(BaseModel):
    summary: str
    risk_level: str
    key_changes: List[str]
    reviewer_checks: List[str]
    files_changed: int
    added_lines: int
    removed_lines: int
    risk_keywords: List[str]