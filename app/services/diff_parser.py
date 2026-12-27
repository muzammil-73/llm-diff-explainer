import re


def extract_changed_files(diff_text: str) -> list:
    pattern = r"diff --git a/.+ b/(.+)"
    return re.findall(pattern, diff_text)

def count_added_removed_lines(diff_text: str) -> dict:
    added = len(re.findall(r"^\+[^+]", diff_text, re.MULTILINE))
    removed = len(re.findall(r"^-[^-]", diff_text, re.MULTILINE))
    return {"added": added, "removed": removed}

def detect_risk_keywords(diff_text: str) -> list:
    keywords = ["password", "secret", "token", "auth", "jwt", "delete", "drop", "sql", "env", "key"]
    found = []
    diff_lower = diff_text.lower()
    for keyword in keywords:
        if keyword in diff_lower:
            found.append(keyword)
    return found

def parse_diff(diff_text: str) -> dict:
    files = extract_changed_files(diff_text)
    lines = count_added_removed_lines(diff_text)
    risks = detect_risk_keywords(diff_text)
    return {
        "files_changed": files,
        "added_lines": lines["added"],
        "removed_lines": lines["removed"],
        "risk_keywords": risks
    }