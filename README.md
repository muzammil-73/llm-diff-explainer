# LLM Git Diff Explainer

A developer tool that parses Git diffs, analyzes the changes, and uses the Gemini LLM to generate structured summaries, risk assessments, and reviewer checklists.

Built using Python, FastAPI, the Google GenAI SDK, and Docker.

---

## Features

- **Robust Diff Parsing**: Extracts changed files, counts additions/deletions, and highlights security-sensitive risk keywords (e.g., `password`, `jwt`, `secret`, `delete`).
- **AI-Powered Summarization**: Sends parsed metadata and diff context to Gemini (default `gemini-3.5-flash-lite`, configurable with `GEMINI_MODEL`) to generate structured JSON summaries, risk tiers (`low`/`medium`/`high`), key changes, and targeted testing suggestions.
- **Dual Interface**:
  - **FastAPI Web Server**: REST API endpoint (`/analyze-diff`) with Pydantic schema validation.
  - **Command-Line Interface (CLI)**: Streamlined CLI tool supporting direct file inputs or piped streams (e.g., `git diff | python cli/run_diff_cli.py --stdin`).
- **Request Logging**: Request logging of input size, latency and errors, written to standard output and `logs/app.log` (API only).
- **Tests**: `pytest` tests for the diff parser and API, using `unittest.mock` to stub the LLM so tests run without an API key.
- **Docker**: `Dockerfile` and `.dockerignore` to run the API in a container.
- **Automated CI**: GitHub Actions workflow that automatically lints (`ruff`) and tests (`pytest`) code changes on pull requests or pushes to `main`.

---

## Directory Structure

```text
llm-diff-explainer/
├── .github/workflows/   # CI/CD workflows (GitHub Actions)
├── app/
│   ├── services/        # Core business logic (parser, llm client, summarizer)
│   ├── api.py           # FastAPI endpoints & logging logic
│   ├── main.py          # FastAPI app entrypoint
│   └── schemas.py       # Pydantic validation schemas
├── cli/
│   └── run_diff_cli.py  # CLI script (supports stdin/file inputs)
├── logs/                # Application logs
├── sample_data/         # Sample patches for testing
├── tests/               # Pytest test suites (unit & integration tests)
├── Dockerfile           # Docker image recipe
├── requirements.txt     # Locked dependencies
└── .env.example         # Example environment template
```

---

## Quick Start

### 1. Prerequisites & API Key

You need a free [Gemini API key](https://aistudio.google.com/apikey), and Python 3.11 for the local setup (the pinned dependencies need Python 3.10 or newer). Copy the example configuration and add your key:

```bash
cp .env.example .env
# Open .env and add your key:
# GEMINI_API_KEY=your_gemini_api_key_here
```

### 2. Run via Docker (Recommended)

Run the application inside a container without needing Python or local packages installed:

```bash
# Build the image
docker build -t llm-diff-explainer .

# Run the container (injecting the .env file)
docker run -p 8000:8000 --env-file .env llm-diff-explainer
```

The web server will be accessible at `http://localhost:8000`.

### 3. Run Locally (Manual Setup)

Create a virtual environment, install dependencies, and run:

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: python -m venv .venv, then .venv\Scripts\activate

# Install requirements
pip install -r requirements.txt

# Run the FastAPI Web Server
uvicorn app.main:app --reload
```

---

## Usage Examples

### Web API Endpoint

Send a POST request to `/analyze-diff` containing your patch text:

```bash
curl -X POST http://localhost:8000/analyze-diff \
  -H "Content-Type: application/json" \
  -d '{"diff_text": "YOUR_PATCH_STRING_HERE"}'
```

To send the included sample patch:

```bash
python3 -c 'import json; print(json.dumps({"diff_text": open("sample_data/sample_diff.patch").read()}))' \
  | curl -X POST http://localhost:8000/analyze-diff -H "Content-Type: application/json" -d @-
```

### Interactive CLI

You can read diff files directly or pipe output from `git diff` straight to the CLI script:

```bash
# Option A: Read a saved patch file
python cli/run_diff_cli.py --file sample_data/sample_diff.patch

# Option B: Pipe git diff directly
git diff HEAD~1 | python cli/run_diff_cli.py --stdin
```

### Example Output

Real output from `python cli/run_diff_cli.py --file sample_data/sample_diff.patch` (model `gemini-3.5-flash-lite`). The summary, risk level, key changes and checks come from the LLM, so the wording will differ between runs:

```text
=== Diff Analysis ===

Summary:     Updated jwt.decode to explicitly specify allowed algorithms and added a 'remember_me' parameter to the login function for long-lived token generation.
Risk Level:  medium
Files:       1
Lines Added: 4  Removed: 2
Risk Keywords: password, secret, token, auth, jwt, key

Key Changes:
  - Added algorithms=['HS256'] to jwt.decode() to prevent algorithm confusion attacks.
  - Added an optional 'remember_me' boolean parameter to the login function.
  - Conditional token generation returning a long-lived token when 'remember_me' is true.

Reviewer Checks:
  - Verify that generate_long_lived_token enforces appropriate and secure expiration limits.
  - Ensure tests cover both standard and 'remember_me' login paths.
```

---

## Testing & Quality Gates

Run the unit and integration tests locally:

```bash
python -m pytest tests/ -v
```

*Note: The test suite patches the LLM client internally using `unittest.mock`. Running tests will not query the real Gemini API or consume your quota.*

---

## License

Released under the [MIT License](LICENSE).
