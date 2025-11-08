# Meet-AI System Architecture v0.3.0

## 🏗️ High-Level Architecture

```
┌────────────────────────────────────────────────────────────────────────────────┐
│                           MEET-AI SYSTEM ARCHITECTURE                          │
│                        Intelligent Meeting Assistant Platform                   │
└────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              PRESENTATION LAYER                                 │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────────────────────┐  │
│  │                     CustomTkinter Floating Window UI                      │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │  │
│  │  │  Profile   │  │  Meeting   │  │  Real-time │  │   Report   │        │  │
│  │  │  Manager   │  │  Controls  │  │ Suggestions │  │   Viewer   │        │  │
│  │  └────────────┘  └────────────┘  └────────────┘  └────────────┘        │  │
│  │         │                │                │                │             │  │
│  │         └────────────────┴────────────────┴────────────────┘             │  │
│  │                              Event Bus                                    │  │
│  └──────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────┬──────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────────────┐
│                           APPLICATION ORCHESTRATION LAYER                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────────────┐    │
│  │                        MeetAIApp (main.py)                             │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                │    │
│  │  │   Meeting    │  │   Profile    │  │    Report    │                │    │
│  │  │ Orchestrator │←→│ Coordinator  │←→│  Generator   │                │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                │    │
│  │         │                  │                  │                        │    │
│  │         ├──────────────────┼──────────────────┘                        │    │
│  │         │                  │                                           │    │
│  │         ▼                  ▼                                           │    │
│  │  ┌──────────────┐  ┌──────────────┐                                   │    │
│  │  │   Metrics    │  │   Emotion    │                                   │    │
│  │  │   Tracker    │  │   Analyzer   │                                   │    │
│  │  └──────────────┘  └──────────────┘                                   │    │
│  └────────────────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────┬──────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────────────┐
│                            CORE BUSINESS LOGIC LAYER                            │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐    │
│  │                      PROFILE INTELLIGENCE SUBSYSTEM                    │    │
│  ├───────────────────────────────────────────────────────────────────────┤    │
│  │  ┌──────────────────┐         ┌──────────────────┐                   │    │
│  │  │ ProfileManager   │────────▶│ ProfileStorage   │                   │    │
│  │  │ (Orchestrator)   │         │  (JSON Store)    │                   │    │
│  │  └─────────┬────────┘         └──────────────────┘                   │    │
│  │            │                                                           │    │
│  │            ├───────────┬──────────────┬──────────────┐               │    │
│  │            ▼           ▼              ▼              ▼               │    │
│  │  ┌──────────────┐ ┌─────────┐ ┌──────────────┐ ┌─────────────┐    │    │
│  │  │   LinkedIn   │ │  Multi  │ │    Smart     │ │   Profile   │    │    │
│  │  │     Auth     │ │ Search  │ │   Scraper    │ │  Analyzer   │    │    │
│  │  │   Scraper    │ │ Engine  │ │  (requests-  │ │  (Gemini)   │    │    │
│  │  │  (selenium)  │ │(DDG/Bing│ │    html)     │ │             │    │    │
│  │  └──────────────┘ │ /Yahoo) │ └──────────────┘ └─────────────┘    │    │
│  │                    └─────────┘                                       │    │
│  └───────────────────────────────────────────────────────────────────────┤    │
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐    │
│  │                    AUDIO PROCESSING SUBSYSTEM                          │    │
│  ├───────────────────────────────────────────────────────────────────────┤    │
│  │  ┌──────────────────────────────────────────────────────────────┐    │    │
│  │  │           DesktopAudioProcessor (Primary)                     │    │    │
│  │  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │    │    │
│  │  │  │ PyAudioWPatch│→│    Speech    │→│  Transcript  │       │    │    │
│  │  │  │  (WASAPI     │  │ Recognition  │  │    Queue     │       │    │    │
│  │  │  │  Loopback)   │  │   (Google)   │  │              │       │    │    │
│  │  │  └──────────────┘  └──────────────┘  └──────────────┘       │    │    │
│  │  └──────────────────────────────────────────────────────────────┘    │    │
│  │  ┌──────────────────────────────────────────────────────────────┐    │    │
│  │  │           AudioProcessor (Fallback)                           │    │    │
│  │  │  ┌──────────────┐  ┌──────────────┐                          │    │    │
│  │  │  │   PyAudio    │→│    Speech    │                          │    │    │
│  │  │  │ (Microphone) │  │ Recognition  │                          │    │    │
│  │  │  └──────────────┘  └──────────────┘                          │    │    │
│  │  └──────────────────────────────────────────────────────────────┘    │    │
│  └───────────────────────────────────────────────────────────────────────┤    │
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐    │
│  │                 KNOWLEDGE & INTELLIGENCE SUBSYSTEM                     │    │
│  ├───────────────────────────────────────────────────────────────────────┤    │
│  │  ┌────────────────────────────────────────────────────────────┐       │    │
│  │  │              Knowledge Base (Central Hub)                  │       │    │
│  │  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │       │    │
│  │  │  │    User      │  │   Meeting    │  │  Historical  │    │       │    │
│  │  │  │  Profiles    │  │   Context    │  │    Data      │    │       │    │
│  │  │  │  (Pydantic)  │  │  (Pydantic)  │  │              │    │       │    │
│  │  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │       │    │
│  │  │         └─────────────────┴─────────────────┘             │       │    │
│  │  │                           │                                │       │    │
│  │  │                           ▼                                │       │    │
│  │  │                    ┌──────────────┐                        │       │    │
│  │  │                    │  RAG Engine  │                        │       │    │
│  │  │                    │  (ChromaDB)  │                        │       │    │
│  │  │                    │   Vector DB  │                        │       │    │
│  │  │                    └──────────────┘                        │       │    │
│  │  └────────────────────────────────────────────────────────────┘       │    │
│  │                                                                         │    │
│  │  ┌────────────────────────────────────────────────────────────┐       │    │
│  │  │              AI Analysis Engine (Gemini 2.0)               │       │    │
│  │  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │       │    │
│  │  │  │   Emotion    │  │  Suggestion  │  │    Report    │    │       │    │
│  │  │  │   Analyzer   │  │    Engine    │  │   Generator  │    │       │    │
│  │  │  └──────────────┘  └──────────────┘  └──────────────┘    │       │    │
│  │  │         │                  │                  │            │       │    │
│  │  │         └──────────────────┴──────────────────┘            │       │    │
│  │  │                           │                                │       │    │
│  │  │                  ┌────────▼────────┐                       │       │    │
│  │  │                  │  Gemini API     │                       │       │    │
│  │  │                  │  (Flash 2.0)    │                       │       │    │
│  │  │                  └─────────────────┘                       │       │    │
│  │  └────────────────────────────────────────────────────────────┘       │    │
│  └───────────────────────────────────────────────────────────────────────┘    │
│                                                                                 │
│  ┌───────────────────────────────────────────────────────────────────────┐    │
│  │                      METRICS & ANALYTICS SUBSYSTEM                     │    │
│  ├───────────────────────────────────────────────────────────────────────┤    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │    │
│  │  │   Metrics    │→│   Emotion    │→│  Engagement  │               │    │
│  │  │   Tracker    │  │   Timeline   │  │    Score     │               │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘               │    │
│  └───────────────────────────────────────────────────────────────────────┘    │
└──────────────────────────────────┬──────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────────────┐
│                          DATA ACCESS & PERSISTENCE LAYER                         │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐                   │
│  │  Profile JSON  │  │   ChromaDB     │  │  Meeting JSON  │                   │
│  │    Storage     │  │  Vector Store  │  │    Storage     │                   │
│  │ data/profiles/ │  │ data/chroma_db/│  │    data/       │                   │
│  └────────────────┘  └────────────────┘  └────────────────┘                   │
│  ┌────────────────┐  ┌────────────────┐                                        │
│  │    Reports     │  │  Visualizations│                                        │
│  │   (Markdown)   │  │     (PNG)      │                                        │
│  │   reports/     │  │   reports/     │                                        │
│  └────────────────┘  └────────────────┘                                        │
└──────────────────────────────────┬──────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────────────┐
│                           EXTERNAL SERVICES LAYER                               │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐                   │
│  │ Google Gemini  │  │    LinkedIn    │  │  Search Engine │                   │
│  │  API (AI)      │  │   (Selenium)   │  │ (DDG/Bing/     │                   │
│  │                │  │                │  │  Yahoo)        │                   │
│  └────────────────┘  └────────────────┘  └────────────────┘                   │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐                   │
│  │    GitHub      │  │     Medium     │  │    Google      │                   │
│  │      API       │  │   (Scraping)   │  │  Speech API    │                   │
│  └────────────────┘  └────────────────┘  └────────────────┘                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Architecture

### 1. Profile Creation Flow

```
User Input → ProfileManager
    │
    ├─→ Check ProfileStorage (JSON)
    │   └─→ If exists: Load & Return
    │
    ├─→ LinkedIn Auth Scraper
    │   ├─→ Manual Login (Selenium Edge)
    │   ├─→ Scrape Profile Data
    │   └─→ Extract: name, headline, experience, education, skills
    │
    ├─→ Multi-Search Engine
    │   ├─→ Try DuckDuckGo
    │   ├─→ Fallback: Bing
    │   ├─→ Fallback: Yahoo
    │   └─→ Fallback: Direct (GitHub, Medium)
    │
    ├─→ Smart Scraper (requests-html)
    │   ├─→ Render JavaScript
    │   ├─→ Extract Content
    │   └─→ Detect Social Media
    │
    ├─→ Profile Analyzer (Gemini AI)
    │   ├─→ Personality Analysis (Big Five)
    │   ├─→ Communication Style
    │   ├─→ Interests & Dislikes
    │   ├─→ Social Presence
    │   ├─→ Conversation Topics (8-10)
    │   └─→ Rapport Tips (5-7)
    │
    ├─→ RAG Engine (ChromaDB)
    │   ├─→ Vectorize Content
    │   ├─→ Store Embeddings
    │   └─→ Index for Retrieval
    │
    └─→ ProfileStorage.save()
        └─→ JSON File (data/profiles/{name}.json)
```

### 2. Meeting Execution Flow

```
Start Meeting Button
    │
    ├─→ Load Profile (ProfileStorage/KnowledgeBase)
    │
    ├─→ Create Meeting Context
    │   ├─→ Meeting ID
    │   ├─→ Participant Name
    │   └─→ Purpose
    │
    ├─→ Initialize Desktop Audio
    │   ├─→ Find WASAPI Loopback Device
    │   ├─→ Start Audio Capture (PyAudioWPatch)
    │   └─→ Stream to Speech Recognition
    │
    └─→ Real-time Processing Loop
        │
        ├─→ Audio Chunk
        │   └─→ Google Speech Recognition
        │       └─→ Transcript Text
        │
        ├─→ Emotion Analysis (every 5s)
        │   ├─→ Send transcript to Gemini
        │   ├─→ Analyze 8 emotions
        │   ├─→ Update Metrics Tracker
        │   └─→ Display in UI
        │
        ├─→ Suggestion Engine (every 10s)
        │   ├─→ Get recent transcript
        │   ├─→ Get emotion state
        │   ├─→ Query RAG (ChromaDB)
        │   ├─→ Retrieve profile insights
        │   ├─→ Send to Gemini
        │   └─→ Generate 3-4 suggestions
        │
        └─→ Update UI
            ├─→ Emotion Display
            ├─→ Suggestions List
            └─→ Status Indicator
```

### 3. Report Generation Flow

```
End Meeting Button
    │
    ├─→ Stop Audio Capture
    │
    ├─→ Collect Meeting Data
    │   ├─→ Full Transcript
    │   ├─→ Emotion Timeline
    │   ├─→ Engagement Scores
    │   └─→ Metrics
    │
    ├─→ AI Analysis (Gemini)
    │   ├─→ Mood Assessment
    │   ├─→ Key Conclusions
    │   ├─→ Relationship Assessment
    │   ├─→ Next Steps
    │   └─→ Predictions
    │
    ├─→ Generate Visualizations (Matplotlib)
    │   ├─→ Emotion Timeline Chart
    │   ├─→ Emotion Distribution
    │   ├─→ Engagement Graph
    │   └─→ Mood Trajectory
    │
    ├─→ Create Report Files
    │   ├─→ report.md (Markdown)
    │   ├─→ data.json (Raw Data)
    │   └─→ *.png (Charts)
    │
    └─→ Save to reports/{meeting_id}/
        └─→ Open in Browser
```

## 🧩 Component Details

### ProfileManager (Orchestrator)

**Responsibilities:**

- Coordinate all profile operations
- Manage authentication flow
- Handle multi-source data aggregation
- Persist profiles to storage

**Dependencies:**

- ProfileStorage (JSON I/O)
- LinkedInAuthScraper (LinkedIn data)
- MultiSearchEngine (web search)
- SmartScraper (content extraction)
- ProfileAnalyzer (AI analysis)

**Key Methods:**

```python
profile_exists(name) → bool
get_profile(name) → Dict
create_comprehensive_profile(name, email, company, linkedin_url) → (Dict, str)
linkedin_login(email, password, manual) → bool
```

### LinkedInAuthScraper

**Responsibilities:**

- Authenticate with LinkedIn
- Scrape detailed profile data
- Handle login sessions
- Extract structured data

**Features:**

- Manual browser login (visible Edge)
- Credential-based login (automated)
- Robust error handling
- Session persistence

**Data Extracted:**

- Name, headline, location, about
- Experience (5 most recent)
- Education (3 most recent)
- Skills (top 10)

### MultiSearchEngine

**Responsibilities:**

- Multi-engine search with fallback
- Handle rate limits & blocks
- Aggregate results
- Direct platform searches

**Search Order:**

1. DuckDuckGo (primary)
2. Bing (fallback #1)
3. Yahoo (fallback #2)
4. GitHub (direct)
5. Medium (direct)

**Features:**

- Automatic URL fixing
- Result deduplication
- Source tracking
- Timeout handling

### ProfileAnalyzer (AI Engine)

**Responsibilities:**

- Comprehensive personality analysis
- Communication style inference
- Interest & value extraction
- Conversation topic generation
- Rapport strategy creation

**AI Models Used:**

- Gemini 2.0 Flash Exp

**Analysis Components:**

1. **Personality Traits (Big Five)**

   - Openness (1-10)
   - Conscientiousness (1-10)
   - Extraversion (1-10)
   - Agreeableness (1-10)
   - Neuroticism (1-10)

2. **Communication Style**

   - Tone (formal/casual/friendly)
   - Language complexity
   - Self-presentation
   - Buzzword usage

3. **Interests & Dislikes**

   - Professional interests
   - Personal interests
   - Core values
   - Red flags

4. **Social Presence**

   - Platform detection
   - Visibility level
   - Content creator status
   - Professional image

5. **Conversation Topics**

   - 8-10 strategic topics
   - Relevance scores
   - Risk levels
   - Opening lines

6. **Rapport Tips**
   - 5-7 personalized strategies
   - Do's and don'ts
   - Conversation style matching

### DesktopAudioProcessor

**Responsibilities:**

- Capture desktop/system audio
- Real-time transcription
- Audio preprocessing
- Error handling

**Technical Details:**

- Uses PyAudioWPatch (WASAPI loopback)
- Windows-specific implementation
- Fallback to microphone if unavailable
- Google Speech Recognition API

**Audio Pipeline:**

```
System Audio → WASAPI Loopback → PyAudioWPatch →
Audio Chunks → Speech Recognition → Transcript Text → Callback
```

### RAG Engine (ChromaDB)

**Responsibilities:**

- Vector storage & retrieval
- Semantic search
- Context augmentation
- Knowledge persistence

**Features:**

- Sentence-transformers embeddings
- Similarity search
- Metadata filtering
- Collection management

**Use Cases:**

- Store profile insights
- Retrieve relevant context
- Augment AI prompts
- Historical reference

### Suggestion Engine

**Responsibilities:**

- Generate conversation suggestions
- Context-aware recommendations
- Real-time updates
- Personality-aligned advice

**Input Sources:**

1. Recent transcript (last 5 messages)
2. Current emotion state
3. Profile insights (from RAG)
4. Meeting context
5. Conversation history

**AI Prompt Structure:**

```
System: You are an expert conversation advisor...
Context: {participant_profile}
Recent conversation: {transcript}
Current emotion: {emotion_data}
Meeting purpose: {purpose}
Generate: 3-4 actionable suggestions
```

### Report Generator

**Responsibilities:**

- Comprehensive meeting reports
- AI-powered insights
- Data visualization
- Multi-format export

**Report Sections:**

1. Meeting metadata (time, duration, participant)
2. Full transcript
3. Emotion timeline (chart)
4. Engagement metrics
5. AI insights (mood, conclusions, next steps)
6. Predictions & recommendations

**Visualization Types:**

- Line charts (emotion over time)
- Bar charts (emotion distribution)
- Area charts (engagement)
- Annotated timelines

## 🔐 Security & Privacy Architecture

### Data Flow Security

```
User Input → Local Processing → Encrypted Storage
                   ↓
            External APIs (HTTPS)
                   ↓
            Anonymized Data Only
```

### Privacy Layers

1. **Local Storage**

   - All profiles: `data/profiles/*.json`
   - All meetings: `data/*.json`
   - All reports: `reports/*/`
   - No cloud sync

2. **API Communication**

   - HTTPS only
   - API keys in `.env` (not committed)
   - Minimal data sent
   - No audio sent (only transcripts)

3. **Browser Automation**

   - Local Edge browser
   - No credential storage
   - Session-based auth
   - User-controlled login

4. **Vector Database**
   - Local ChromaDB
   - No external sync
   - Encrypted at rest (optional)

## 📊 Performance Characteristics

### Latency Targets

- **Profile Creation**: 2-3 minutes (one-time)
- **Profile Loading**: <1 second (cached)
- **Audio Transcription**: ~3 seconds per chunk
- **Emotion Analysis**: ~2 seconds (every 5s)
- **Suggestion Generation**: ~3 seconds (every 10s)
- **Report Generation**: ~10 seconds

### Resource Usage

- **Memory**: ~500MB (with ChromaDB)
- **Disk**: ~50MB per profile, ~10MB per meeting
- **Network**: ~1MB per AI request
- **CPU**: <10% average (i5 CPU)

### Scalability

- **Profiles**: Unlimited (JSON storage)
- **Meetings**: Unlimited (local storage)
- **Concurrent Users**: 1 (desktop app)
- **API Rate Limits**: 15 req/min (Gemini free tier)

## 🔧 Technology Stack

### Frontend

- **UI Framework**: CustomTkinter 5.2+
- **Graphics**: Matplotlib 3.7+
- **Layout**: Grid + Pack layouts

### Backend

- **Language**: Python 3.12+
- **AI/ML**: Google Gemini 2.0 Flash Exp
- **Audio**: PyAudio, PyAudioWPatch
- **Speech**: Google Speech Recognition

### Data Layer

- **Vector DB**: ChromaDB 0.4+
- **RAG**: LangChain 0.1+
- **Storage**: JSON files
- **Validation**: Pydantic 2.0+

### Web Scraping

- **Browser**: Selenium + Edge WebDriver
- **Scraping**: requests-html, BeautifulSoup4
- **LinkedIn**: linkedin-scraper package
- **Search**: DuckDuckGo, Bing, Yahoo APIs

### DevOps

- **Package Manager**: uv (fast pip alternative)
- **Environment**: .env for secrets
- **Config**: Python config.py

## 🚀 Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Windows 10/11 Desktop                      │
│  ┌───────────────────────────────────────────────────┐ │
│  │              Meet-AI Application                  │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  Python 3.12+ Virtual Environment (.venv)  │ │ │
│  │  │  ┌───────────┐  ┌───────────┐             │ │ │
│  │  │  │  main.py  │  │  src/     │             │ │ │
│  │  │  └───────────┘  └───────────┘             │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  Local Storage (data/, reports/)           │ │ │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐ │ │ │
│  │  │  │ Profiles │  │ ChromaDB │  │ Reports  │ │ │ │
│  │  │  │   JSON   │  │  Vector  │  │   MD+PNG │ │ │ │
│  │  │  └──────────┘  └──────────┘  └──────────┘ │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  Edge Browser (Selenium)                    │ │ │
│  │  │  ┌──────────────────────────────────────┐  │ │ │
│  │  │  │  LinkedIn Authentication & Scraping  │  │ │ │
│  │  │  └──────────────────────────────────────┘  │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────┘ │
│              ↕ HTTPS (TLS 1.3)                         │
│  ┌───────────────────────────────────────────────────┐ │
│  │  External APIs (Cloud Services)                   │ │
│  │  • Google Gemini AI                               │ │
│  │  • Google Speech Recognition                      │ │
│  │  • Search Engines (DDG, Bing, Yahoo)              │ │
│  └───────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## 🎯 Design Patterns & Principles

### Architectural Patterns

1. **Layered Architecture**

   - Presentation → Application → Business Logic → Data Access

2. **Orchestrator Pattern**

   - ProfileManager coordinates all profile operations
   - MeetAIApp orchestrates meeting flow

3. **Strategy Pattern**

   - MultiSearchEngine: fallback strategies
   - AudioProcessor: desktop vs microphone

4. **Repository Pattern**

   - ProfileStorage: abstract data access
   - ChromaDB: vector storage abstraction

5. **Observer Pattern**
   - UI callbacks for async updates
   - Event-driven emotion/suggestion updates

### SOLID Principles

- **Single Responsibility**: Each class has one job
- **Open/Closed**: Extensible via inheritance
- **Liskov Substitution**: Audio processors interchangeable
- **Interface Segregation**: Small, focused interfaces
- **Dependency Inversion**: Depend on abstractions

### Code Quality

- **Type Hints**: Full type annotations
- **Validation**: Pydantic models
- **Error Handling**: Try-except with logging
- **Modularity**: Independent, reusable components
- **Documentation**: Docstrings for all public methods

---

**Version**: 0.3.0  
**Last Updated**: 2025-11-07  
**Architecture By**: Meet-AI Team
