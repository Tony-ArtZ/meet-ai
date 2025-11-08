"""Emotion analyzer using Gemini API."""
import re
from typing import Dict, Optional
import google.generativeai as genai

from src.config import Config


class EmotionAnalyzer:
    """Analyzes emotions from text using Gemini API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the emotion analyzer.
        
        Args:
            api_key: Gemini API key (uses Config.GEMINI_API_KEY if not provided)
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        
        self.emotion_prompt = """Analyze the emotional tone of the following text. 
Consider nuances like sarcasm, hidden feelings, and context.

Rate each emotion from 0-10:
- Joy: happiness, satisfaction, pleasure
- Sadness: disappointment, melancholy, sorrow
- Anger: frustration, irritation, hostility
- Fear: anxiety, worry, concern
- Surprise: astonishment, shock
- Neutral: calm, matter-of-fact
- Interest: curiosity, engagement
- Confusion: uncertainty, puzzlement

Text: "{text}"

Respond ONLY in this exact format (one emotion per line):
joy: X
sadness: X
anger: X
fear: X
surprise: X
neutral: X
interest: X
confusion: X
overall_mood: [positive/neutral/negative]
intensity: [low/medium/high]
"""
    
    def analyze_emotion(self, text: str) -> Dict[str, any]:
        """
        Analyze emotions in the given text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary containing emotion scores and analysis
        """
        if not text or not text.strip():
            return self._default_emotions()
        
        try:
            prompt = self.emotion_prompt.format(text=text)
            response = self.model.generate_content(prompt)
            
            if not response or not response.text:
                return self._default_emotions()
            
            return self._parse_emotion_response(response.text)
            
        except Exception as e:
            print(f"Error analyzing emotion: {e}")
            return self._default_emotions()
    
    def _parse_emotion_response(self, response_text: str) -> Dict[str, any]:
        """Parse the Gemini response into structured emotion data."""
        emotions = {}
        overall_mood = "neutral"
        intensity = "low"
        
        lines = response_text.strip().split('\n')
        for line in lines:
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()
                
                if key in Config.TRACKED_EMOTIONS:
                    try:
                        emotions[key] = float(value)
                    except ValueError:
                        emotions[key] = 0.0
                elif key == "overall_mood":
                    overall_mood = value.lower()
                elif key == "intensity":
                    intensity = value.lower()
        
        # Ensure all emotions are present
        for emotion in Config.TRACKED_EMOTIONS:
            if emotion not in emotions:
                emotions[emotion] = 0.0
        
        return {
            "emotions": emotions,
            "overall_mood": overall_mood,
            "intensity": intensity,
            "dominant_emotion": max(emotions, key=emotions.get) if emotions else "neutral"
        }
    
    def _default_emotions(self) -> Dict[str, any]:
        """Return default neutral emotions."""
        return {
            "emotions": {emotion: 0.0 for emotion in Config.TRACKED_EMOTIONS},
            "overall_mood": "neutral",
            "intensity": "low",
            "dominant_emotion": "neutral"
        }
    
    def get_emotion_summary(self, emotion_data: Dict[str, any]) -> str:
        """
        Get a human-readable summary of emotions.
        
        Args:
            emotion_data: Output from analyze_emotion()
            
        Returns:
            Human-readable emotion summary
        """
        emotions = emotion_data.get("emotions", {})
        dominant = emotion_data.get("dominant_emotion", "neutral")
        mood = emotion_data.get("overall_mood", "neutral")
        intensity = emotion_data.get("intensity", "low")
        
        # Get top 3 emotions
        top_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)[:3]
        top_emotions_str = ", ".join([f"{e}: {v:.1f}" for e, v in top_emotions if v > 2])
        
        if not top_emotions_str:
            return f"Mood: {mood} (neutral tone)"
        
        return f"Mood: {mood} ({intensity} intensity) - {top_emotions_str}"
