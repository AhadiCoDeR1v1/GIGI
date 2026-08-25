import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if present
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Core LLM Settings
DEFAULT_MODEL = os.getenv("GIGI_MODEL", "gemini/gemini-3.1-flash-lite")
TEMPERATURE = float(os.getenv("GIGI_TEMPERATURE", "0.2"))

MAX_TOKENS = int(os.getenv("GIGI_MAX_TOKENS", "1024"))
VERBOSE = os.getenv("GIGI_VERBOSE", "false").lower() in ("true", "1", "yes")


# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")

# Set standard keys in environment for litellm if present
if GEMINI_API_KEY and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY
if ANTHROPIC_API_KEY and not os.getenv("ANTHROPIC_API_KEY"):
    os.environ["ANTHROPIC_API_KEY"] = ANTHROPIC_API_KEY
if OPENAI_API_KEY and not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# LiteLLM offline performance optimizations
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
import warnings
import logging
warnings.filterwarnings("ignore")
logging.getLogger("LiteLLM").setLevel(logging.ERROR)

try:
    import litellm
    litellm.telemetry = False
    litellm.suppress_debug_info = True
    litellm.set_verbose = False
except ImportError:
    pass

# Database & Storage Configuration
DB_PATH = os.getenv("GIGI_DB_PATH", str(Path(__file__).resolve().parent.parent / "gigi.db"))
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

# API Server Configuration
API_HOST = os.getenv("GIGI_API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("GIGI_API_PORT", "8000"))

# Report Output Directory
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports_output"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
