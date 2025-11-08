"""
Meet AI - AI-Powered Meeting Assistant

A comprehensive meeting assistant that provides real-time emotion analysis,
conversation suggestions, and detailed meeting reports.

Main components:
- Knowledge Base: Store and retrieve participant information
- Audio Processor: Real-time audio capture and transcription
- Emotion Analyzer: Detect emotions using Gemini AI
- Suggestion Engine: Generate context-aware conversation suggestions
- Metrics Tracker: Track meeting dynamics and engagement
- Report Generator: Create visual reports and insights
- Floating Window: Transparent, always-on-top UI

Usage:
    from src.config import Config
    from src.core.knowledge_base import KnowledgeBase
    from src.ui.floating_window import FloatingWindow
"""

__version__ = "1.0.0"
__author__ = "Meet AI Team"
__license__ = "MIT"

# Import main components for easier access
from src.config import Config
from src.core.knowledge_base import KnowledgeBase, UserProfile, MeetingContext
from src.core.emotion_analyzer import EmotionAnalyzer
from src.core.suggestion_engine import SuggestionEngine
from src.core.metrics_tracker import MetricsTracker
from src.core.report_generator import ReportGenerator

__all__ = [
    "Config",
    "KnowledgeBase",
    "UserProfile",
    "MeetingContext",
    "EmotionAnalyzer",
    "SuggestionEngine",
    "MetricsTracker",
    "ReportGenerator",
]
