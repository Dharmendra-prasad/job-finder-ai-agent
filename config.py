
import os
from dotenv import load_dotenv

# ==================================================
# ENVIRONMENT CONFIGURATION
# ==================================================

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY is missing. "
        "Configure your .env file or Streamlit Cloud secrets."
    )


# ==================================================
# AI MODEL CONFIGURATION
# ==================================================

MODEL_NAME = "gemini-3.5-flash-lite"

EMBEDDING_MODEL = "gemini-embedding-001"


# ==================================================
# JOB SEARCH API CONFIGURATION
# ==================================================

JOB_API_URL = "https://www.arbeitnow.com/api/job-board-api"

MAX_PAGES = 3

MAX_RESULTS = 5


# ==================================================
# RAG CONFIGURATION
# ==================================================

CHUNK_SIZE = 700

CHUNK_OVERLAP = 100
