import logging
import os
import time

from fastapi import APIRouter, HTTPException

from app.schemas import DiffAnalysisResponse, DiffRequest
from app.services.summarizer import summarize_diff

# Set up a logger that writes to both the console and a log file
# Ensure logs directory exists before creating the file handler
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),                        # prints to terminal
        logging.FileHandler("logs/app.log"),            # writes to file
    ]
)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/analyze-diff", response_model=DiffAnalysisResponse)
def analyze_diff(request: DiffRequest):
    start_time = time.time()
    input_size = len(request.diff_text)

    logger.info(f"Request received — input size: {input_size} characters")

    try:
        result = summarize_diff(request.diff_text)
        duration = round(time.time() - start_time, 2)

        logger.info(
            f"Request completed in {duration}s — "
            f"files: {result['files_changed']}, "
            f"risk: {result['risk_level']}, "
            f"added: {result['added_lines']}, "
            f"removed: {result['removed_lines']}"
        )
        return result

    except Exception as e:
        duration = round(time.time() - start_time, 2)
        logger.error(f"Request failed after {duration}s — {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"Diff analysis failed: {e}") from e