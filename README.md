# LLM Git Diff Explainer

A production-ready developer utility that parses Git diffs, analyzes the changes, and uses the Gemini LLM to generate structured summaries, risk assessments, and reviewer checklists.

Built using Python, FastAPI, the Google GenAI SDK, and Docker.

---

## Features

- **Robust Diff Parsing**: Extracts changed files, counts additions/deletions, and highlights security-sensitive risk keywords (e.g., `password`, `jwt`, `secret`, `delete`).
- **AI-Powered Summarization**: Sends parsed metadata and diff context to Gemini 2.5 Flash to generate structured JSON summaries, risk tiers (`low`/`medium`/`high`), key changes, and targeted testing suggestions.
- **Dual Interface**:
  - **FastAPI Web Server**: REST API endpoint (`/analyze-diff`) with Pydantic schema validation.
  - **Command-Line Interface (CLI)**: Streamlined CLI tool supporting direct file inputs or piped streams (e.g., `git diff | python cli/run_diff_cli.py --stdin`).
- **Observability**: Structured logging writing concurrently to standard output and `logs/app.log`.
- **High Test Coverage**: Comprehensive test suite using `pytest` and `unittest.mock` to mock LLM interactions for deterministic, zero-cost CI testing.
- **Containerized Deployment**: Package-ready `Dockerfile` and `.dockerignore` for zero-setup execution.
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

Ensure you have a Gemini API key. Copy the example configuration and add your key:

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
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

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

### Interactive CLI

You can read diff files directly or pipe output from `git diff` straight to the CLI script:

```bash
# Option A: Read a saved patch file
python cli/run_diff_cli.py --file sample_data/sample_diff.patch

# Option B: Pipe git diff directly
git diff HEAD~1 | python cli/run_diff_cli.py --stdin
```

---

## Testing & Quality Gates

Run the unit and integration tests locally:

```bash
pytest tests/ -v
```

*Note: The test suite patches the LLM client internally using `unittest.mock`. Running tests will not query the real Gemini API or consume your quota.*
