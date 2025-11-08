"""Report generator for creating meeting summaries and visualizations."""
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import google.generativeai as genai

from src.config import Config
from src.core.metrics_tracker import MetricsTracker
from src.core.knowledge_base import KnowledgeBase


class ReportGenerator:
    """Generates meeting reports with visualizations."""
    
    def __init__(self, output_dir: Path = Config.REPORTS_DIR):
        """
        Initialize the report generator.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize Gemini for AI-powered insights
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def generate_report(
        self,
        meeting_id: str,
        participant_name: str,
        metrics: MetricsTracker,
        knowledge_base: KnowledgeBase
    ) -> str:
        """
        Generate a comprehensive meeting report.
        
        Args:
            meeting_id: Meeting identifier
            participant_name: Name of the other participant
            metrics: Metrics tracker instance
            knowledge_base: Knowledge base instance
            
        Returns:
            Path to the generated report directory
        """
        # Create report directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_dir = self.output_dir / f"{meeting_id}_{timestamp}"
        report_dir.mkdir(exist_ok=True)
        
        # Generate visualizations
        self._generate_emotion_timeline_chart(metrics, report_dir)
        self._generate_emotion_distribution_chart(metrics, report_dir)
        self._generate_engagement_chart(metrics, report_dir)
        self._generate_mood_trajectory_chart(metrics, report_dir)
        
        # Generate text report
        self._generate_text_report(
            meeting_id,
            participant_name,
            metrics,
            knowledge_base,
            report_dir
        )
        
        # Generate JSON data export
        self._generate_json_export(meeting_id, participant_name, metrics, report_dir)
        
        return str(report_dir)
    
    def _generate_emotion_timeline_chart(self, metrics: MetricsTracker, output_dir: Path):
        """Generate emotion timeline chart."""
        if not metrics.emotion_timeline:
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Prepare data
        timestamps = [t for t, _ in metrics.emotion_timeline]
        minutes = [(t - timestamps[0]).total_seconds() / 60 for t in timestamps]
        
        # Plot each emotion
        emotions_data = {emotion: [] for emotion in Config.TRACKED_EMOTIONS}
        for _, emotion_data in metrics.emotion_timeline:
            emotions = emotion_data.get("emotions", {})
            for emotion in Config.TRACKED_EMOTIONS:
                emotions_data[emotion].append(emotions.get(emotion, 0))
        
        for emotion, values in emotions_data.items():
            ax.plot(minutes, values, label=emotion.capitalize(), marker='o', alpha=0.7)
        
        ax.set_xlabel('Time (minutes)')
        ax.set_ylabel('Emotion Intensity (0-10)')
        ax.set_title('Emotion Timeline During Meeting')
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_dir / "emotion_timeline.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _generate_emotion_distribution_chart(self, metrics: MetricsTracker, output_dir: Path):
        """Generate average emotion distribution chart."""
        avg_emotions = metrics.get_average_emotions()
        
        if not avg_emotions:
            return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        emotions = list(avg_emotions.keys())
        values = list(avg_emotions.values())
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(emotions)))
        bars = ax.barh(emotions, values, color=colors)
        
        ax.set_xlabel('Average Intensity (0-10)')
        ax.set_title('Average Emotion Distribution')
        ax.set_xlim(0, 10)
        
        # Add value labels
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, 
                   f'{width:.1f}', ha='left', va='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(output_dir / "emotion_distribution.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _generate_engagement_chart(self, metrics: MetricsTracker, output_dir: Path):
        """Generate engagement over time chart."""
        if not metrics.engagement_scores:
            return
        
        fig, ax = plt.subplots(figsize=(12, 5))
        
        timestamps = [t for t, _ in metrics.engagement_scores]
        scores = [s for _, s in metrics.engagement_scores]
        minutes = [(t - timestamps[0]).total_seconds() / 60 for t in timestamps]
        
        ax.plot(minutes, scores, marker='o', linewidth=2, markersize=6, color='#2E86AB')
        ax.fill_between(minutes, scores, alpha=0.3, color='#2E86AB')
        
        # Add average line
        avg_engagement = metrics.get_engagement_average()
        ax.axhline(y=avg_engagement, color='red', linestyle='--', 
                  label=f'Average: {avg_engagement:.1f}')
        
        ax.set_xlabel('Time (minutes)')
        ax.set_ylabel('Engagement Score (0-10)')
        ax.set_title('Engagement Level Over Time')
        ax.set_ylim(0, 10)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_dir / "engagement.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _generate_mood_trajectory_chart(self, metrics: MetricsTracker, output_dir: Path):
        """Generate mood trajectory chart."""
        trajectory = metrics.get_mood_trajectory()
        
        if not trajectory:
            return
        
        fig, ax = plt.subplots(figsize=(12, 4))
        
        timestamps = [t for t, _, _ in trajectory]
        minutes = [(t - timestamps[0]).total_seconds() / 60 for t in timestamps]
        
        # Convert moods to numeric values
        mood_values = []
        mood_colors = []
        for _, mood, _ in trajectory:
            if mood == "positive":
                mood_values.append(1)
                mood_colors.append('#4CAF50')
            elif mood == "negative":
                mood_values.append(-1)
                mood_colors.append('#F44336')
            else:
                mood_values.append(0)
                mood_colors.append('#FFC107')
        
        ax.scatter(minutes, mood_values, c=mood_colors, s=100, alpha=0.6)
        ax.plot(minutes, mood_values, color='gray', alpha=0.3)
        
        ax.set_xlabel('Time (minutes)')
        ax.set_ylabel('Mood')
        ax.set_yticks([-1, 0, 1])
        ax.set_yticklabels(['Negative', 'Neutral', 'Positive'])
        ax.set_title('Overall Mood Trajectory')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_dir / "mood_trajectory.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _generate_text_report(
        self,
        meeting_id: str,
        participant_name: str,
        metrics: MetricsTracker,
        knowledge_base: KnowledgeBase,
        output_dir: Path
    ):
        """Generate text-based meeting report."""
        stats = metrics.get_summary_statistics()
        avg_emotions = stats["average_emotions"]
        
        # Get top emotions
        top_emotions = sorted(avg_emotions.items(), key=lambda x: x[1], reverse=True)[:3]
        
        report = f"""
# MEETING ANALYSIS REPORT
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Meeting ID: {meeting_id}
Participant: {participant_name}

## MEETING OVERVIEW
- Duration: {stats['duration_minutes']} minutes
- Total Conversation Turns: {stats['total_turns']}
- Conversation Pace: {stats['conversation_pace']} turns/minute

## EMOTIONAL ANALYSIS

### Top 3 Emotions
"""
        for emotion, score in top_emotions:
            report += f"- {emotion.capitalize()}: {score:.1f}/10\n"
        
        report += f"""
### Emotional Metrics
- Average Engagement: {stats['average_engagement']}/10
- Emotional Stability: {stats['emotional_stability']}/10
- Total Emotion Samples: {stats['total_emotion_samples']}

### All Emotions (Average)
"""
        for emotion, score in sorted(avg_emotions.items(), key=lambda x: x[1], reverse=True):
            report += f"- {emotion.capitalize()}: {score:.1f}/10\n"
        
        # Add mood trajectory summary
        trajectory = metrics.get_mood_trajectory()
        if trajectory:
            positive_count = sum(1 for _, mood, _ in trajectory if mood == "positive")
            negative_count = sum(1 for _, mood, _ in trajectory if mood == "negative")
            neutral_count = len(trajectory) - positive_count - negative_count
            
            report += f"""
## MOOD DISTRIBUTION
- Positive: {positive_count} samples ({positive_count/len(trajectory)*100:.1f}%)
- Neutral: {neutral_count} samples ({neutral_count/len(trajectory)*100:.1f}%)
- Negative: {negative_count} samples ({negative_count/len(trajectory)*100:.1f}%)
"""
        
        # Add insights
        report += "\n## KEY INSIGHTS\n"
        
        if stats['average_engagement'] >= 7:
            report += "- High engagement throughout the meeting\n"
        elif stats['average_engagement'] >= 4:
            report += "- Moderate engagement levels\n"
        else:
            report += "- Low engagement detected - consider more interactive approach\n"
        
        if stats['emotional_stability'] >= 7:
            report += "- Very stable emotional state throughout meeting\n"
        elif stats['emotional_stability'] >= 4:
            report += "- Some emotional variation during meeting\n"
        else:
            report += "- Significant emotional fluctuations detected\n"
        
        # Add dominant emotion insights
        dominant = max(avg_emotions.items(), key=lambda x: x[1])
        report += f"- Dominant emotion: {dominant[0].capitalize()} ({dominant[1]:.1f}/10)\n"
        
        # Add AI-powered conclusions and next steps
        ai_insights = self._generate_ai_insights(metrics, participant_name)
        report += f"\n{ai_insights}"
        
        # Save report
        with open(output_dir / "report.txt", 'w', encoding='utf-8') as f:
            f.write(report)
        
        # Also save as markdown
        with open(output_dir / "report.md", 'w', encoding='utf-8') as f:
            f.write(report)
    
    def _generate_json_export(
        self,
        meeting_id: str,
        participant_name: str,
        metrics: MetricsTracker,
        output_dir: Path
    ):
        """Export meeting data as JSON."""
        data = {
            "meeting_id": meeting_id,
            "participant": participant_name,
            "generated_at": datetime.now().isoformat(),
            "statistics": metrics.get_summary_statistics(),
            "emotion_timeline": [
                {
                    "timestamp": t.isoformat(),
                    "emotions": data.get("emotions", {}),
                    "overall_mood": data.get("overall_mood", "neutral"),
                    "dominant_emotion": data.get("dominant_emotion", "neutral")
                }
                for t, data in metrics.emotion_timeline
            ],
            "engagement_scores": [
                {
                    "timestamp": t.isoformat(),
                    "score": score
                }
                for t, score in metrics.engagement_scores
            ]
        }
        
        with open(output_dir / "data.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def _generate_ai_insights(self, metrics: MetricsTracker, participant_name: str) -> str:
        """
        Generate AI-powered meeting conclusions and next steps.
        
        Args:
            metrics: Metrics tracker with meeting data
            participant_name: Name of the participant
            
        Returns:
            Formatted insights string
        """
        try:
            stats = metrics.get_summary_statistics()
            avg_emotions = stats["average_emotions"]
            trajectory = metrics.get_mood_trajectory()
            
            # Get transcript excerpts
            transcript_excerpts = []
            if metrics.transcript_history:
                # Get first, middle, and last parts of conversation
                total = len(metrics.transcript_history)
                if total > 0:
                    transcript_excerpts.append(metrics.transcript_history[0])
                if total > 2:
                    transcript_excerpts.append(metrics.transcript_history[total//2])
                if total > 1:
                    transcript_excerpts.append(metrics.transcript_history[-1])
            
            # Calculate mood progression
            mood_progression = "stable"
            if trajectory and len(trajectory) > 3:
                first_half = trajectory[:len(trajectory)//2]
                second_half = trajectory[len(trajectory)//2:]
                
                first_positive = sum(1 for _, mood, _ in first_half if mood == "positive")
                second_positive = sum(1 for _, mood, _ in second_half if mood == "positive")
                
                if second_positive > first_positive + 2:
                    mood_progression = "improving"
                elif first_positive > second_positive + 2:
                    mood_progression = "declining"
            
            prompt = f"""
You are an expert meeting analyst. Analyze this meeting and provide comprehensive insights.

MEETING PARTICIPANTS: Me and {participant_name}

EMOTIONAL DATA:
- Average Engagement: {stats['average_engagement']:.1f}/10
- Emotional Stability: {stats['emotional_stability']:.1f}/10
- Top Emotions: {', '.join([f'{e}: {s:.1f}' for e, s in sorted(avg_emotions.items(), key=lambda x: x[1], reverse=True)[:3]])}
- Meeting Duration: {stats['duration_minutes']:.1f} minutes
- Mood Progression: {mood_progression}

CONVERSATION EXCERPTS:
{chr(10).join([f"- {excerpt}" for excerpt in transcript_excerpts[:5]]) if transcript_excerpts else "- No transcript available"}

Please provide:

## MEETING MOOD ASSESSMENT
Brief assessment (2-3 sentences) of the overall emotional tone and participant's state throughout the meeting.

## KEY CONCLUSIONS
List 3-5 specific, actionable conclusions from this meeting based on emotional patterns and conversation flow.

## RELATIONSHIP ASSESSMENT
How is the relationship with {participant_name}? (1-2 sentences about rapport, trust, openness)

## NEXT STEPS & RECOMMENDATIONS
Provide 4-6 specific, actionable recommendations for:
1. Follow-up actions to take with {participant_name}
2. Topics to prepare for next interaction
3. Communication style adjustments needed
4. Opportunities to strengthen the relationship

## WHAT TO EXPECT NEXT
Based on the emotional trajectory and conversation, predict 2-3 likely scenarios or topics for the next interaction.

Format your response in clear markdown with the exact headings above.
Be specific, professional, and actionable. Focus on practical insights.
"""
            
            response = self.model.generate_content(prompt)
            ai_insights = response.text.strip()
            
            return ai_insights
            
        except Exception as e:
            print(f"Error generating AI insights: {e}")
            return """
## MEETING MOOD ASSESSMENT
Could not generate AI insights due to an error.

## KEY CONCLUSIONS
- Manual review of meeting metrics recommended

## NEXT STEPS & RECOMMENDATIONS
- Review emotion timeline charts
- Analyze engagement patterns
- Follow up based on conversation context
"""
