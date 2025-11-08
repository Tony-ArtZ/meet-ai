"""Suggestion engine for conversation recommendations."""
from typing import List, Dict, Optional
import google.generativeai as genai

from src.config import Config


class SuggestionEngine:
    """Generates conversation suggestions using Gemini API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the suggestion engine.
        
        Args:
            api_key: Gemini API key (uses Config.GEMINI_API_KEY if not provided)
        """
        self.api_key = api_key or Config.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        
        self.conversation_history = []
    
    def generate_suggestions(
        self, 
        recent_transcript: str,
        emotion_data: Dict[str, any],
        knowledge_context: str,
        meeting_context: Optional[str] = None
    ) -> List[str]:
        """
        Generate conversation suggestions based on context.
        
        Args:
            recent_transcript: Recent conversation text
            emotion_data: Emotion analysis data
            knowledge_context: Knowledge base context about the person
            meeting_context: Current meeting context/purpose
            
        Returns:
            List of suggested responses or questions
        """
        try:
            prompt = self._build_suggestion_prompt(
                recent_transcript,
                emotion_data,
                knowledge_context,
                meeting_context
            )
            
            response = self.model.generate_content(prompt)
            
            if not response or not response.text:
                return self._default_suggestions()
            
            suggestions = self._parse_suggestions(response.text)
            return suggestions
            
        except Exception as e:
            print(f"Error generating suggestions: {e}")
            return self._default_suggestions()
    
    def _build_suggestion_prompt(
        self,
        recent_transcript: str,
        emotion_data: Dict[str, any],
        knowledge_context: str,
        meeting_context: Optional[str]
    ) -> str:
        """Build the prompt for suggestion generation with comprehensive profile insights."""
        mood = emotion_data.get("overall_mood", "neutral")
        dominant_emotion = emotion_data.get("dominant_emotion", "neutral")
        intensity = emotion_data.get("intensity", "low")
        
        prompt = f"""You are an AI conversation assistant with deep psychological insights. Based on the comprehensive context below, suggest 3-4 highly personalized and strategic responses.

COMPREHENSIVE KNOWLEDGE BASE:
{knowledge_context}

MEETING CONTEXT:
{meeting_context or "General conversation"}

RECENT CONVERSATION:
{recent_transcript}

EMOTIONAL STATE:
- Overall Mood: {mood}
- Dominant Emotion: {dominant_emotion}
- Intensity: {intensity}

INSTRUCTIONS:
1. **Personality Alignment**: Match their communication style and preferences from the profile
2. **Emotional Intelligence**: Respond appropriately to their current emotional state
3. **Strategic Topics**: Use conversation topics from their profile (interests, values, causes)
4. **Rapport Building**: Apply the rapport tips from their profile
5. **Professional Context**: Consider their career stage and expertise areas
6. **Red Flags**: Avoid any identified dislikes or sensitive topics
7. **Authenticity**: Keep suggestions natural, not manipulative

If they seem:
- Confused → Clarifying questions that align with their communication style
- Interested → Deeper exploration of topics they care about
- Negative → Empathetic responses or shift to their known interests
- Engaged → Build on momentum with relevant follow-ups

Provide 3-4 specific, personalized, actionable suggestions (numbered 1., 2., 3., 4.):"""
        
        return prompt
    
    def _parse_suggestions(self, response_text: str) -> List[str]:
        """Parse suggestions from Gemini response."""
        suggestions = []
        lines = response_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Look for numbered suggestions
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Remove numbering and clean up
                clean_line = line.lstrip('0123456789.-•) ').strip()
                if clean_line:
                    suggestions.append(clean_line)
        
        # If parsing failed, try to split by common patterns
        if not suggestions:
            # Try splitting by line breaks and taking non-empty lines
            suggestions = [l.strip() for l in lines if l.strip()]
        
        return suggestions[:4] if suggestions else self._default_suggestions()
    
    def _default_suggestions(self) -> List[str]:
        """Return default suggestions when generation fails."""
        return [
            "Could you tell me more about that?",
            "That's interesting. How do you see this developing?",
            "What are your thoughts on the next steps?",
            "Is there anything specific you'd like to discuss?"
        ]
    
    def add_to_history(self, text: str, speaker: str = "other"):
        """
        Add conversation to history.
        
        Args:
            text: Conversation text
            speaker: 'self' or 'other'
        """
        self.conversation_history.append({
            "speaker": speaker,
            "text": text
        })
        
        # Keep only recent history (last 20 exchanges)
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
    
    def get_conversation_summary(self) -> str:
        """Get a summary of recent conversation."""
        if not self.conversation_history:
            return "No conversation yet."
        
        recent = self.conversation_history[-10:]
        summary = "\n".join([
            f"{entry['speaker']}: {entry['text']}" 
            for entry in recent
        ])
        return summary
