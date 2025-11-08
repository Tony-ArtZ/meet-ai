"""Configuration management for Meet AI."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration."""
    
    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    REPORTS_DIR = BASE_DIR / "reports"
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # Audio settings
    AUDIO_SAMPLE_RATE = 16000
    AUDIO_CHUNK_SIZE = 1024
    AUDIO_FORMAT = "int16"
    AUDIO_CHANNELS = 1
    
    # Gemini settings
    GEMINI_MODEL = "gemini-2.5-flash"
    GEMINI_TEMPERATURE = 0.7
    GEMINI_MAX_TOKENS = 1024
    
    # UI settings
    WINDOW_WIDTH = 400
    WINDOW_HEIGHT = 800  # Increased for better visibility of all controls
    WINDOW_ALPHA = 0.9
    
    # Web scraping settings
    WEB_SCRAPING_ENABLED = True
    WEB_SCRAPING_TIMEOUT = 10  # seconds
    MAX_SEARCH_RESULTS = 5  # Increased for comprehensive profiling
    LINKEDIN_SCRAPING_TIMEOUT = 15  # LinkedIn needs more time
    
    # RAG settings
    RAG_ENABLED = True
    RAG_N_RESULTS = 10  # Number of documents to retrieve
    RAG_CHUNK_SIZE = 500  # Characters per chunk
    
    # Comprehensive Profiling settings
    COMPREHENSIVE_PROFILING = True
    ANALYZE_PERSONALITY = True
    ANALYZE_SOCIAL_PRESENCE = True
    GENERATE_CONVERSATION_TOPICS = True
    GENERATE_RAPPORT_TIPS = True
    
    # Meeting settings
    EMOTION_UPDATE_INTERVAL = 5  # seconds
    SUGGESTION_UPDATE_INTERVAL = 10  # seconds
    
    # Metrics tracking
    TRACKED_EMOTIONS = [
        "joy", "sadness", "anger", "fear", 
        "surprise", "neutral", "interest", "confusion"
    ]
    
    @classmethod
    def ensure_directories(cls):
        """Ensure all required directories exist."""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.REPORTS_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def validate(cls):
        """Validate configuration."""
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not found. Please create a .env file with your API key."
            )


# Ensure directories exist on import
Config.ensure_directories()
