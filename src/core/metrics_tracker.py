"""Metrics tracker for monitoring meeting dynamics."""
from typing import Dict, List
from datetime import datetime
from collections import defaultdict

from src.config import Config


class MetricsTracker:
    """Tracks meeting metrics like emotions, engagement, and speaking patterns."""
    
    def __init__(self):
        """Initialize the metrics tracker."""
        self.emotion_timeline = []  # List of (timestamp, emotion_data)
        self.transcript_timeline = []  # List of (timestamp, text, speaker)
        self.engagement_scores = []  # List of (timestamp, score)
        self.topic_changes = []  # List of (timestamp, topic)
        
        # Aggregated metrics
        self.emotion_aggregates = defaultdict(list)
        self.total_speaking_time = 0
        self.turn_count = 0
        
        self.meeting_start_time = datetime.now()
    
    def add_emotion_data(self, emotion_data: Dict[str, any]):
        """
        Add emotion data to timeline.
        
        Args:
            emotion_data: Emotion analysis output
        """
        timestamp = datetime.now()
        self.emotion_timeline.append((timestamp, emotion_data))
        
        # Aggregate emotion scores
        emotions = emotion_data.get("emotions", {})
        for emotion, score in emotions.items():
            self.emotion_aggregates[emotion].append(score)
    
    def add_transcript(self, text: str, speaker: str = "other"):
        """
        Add transcript entry.
        
        Args:
            text: Transcribed text
            speaker: Speaker identifier ('self' or 'other')
        """
        timestamp = datetime.now()
        self.transcript_timeline.append((timestamp, text, speaker))
        
        if speaker == "other":
            self.turn_count += 1
    
    def calculate_engagement_score(self, emotion_data: Dict[str, any]) -> float:
        """
        Calculate engagement score based on emotions.
        
        Args:
            emotion_data: Emotion analysis output
            
        Returns:
            Engagement score (0-10)
        """
        emotions = emotion_data.get("emotions", {})
        
        # Positive indicators
        interest = emotions.get("interest", 0)
        joy = emotions.get("joy", 0)
        surprise = emotions.get("surprise", 0)
        
        # Negative indicators
        confusion = emotions.get("confusion", 0)
        sadness = emotions.get("sadness", 0)
        
        # Calculate weighted score
        engagement = (
            interest * 0.4 +
            joy * 0.2 +
            surprise * 0.1 -
            confusion * 0.2 -
            sadness * 0.1
        )
        
        # Normalize to 0-10
        engagement = max(0, min(10, engagement))
        
        timestamp = datetime.now()
        self.engagement_scores.append((timestamp, engagement))
        
        return engagement
    
    def get_average_emotions(self) -> Dict[str, float]:
        """Get average emotion scores across the meeting."""
        averages = {}
        for emotion, scores in self.emotion_aggregates.items():
            if scores:
                averages[emotion] = sum(scores) / len(scores)
            else:
                averages[emotion] = 0.0
        return averages
    
    def get_dominant_emotion_over_time(self) -> List[tuple]:
        """
        Get the dominant emotion at different time points.
        
        Returns:
            List of (timestamp, emotion_name, score)
        """
        dominant_timeline = []
        for timestamp, emotion_data in self.emotion_timeline:
            emotions = emotion_data.get("emotions", {})
            if emotions:
                dominant = max(emotions.items(), key=lambda x: x[1])
                dominant_timeline.append((timestamp, dominant[0], dominant[1]))
        return dominant_timeline
    
    def get_mood_trajectory(self) -> List[tuple]:
        """
        Get overall mood over time.
        
        Returns:
            List of (timestamp, mood, intensity)
        """
        trajectory = []
        for timestamp, emotion_data in self.emotion_timeline:
            mood = emotion_data.get("overall_mood", "neutral")
            intensity = emotion_data.get("intensity", "low")
            trajectory.append((timestamp, mood, intensity))
        return trajectory
    
    def get_engagement_average(self) -> float:
        """Get average engagement score."""
        if not self.engagement_scores:
            return 0.0
        scores = [score for _, score in self.engagement_scores]
        return sum(scores) / len(scores)
    
    def get_meeting_duration(self) -> float:
        """Get meeting duration in minutes."""
        duration = datetime.now() - self.meeting_start_time
        return duration.total_seconds() / 60
    
    def get_conversation_pace(self) -> float:
        """Get average turns per minute."""
        duration = self.get_meeting_duration()
        if duration == 0:
            return 0.0
        return self.turn_count / duration
    
    def get_emotional_stability(self) -> float:
        """
        Calculate emotional stability (lower variance = more stable).
        
        Returns:
            Stability score (0-10, higher is more stable)
        """
        if not self.emotion_timeline:
            return 5.0
        
        # Calculate variance in dominant emotions
        dominant_scores = [
            max(data.get("emotions", {}).values()) 
            for _, data in self.emotion_timeline
        ]
        
        if len(dominant_scores) < 2:
            return 5.0
        
        mean = sum(dominant_scores) / len(dominant_scores)
        variance = sum((x - mean) ** 2 for x in dominant_scores) / len(dominant_scores)
        
        # Convert variance to stability score (inverse relationship)
        stability = max(0, 10 - variance)
        return stability
    
    def get_summary_statistics(self) -> Dict[str, any]:
        """Get comprehensive meeting statistics."""
        return {
            "duration_minutes": round(self.get_meeting_duration(), 1),
            "total_turns": self.turn_count,
            "conversation_pace": round(self.get_conversation_pace(), 1),
            "average_engagement": round(self.get_engagement_average(), 1),
            "emotional_stability": round(self.get_emotional_stability(), 1),
            "average_emotions": {
                k: round(v, 1) 
                for k, v in self.get_average_emotions().items()
            },
            "total_emotion_samples": len(self.emotion_timeline)
        }
