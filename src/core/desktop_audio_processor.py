"""Desktop audio capture module for capturing system/meeting audio (not microphone)."""
import threading
import time
from typing import Callable, Optional
import speech_recognition as sr

try:
    # PyAudioWPatch allows capturing Windows audio loopback
    import pyaudiowpatch as pyaudio
    HAS_PYAUDIOWPATCH = True
except ImportError:
    # Fallback to regular pyaudio
    import pyaudio
    HAS_PYAUDIOWPATCH = False

from src.config import Config


class DesktopAudioProcessor:
    """Captures desktop/system audio (not microphone) for meeting transcription."""
    
    def __init__(self, callback: Optional[Callable[[str], None]] = None):
        """
        Initialize the desktop audio processor.
        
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
        
        self.callback = callback
        self.is_listening = False
        self.listen_thread = None
        self.should_stop = False
        
        # Audio stream settings
        self.audio = pyaudio.PyAudio()
        self.loopback_device_index = None
        self.stream = None
        
        # Find loopback device
        self._find_loopback_device()
    
    def _find_loopback_device(self):
        """Find Windows audio loopback device (WASAPI)."""
        try:
            if not HAS_PYAUDIOWPATCH:
                print("WARNING: pyaudiowpatch not installed. Desktop audio capture may not work.")
                print("Install with: uv pip install pyaudiowpatch")
                return
            
            # Look for default loopback device
            try:
                # Get default WASAPI info
                wasapi_info = self.audio.get_host_api_info_by_type(pyaudio.paWASAPI)
                default_speakers = self.audio.get_device_info_by_index(
                    wasapi_info["defaultOutputDevice"]
                )
                
                # Check if loopback is available
                if default_speakers["isLoopbackDevice"]:
                    self.loopback_device_index = wasapi_info["defaultOutputDevice"]
                    print(f"Found loopback device: {default_speakers['name']}")
                else:
                    # Find loopback device manually
                    for i in range(self.audio.get_device_count()):
                        dev_info = self.audio.get_device_info_by_index(i)
                        if dev_info.get("isLoopbackDevice", False):
                            self.loopback_device_index = i
                            print(f"Found loopback device: {dev_info['name']}")
                            break
                            
            except Exception as e:
                print(f"Could not find WASAPI loopback device: {e}")
                print("Falling back to default input device (may capture microphone)")
                
        except Exception as e:
            print(f"Error finding loopback device: {e}")
    
    def _capture_audio_chunk(self, duration: int = 8) -> Optional[sr.AudioData]:
        """
        Capture a chunk of desktop audio.
        
        Args:
            duration: Seconds to record (increased to 8 for better capture)
            
        Returns:
            AudioData object or None
        """
        if not HAS_PYAUDIOWPATCH or self.loopback_device_index is None:
            # Fallback to microphone
            print("Using microphone as fallback (pyaudiowpatch not available)")
            try:
                with sr.Microphone() as source:
                    # Quick ambient noise adjustment
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=15)
                    return audio
            except Exception as e:
                print(f"Error capturing microphone audio: {e}")
                return None
        
        try:
            # Open loopback stream
            default_speakers = self.audio.get_device_info_by_index(self.loopback_device_index)
            
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=int(default_speakers["maxInputChannels"]),
                rate=int(default_speakers["defaultSampleRate"]),
                frames_per_buffer=1024,
                input=True,
                input_device_index=self.loopback_device_index,
            )
            
            # Record audio
            frames = []
            sample_rate = int(default_speakers["defaultSampleRate"])
            chunk_size = 1024
            num_chunks = int(sample_rate / chunk_size * duration)
            
            for _ in range(num_chunks):
                if self.should_stop:
                    break
                try:
                    data = stream.read(chunk_size, exception_on_overflow=False)
                    frames.append(data)
                except Exception as e:
                    print(f"Error reading audio chunk: {e}")
                    break
            
            stream.stop_stream()
            stream.close()
            
            # Convert to AudioData
            audio_data = b''.join(frames)
            audio = sr.AudioData(audio_data, sample_rate, 2)  # 2 bytes per sample (16-bit)
            
            return audio
            
        except Exception as e:
            print(f"Error capturing desktop audio: {e}")
            return None
    
    def _listen_loop(self):
        """Continuous listening loop."""
        print("Started listening to desktop audio...")
        print(f"Energy threshold: {self.recognizer.energy_threshold}, Dynamic: {self.recognizer.dynamic_energy_threshold}")
        consecutive_failures = 0
        max_failures = 5
        empty_transcripts = 0
        
        while self.is_listening and not self.should_stop:
            try:
                # Capture audio chunk with longer duration
                audio = self._capture_audio_chunk(duration=8)
                
                if audio is None:
                    consecutive_failures += 1
                    if consecutive_failures >= max_failures:
                        print(f"Too many audio capture failures ({max_failures}). Stopping.")
                        break
                    time.sleep(0.5)
                    continue
                
                # Reset failure counter
                consecutive_failures = 0
                
                # Transcribe with multiple attempts if needed
                try:
                    text = self.recognizer.recognize_google(audio, language='en-US', show_all=False)
                    if text and len(text.strip()) > 0:
                        empty_transcripts = 0
                        if self.callback:
                            self.callback(text)
                        print(f"[Desktop Audio] Transcribed: {text}")
                    else:
                        empty_transcripts += 1
                        if empty_transcripts % 5 == 0:
                            print(f"[Desktop Audio] No speech detected in last {empty_transcripts} attempts")
                except sr.UnknownValueError:
                    # No speech detected - this is normal
                    empty_transcripts += 1
                    if empty_transcripts % 10 == 0:
                        print(f"[Desktop Audio] Listening... (no speech detected in last {empty_transcripts} attempts)")
                        print(f"Current energy threshold: {self.recognizer.energy_threshold}")
                except sr.RequestError as e:
                    print(f"Speech recognition API error: {e}")
                    time.sleep(2)  # Wait before retrying after API error
                except Exception as e:
                    print(f"Transcription error: {e}")
                
                # Small delay to prevent CPU overuse
                time.sleep(0.1)
                
            except Exception as e:
                print(f"Error in listen loop: {e}")
                consecutive_failures += 1
                if consecutive_failures >= max_failures:
                    break
                time.sleep(1)
        
        self.is_listening = False
        print("Stopped listening to desktop audio.")
    
    def start_listening(self):
        """Start continuous desktop audio listening."""
        if self.is_listening:
            print("Already listening")
            return
        
        self.is_listening = True
        self.should_stop = False
        
        # Start listening thread
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
    
    def stop_listening(self):
        """Stop continuous audio listening."""
        if not self.is_listening:
            return
        
        self.should_stop = True
        self.is_listening = False
        
        # Wait for thread to finish
        if self.listen_thread and self.listen_thread.is_alive():
            self.listen_thread.join(timeout=2)
        
        print("Desktop audio capture stopped.")
    
    def set_callback(self, callback: Callable[[str], None]):
        """Set or update the callback function for transcribed text."""
        self.callback = callback
    
    def __del__(self):
        """Cleanup."""
        try:
            if self.stream:
                self.stream.close()
            if self.audio:
                self.audio.terminate()
        except:
            pass
