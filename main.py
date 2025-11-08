"""
Meet AI - AI-powered meeting assistant with emotion analysis.

This application helps you during meetings by:
- Analyzing emotions from audio transcripts
- Providing real-time conversation suggestions
- Tracking meeting metrics
- Generating comprehensive meeting reports
"""
import sys
import os
from pathlib import Path
import uuid
from datetime import datetime
from tkinter import messagebox
import webbrowser

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import Config
from src.core.knowledge_base import KnowledgeBase, UserProfile, MeetingContext
from src.core.profile_manager import ProfileManager
from src.core.desktop_audio_processor import DesktopAudioProcessor
from src.core.emotion_analyzer import EmotionAnalyzer
from src.core.suggestion_engine import SuggestionEngine
from src.core.metrics_tracker import MetricsTracker
from src.core.report_generator import ReportGenerator
from src.ui.floating_window import FloatingWindow


class MeetAIApp:
    """Main application orchestrator."""
    
    def __init__(self):
        """Initialize the application."""
        # Validate configuration
        try:
            Config.validate()
        except ValueError as e:
            messagebox.showerror("Configuration Error", str(e))
            sys.exit(1)
        
        # Initialize components
        self.knowledge_base = KnowledgeBase()
        self.profile_manager = ProfileManager()
        self.emotion_analyzer = EmotionAnalyzer()
        self.suggestion_engine = SuggestionEngine()
        self.report_generator = ReportGenerator()
        
        # Meeting state
        self.current_meeting_id = None
        self.current_participant = None
        self.metrics_tracker = None
        self.audio_processor = None
        
        # Create UI
        self.ui = FloatingWindow()
        self.ui.on_start_meeting = self.start_meeting
        self.ui.on_end_meeting = self.end_meeting
        self.ui.on_create_profile = self.create_or_edit_profile
        
        # Transcription buffer
        self.transcript_buffer = []
        self.last_emotion_update = datetime.now()
        self.last_suggestion_update = datetime.now()
    
    def create_or_edit_profile(self, participant_name: str, auto_scrape: bool = False,
                               linkedin_url: str = None, company: str = None):
        """
        Create or edit a user profile using the new ProfileManager.
        
        Args:
            participant_name: Name of participant
            auto_scrape: Whether to auto-scrape web information
            linkedin_url: LinkedIn profile URL (for auto-scraping)
            company: Company name (for better search)
        """
        if auto_scrape:
            # Check if profile already exists
            if self.profile_manager.profile_exists(participant_name):
                result = messagebox.askyesno(
                    "Profile Exists",
                    f"A profile for {participant_name} already exists.\n\n"
                    f"Would you like to re-scrape and update it?"
                )
                if not result:
                    messagebox.showinfo("Profile Loaded", f"Using existing profile for {participant_name}")
                    return
            
            # Auto-populate using new system
            try:
                profile_data, status = self.profile_manager.create_comprehensive_profile(
                    name=participant_name,
                    email=self.ui.email_entry.get().strip() or None,
                    company=company,
                    linkedin_url=linkedin_url,
                    force_rescrape=False,
                    use_linkedin_auth=True
                )
                
                if status == "profile_loaded":
                    messagebox.showinfo("Profile Loaded", 
                        f"Profile for {participant_name} loaded from storage!\n\n"
                        f"Last updated: {profile_data.get('last_updated', 'Unknown')[:10]}")
                elif status == "profile_created":
                    topics = profile_data.get('conversation_topics', [])[:3]
                    topic_titles = [t.get('topic', 'N/A') for t in topics] if topics else []
                    
                    messagebox.showinfo("Success", 
                        f"Profile for {participant_name} created!\n\n"
                        f"Company: {profile_data.get('company', 'Not found')}\n"
                        f"Interests: {', '.join(profile_data.get('interests', [])[:3]) or 'Not found'}\n"
                        f"Conversation topics: {len(topics)}\n\n"
                        f"✅ Profile saved for future use!")
                        
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create profile: {str(e)}")
                print(f"Profile creation error: {e}")
                import traceback
                traceback.print_exc()
        else:
            # Manual profile creation (keep existing code)
            existing_profile = self.knowledge_base.get_profile(participant_name)
            result = self.ui.show_profile_dialog(existing_profile)
            
            if result:
                # Extract data from dialog
                name = participant_name
                role = result['role'].get().strip()
                company = result['company'].get().strip()
                interests_text = result['interests'].get().strip()
                interests = [i.strip() for i in interests_text.split(',')] if interests_text else []
                comm_style = result['communication_style'].get().strip()
                notes = result['notes'].get("1.0", "end").strip()
                
                # Create profile
                profile = UserProfile(
                    name=name,
                    role=role if role else None,
                    company=company if company else None,
                    interests=interests,
                    communication_style=comm_style if comm_style else None,
                    notes=notes
                )
                
                # Save profile
                self.knowledge_base.add_profile(profile)
                messagebox.showinfo("Success", f"Profile for {name} saved successfully!")
    
    def start_meeting(self, participant_name: str, meeting_purpose: str = ""):
        """Start a new meeting."""
        try:
            # Generate meeting ID
            self.current_meeting_id = f"meeting_{uuid.uuid4().hex[:8]}"
            self.current_participant = participant_name
            
            # Initialize metrics tracker
            self.metrics_tracker = MetricsTracker()
            
            # Create meeting context
            meeting_context = MeetingContext(
                meeting_id=self.current_meeting_id,
                participant_name=participant_name,
                purpose=meeting_purpose if meeting_purpose else None
            )
            self.knowledge_base.create_meeting_context(meeting_context)
            
            # Initialize desktop audio processor
            self.audio_processor = DesktopAudioProcessor(callback=self.on_audio_transcribed)
            
            # Start listening
            try:
                self.audio_processor.start_listening()
                self.ui.update_status("Listening to desktop audio...", "green")
            except Exception as e:
                self.ui.update_status(f"Audio error: {str(e)}", "red")
                messagebox.showerror("Audio Error", 
                    "Could not start desktop audio capture.\n\n"
                    f"Error: {str(e)}")
                return
            
            # Initial suggestions
            self._update_suggestions()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start meeting: {str(e)}")
            self.ui.update_status("Error starting meeting", "red")
    
    def on_audio_transcribed(self, text: str):
        """Handle transcribed audio text."""
        if not text or not text.strip():
            return
        
        print(f"Transcribed: {text}")
        
        # Add to transcript buffer
        self.transcript_buffer.append(text)
        
        # Add to metrics
        if self.metrics_tracker:
            self.metrics_tracker.add_transcript(text, speaker="other")
        
        # Add to suggestion engine history
        self.suggestion_engine.add_to_history(text, speaker="other")
        
        # Update emotion analysis periodically
        now = datetime.now()
        if (now - self.last_emotion_update).total_seconds() >= Config.EMOTION_UPDATE_INTERVAL:
            self._update_emotions(text)
            self.last_emotion_update = now
        
        # Update suggestions periodically
        if (now - self.last_suggestion_update).total_seconds() >= Config.SUGGESTION_UPDATE_INTERVAL:
            self._update_suggestions()
            self.last_suggestion_update = now
    
    def _update_emotions(self, text: str):
        """Update emotion analysis."""
        try:
            # Analyze emotions
            emotion_data = self.emotion_analyzer.analyze_emotion(text)
            
            # Update metrics
            if self.metrics_tracker:
                self.metrics_tracker.add_emotion_data(emotion_data)
                engagement = self.metrics_tracker.calculate_engagement_score(emotion_data)
            
            # Update UI
            emotion_summary = self.emotion_analyzer.get_emotion_summary(emotion_data)
            self.ui.update_emotion(emotion_summary)
            
        except Exception as e:
            print(f"Error updating emotions: {e}")
    
    def _update_suggestions(self):
        """Update conversation suggestions."""
        try:
            # Get recent transcript
            recent_text = " ".join(self.transcript_buffer[-5:]) if self.transcript_buffer else ""
            
            if not recent_text:
                return
            
            # Get latest emotion data
            emotion_data = {}
            if self.metrics_tracker and self.metrics_tracker.emotion_timeline:
                emotion_data = self.metrics_tracker.emotion_timeline[-1][1]
            
            # Get knowledge context
            knowledge_context = self.knowledge_base.get_context_summary(self.current_participant)
            
            # Get meeting context
            meeting_context_obj = self.knowledge_base.get_meeting_context(self.current_meeting_id)
            meeting_context = meeting_context_obj.purpose if meeting_context_obj else None
            
            # Generate suggestions
            suggestions = self.suggestion_engine.generate_suggestions(
                recent_transcript=recent_text,
                emotion_data=emotion_data,
                knowledge_context=knowledge_context,
                meeting_context=meeting_context
            )
            
            # Update UI
            self.ui.update_suggestions(suggestions)
            
        except Exception as e:
            print(f"Error updating suggestions: {e}")
    
    def end_meeting(self):
        """End the current meeting and generate report."""
        try:
            # Stop audio processing
            if self.audio_processor:
                self.audio_processor.stop_listening()
            
            # Generate report
            if self.metrics_tracker and self.current_meeting_id:
                report_path = self.report_generator.generate_report(
                    meeting_id=self.current_meeting_id,
                    participant_name=self.current_participant,
                    metrics=self.metrics_tracker,
                    knowledge_base=self.knowledge_base
                )
                
                # Show success message
                result = messagebox.askyesno(
                    "Meeting Ended",
                    f"Meeting report generated!\n\nLocation: {report_path}\n\nOpen report folder?",
                )
                
                if result:
                    # Open report folder
                    webbrowser.open(f"file:///{report_path}")
            
            # Reset state
            self.current_meeting_id = None
            self.current_participant = None
            self.metrics_tracker = None
            self.audio_processor = None
            self.transcript_buffer = []
            
            self.ui.update_status("Ready to start", "gray")
            self.ui.update_emotion("--")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to end meeting: {str(e)}")
    
    def run(self):
        """Run the application."""
        self.ui.run()


def main():
    """Main entry point."""
    print("=" * 50)
    print("Meet AI - AI Meeting Assistant")
    print("=" * 50)
    print()
    print("Starting application...")
    print(f"Data directory: {Config.DATA_DIR}")
    print(f"Reports directory: {Config.REPORTS_DIR}")
    print()
    
    # Check for API key
    if not Config.GEMINI_API_KEY:
        print("⚠️  WARNING: GEMINI_API_KEY not found!")
        print("Please create a .env file with your Gemini API key.")
        print("Get your free API key from: https://makersuite.google.com/app/apikey")
        print()
    
    app = MeetAIApp()
    app.run()


if __name__ == "__main__":
    main()
