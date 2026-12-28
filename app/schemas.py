from pydantic import BaseModel


class DiffRequest(BaseModel):
    diff_text: str

class DiffAnalysisResponse(BaseModel):
    summary: str
    risk_level: str
    key_changes: list[str]
    reviewer_checks: list[str]
    files_changed: int
    added_lines: int
    removed_lines: int
    risk_keywords: list[str]