# Meet AI - AI-Powered Meeting Assistant 🤖

An intelligent meeting assistant that provides real-time conversation suggestions, emotion analysis, comprehensive profile analysis, and AI-powered meeting reports. Features authenticated LinkedIn scraping, multi-search engine fallback, and desktop audio capture.

**Version 0.3.0** - Major Update!

## Features ✨

### Core Features

- **🖥️ Desktop Audio Capture**: Listens to meeting audio from your system (Zoom, Teams, Google Meet), NOT microphone
- **😊 Emotion Analysis**: Real-time participant emotion analysis using Google Gemini AI
- **💡 Smart Suggestions**: Context-aware conversation suggestions based on personality and real-time analysis
- **📊 Meeting Metrics**: Tracks engagement, emotional trajectory, and conversation flow
- **👤 Persistent Profile Storage**: Profiles saved locally, never re-scraped unless you want to update
- **📈 AI-Powered Reports**: Comprehensive reports with mood assessment, conclusions, next steps, and predictions
- **🪟 Floating Window**: Transparent, always-on-top UI that doesn't interrupt your workflow

### NEW in v0.3.0 🎉

- **🔐 Authenticated LinkedIn Scraping**: Manual browser login or credential-based for full LinkedIn access
- **🔍 Multi-Search Engine**: Automatic fallback (DuckDuckGo → Bing → Yahoo → Direct platform search)
- **🧠 Comprehensive AI Profile Analysis**:
  - Big Five personality traits (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism)
  - Communication style analysis (tone, formality, language complexity)
  - Professional & personal interests identification
  - Social media presence detection (GitHub, Twitter, Medium, LinkedIn)
  - 8-10 strategic conversation topics with relevance scores
  - 5-7 personalized rapport-building tips
- **💾 Profile Persistence**: Profiles saved as JSON, loaded instantly if they exist
- **🎯 Meeting Briefings**: AI-generated pre-meeting briefings with key insights
- **📝 Enhanced Reports**: AI insights including mood, conclusions, relationship assessment, next steps

## Architecture 🏗️

```
meet-ai/
├── src/
│   ├── core/
│   │   ├── knowledge_base.py          # User profiles & meeting context with RAG
│   │   ├── profile_manager.py         # Orchestrates profile creation & storage
│   │   ├── profile_storage.py         # Persistent JSON storage for profiles
│   │   ├── profile_analyzer.py        # AI-powered comprehensive profile analysis
│   │   ├── linkedin_auth_scraper.py   # Authenticated LinkedIn scraping
│   │   ├── multi_search_engine.py     # Multi-engine search with fallback
│   │   ├── smart_scraper.py           # JavaScript-enabled web scraping
│   │   ├── desktop_audio_processor.py # Desktop/system audio capture
│   │   ├── audio_processor.py         # Legacy microphone audio (fallback)
│   │   ├── emotion_analyzer.py        # Emotion detection via Gemini
│   │   ├── suggestion_engine.py       # AI conversation suggestions
│   │   ├── metrics_tracker.py         # Meeting metrics tracking
│   │   ├── report_generator.py        # AI-powered report generation
│   │   ├── rag_engine.py              # RAG for knowledge retrieval
│   │   └── web_scraper.py             # Basic web scraping
│   ├── ui/
│   │   └── floating_window.py         # CustomTkinter floating UI
│   └── config.py                      # Configuration management
├── data/
│   ├── profiles/                      # Persistent profile storage (JSON)
│   └── chroma_db/                     # ChromaDB vector database
├── reports/                           # Generated meeting reports
├── USAGE_GUIDE.md                     # Comprehensive usage guide
└── main.py                            # Application entry point
```

## Requirements 📋

- Python 3.12+
- Windows 10/11 (for desktop audio capture via WASAPI loopback)
- Microsoft Edge browser (pre-installed on Windows)
- Internet connection (for speech recognition & Gemini API)
- Gemini API key (free tier available)

## Installation 🚀

### 1. Clone or Download the Project

```powershell
cd meet-ai
```

### 2. Install UV (if not already installed)

```powershell
pip install uv
```

### 3. Install Dependencies

```powershell
uv pip install -e .
```

This will install:

- `customtkinter` - Modern UI framework
- `google-generativeai` - Gemini AI
- `pyaudio` + `pyaudiowpatch` - Desktop audio capture
- `linkedin-scraper` - Authenticated LinkedIn scraping
- `selenium` - Browser automation
- `requests-html` - JavaScript-enabled web scraping
- `beautifulsoup4` - HTML parsing
- `chromadb` - Vector database for RAG
- `langchain` - RAG framework
- And more...

1. Get a free API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

## Usage 🎯

### Start the Application

```powershell
uv run python main.py
```

### Workflow

1. **Create Profile** (Optional but Recommended)

   - Enter participant name
   - Click "Create/Edit Profile"
   - Fill in details (role, company, interests, communication style, notes)
   - Save profile

2. **Start Meeting**

   - Enter participant name
   - Add meeting purpose (optional)
   - Click "Start Meeting"
   - The app will start listening to your microphone

3. **During Meeting**

   - View real-time emotion analysis
   - Get AI-powered conversation suggestions
   - The assistant learns from the conversation

4. **End Meeting**
   - Click "End Meeting & Generate Report"
   - View comprehensive report with:
     - Emotion timeline charts
     - Engagement graphs
     - Mood trajectory
     - Meeting statistics
     - Key insights

## Configuration ⚙️

Edit `src/config.py` to customize:

```python
# Audio settings
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHUNK_SIZE = 1024

# Gemini settings
GEMINI_MODEL = "gemini-1.5-flash"  # Free tier model
GEMINI_TEMPERATURE = 0.7

# UI settings
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 600
WINDOW_ALPHA = 0.9  # Transparency (0.0-1.0)

# Update intervals
EMOTION_UPDATE_INTERVAL = 5  # seconds
SUGGESTION_UPDATE_INTERVAL = 10  # seconds
```

## How It Works 🔍

### Audio Processing

- Uses **SpeechRecognition** library with Google's free speech-to-text API
- Continuously captures audio in background
- Transcribes speech in real-time

### Emotion Analysis

- Sends transcribed text to **Gemini AI**
- Analyzes 8 emotions: joy, sadness, anger, fear, surprise, neutral, interest, confusion
- Provides intensity ratings and overall mood

### Suggestion Engine

- Combines:
  - Recent conversation transcript
  - Current emotion state
  - Participant profile from knowledge base
  - Meeting context/purpose
- Generates 3-4 contextual suggestions using **Gemini AI**

### Metrics Tracking

- Tracks emotional timeline
- Calculates engagement scores
- Monitors conversation pace
- Measures emotional stability

### Report Generation

- Creates visualizations using **Matplotlib**:
  - Emotion timeline chart
  - Emotion distribution bar chart
  - Engagement over time
  - Mood trajectory
- Generates text summary with key insights
- Exports data as JSON

## CPU-Only Optimization 💻

This application is optimized for Intel i5 CPUs:

- Uses **Gemini 1.5 Flash** (lightweight, fast, free)
- Speech recognition via Google's cloud API (no local processing)
- Matplotlib backend set to non-interactive mode
- No heavy ML models running locally

## Data Privacy 🔒

- **Local Storage**: User profiles and meeting data stored locally in `data/` folder
- **Cloud Services Used**:
  - Google Speech Recognition (audio transcription)
  - Google Gemini API (emotion analysis & suggestions)
- **Audio**: Only transcribed text is sent to APIs, not raw audio
- **Reports**: Stored locally in `reports/` folder

## Troubleshooting 🔧

### Microphone Not Working

```powershell
# Test microphone access
uv run python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"
```

### PyAudio Installation Issues

- Make sure to download the correct wheel for your Python version and system architecture
- Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

### Gemini API Errors

- Verify API key is correct in `.env`
- Check you haven't exceeded free tier limits
- Free tier: 15 requests per minute

### Import Errors

```powershell
# Reinstall dependencies
uv pip install --force-reinstall -e .
```

## Development 🛠️

### Code Structure

- **Modular design**: Each component is independent
- **Type hints**: Full type annotations for better IDE support
- **Pydantic models**: For data validation
- **Threading**: Non-blocking UI updates

### Adding New Features

1. **New Emotion**: Add to `Config.TRACKED_EMOTIONS` in `config.py`
2. **Custom Prompts**: Modify prompts in `emotion_analyzer.py` or `suggestion_engine.py`
3. **UI Customization**: Edit `floating_window.py`
4. **New Metrics**: Extend `metrics_tracker.py`

## API Costs 💰

All APIs used are **FREE**:

- **Google Speech Recognition**: Free with usage limits
- **Gemini API**: Free tier (15 RPM, 1 million tokens/day)
- **matplotlib**: Open source, free

## Limitations ⚠️

- Requires internet connection
- Speech recognition accuracy depends on audio quality
- Gemini API rate limits (free tier)
- Currently supports English language only
- Best for 1-on-1 conversations

## Future Enhancements 🚀

- [ ] Multi-language support
- [ ] Speaker diarization (multiple speakers)
- [ ] Offline mode with local models
- [ ] Calendar integration
- [ ] Action item extraction
- [ ] Meeting transcription export
- [ ] Custom emotion categories
- [ ] Voice activity detection

## License 📄

This project is open source and available under the MIT License.

## Credits 🙏

- **CustomTkinter**: Modern UI framework
- **Google Gemini**: AI-powered analysis
- **SpeechRecognition**: Audio transcription
- **Matplotlib**: Data visualization

## Support 💬

For issues and questions:

1. Check the troubleshooting section
2. Review error messages in console
3. Verify all dependencies are installed correctly

---

**Note**: This tool is designed to assist, not replace human judgment. Always verify AI suggestions before acting on them.
