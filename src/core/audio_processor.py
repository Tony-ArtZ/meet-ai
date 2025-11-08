"""Audio processing module for real-time audio capture and transcription."""
import queue
import threading
from typing import Callable, Optional
import speech_recognition as sr

from src.config import Config


class AudioProcessor:
    """Handles audio capture and speech-to-text conversion."""
    
    def __init__(self, callback: Optional[Callable[[str], None]] = None):
        """
        Initialize the audio processor.
        
        Args:
            callback: Function to call with transcribed text
        """
        self.recognizer = sr.Recognizer()
        # Optimize recognizer settings for better speech detection
        self.recognizer.energy_threshold = 300  # Lower threshold for better sensitivity
        self.recognizer.dynamic_energy_threshold = True  # Adapt to ambient noise
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 0.8  # Shorter pause = more responsive
        self.recognizer.phrase_threshold = 0.3  # Min seconds of speaking audio
        self.recognizer.non_speaking_duration = 0.5  # Seconds of silence to consider phrase complete
        
        self.microphone = None
        self.callback = callback
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.listen_thread = None
        
        # Adjust for ambient noise on initialization
        self._initialize_microphone()
    
    def _initialize_microphone(self):
        """Initialize and calibrate the microphone."""
        try:
            self.microphone = sr.Microphone(sample_rate=Config.AUDIO_SAMPLE_RATE)
            with self.microphone as source:
                print("Calibrating microphone for ambient noise... Please wait.")
                # Longer calibration for better noise adaptation
                self.recognizer.adjust_for_ambient_noise(source, duration=2.5)
                print(f"Microphone calibrated. Energy threshold: {self.recognizer.energy_threshold}")
        except Exception as e:
            print(f"Error initializing microphone: {e}")
            self.microphone = None
    
    def _audio_callback(self, recognizer, audio):
        """Callback for continuous audio processing."""
        try:
            # Use Google Speech Recognition with explicit language
            text = recognizer.recognize_google(audio, language='en-US', show_all=False)
            if text and len(text.strip()) > 0 and self.callback:
                self.callback(text)
                print(f"[Microphone] Transcribed: {text}")
        except sr.UnknownValueError:
            # Speech was unintelligible - this is normal
            pass
        except sr.RequestError as e:
            print(f"Could not request results from speech recognition service; {e}")
        except Exception as e:
            print(f"Error in audio processing: {e}")
    
    def start_listening(self):
        """Start continuous audio listening."""
        if not self.microphone:
            raise RuntimeError("Microphone not initialized")
        
        if self.is_listening:
            return
        
        self.is_listening = True
        # Increased phrase_time_limit for better capture of longer sentences
        self.stop_listening_func = self.recognizer.listen_in_background(
            self.microphone, 
            self._audio_callback,
            phrase_time_limit=15  # Allow longer phrases
        )
        print(f"Started listening to audio... Energy threshold: {self.recognizer.energy_threshold}")
        print(f"Dynamic threshold enabled: {self.recognizer.dynamic_energy_threshold}")
    
    def stop_listening(self):
        """Stop continuous audio listening."""
        if self.is_listening and self.stop_listening_func:
            self.stop_listening_func(wait_for_stop=False)
            self.is_listening = False
            print("Stopped listening to audio.")
    
    def listen_once(self) -> Optional[str]:
        """
        Listen for a single utterance and return the transcribed text.
        
        Returns:
            Transcribed text or None if failed
        """
        if not self.microphone:
            return None
        
        try:
            with self.microphone as source:
                print("Listening...")
                # Quick ambient adjustment before listening
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=15)
                
            print("Processing audio...")
            text = self.recognizer.recognize_google(audio, language='en-US')
            return text
        except sr.WaitTimeoutError:
            print("No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            print("Speech was unintelligible")
            return None
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def set_callback(self, callback: Callable[[str], None]):
        """Set or update the callback function for transcribed text."""
        self.callback = callback
