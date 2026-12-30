
# ✦ Job Finder AI Agent

**Discover opportunities. Unlock your potential.**

An intelligent AI-powered career assistant combining
Agentic AI, Retrieval-Augmented Generation (RAG),
real-time job discovery and personalized resume analysis.

![Python](https://img.shields.io/badge/Python-3.14-3776AB)
![LangChain](https://img.shields.io/badge/LangChain-Agentic_AI-1C3C3C)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![LangGraph](https://img.shields.io/badge/LangGraph-Memory-6366F1)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B)
![Version](https://img.shields.io/badge/Version-1.0.1-22D3EE)

## 🌐 Live Demo

Experience the Job Finder AI Agent live on Streamlit Cloud.

[![Launch App](https://img.shields.io/badge/Launch-Live_Application-FF4B4B?logo=streamlit&logoColor=white)](https://job-finder-ai-agent.streamlit.app/)

## 📌 Project Overview

Job Finder AI Agent is an intelligent career assistant
designed to simplify job discovery and resume analysis
through natural language conversations.

Unlike traditional keyword-based job search platforms,
the application combines LLM-powered reasoning, dynamic
tool selection, semantic retrieval and conversational
memory to provide personalized career assistance.

## 🚀 Key Features

| Feature | Description |
|---|---|
| Intelligent Job Search | Discover jobs through natural language |
| Resume Analysis | Extract professional strengths and skills |
| Smart Job Matching | Discover opportunities based on resume context |
| Remote Opportunities | Explore remote job listings |
| Relevance Scoring | Filter and rank retrieved job opportunities |
| Agentic AI | Dynamic tool selection using LangChain |
| RAG Pipeline | Semantic retrieval from uploaded resumes |
| Conversation Memory | Context-aware conversations using LangGraph |
| Responsive UI | Custom Streamlit interface with HTML and CSS |

## 🖥️ Application Screenshots

### Welcome Screen

![Welcome Screen](assets/screenshots/welcome-screen.png)

### AI-Powered Resume Analysis

![Resume Analysis](assets/screenshots/resume-analysis.png)

### Intelligent Job Search

![Job Search](assets/screenshots/job-search.png)

### Smart Job Matching

![Smart Job Matching](assets/screenshots/smart-job-matching.png)

## 🧠 System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit UI]
    B --> C[LangChain AI Agent]
    C <--> D[Google Gemini LLM]
    C <--> E[LangGraph Memory]

    C --> F[Job Search Tool]
    C --> G[Resume Retriever Tool]

    F --> H[Arbeitnow API]
    H --> I[Job Filtering]
    I --> J[Relevance Scoring]
    J --> C

    G <--> K[In-Memory Vector Store]

    C --> L[AI Generated Response]
    L --> B

    style C fill:#6366F1,color:#fff
    style D fill:#0891B2,color:#fff
    style B fill:#1E293B,color:#fff
```

## 📄 Resume Analysis — RAG Pipeline

```mermaid
flowchart TD
    A[Resume PDF] --> B[PyPDF Loader]
    B --> C[Text Chunking]
    C --> D[Gemini Embeddings]
    D --> E[In-Memory Vector Store]

    F[User Query] --> G[Resume Retriever]
    E --> G
    G --> H[Relevant Resume Context]
    H --> I[LangChain AI Agent]
    I --> J[Personalized Response]

    style D fill:#6366F1,color:#fff
    style E fill:#0891B2,color:#fff
    style I fill:#6366F1,color:#fff
```

### RAG Configuration

| Parameter | Configuration |
|---|---|
| Document format | PDF |
| Chunk size | 700 |
| Chunk overlap | 100 |
| Embedding model | gemini-embedding-001 |
| Vector store | InMemoryVectorStore |
| Retrieval strategy | Similarity search |
| Retrieved chunks | Top 3 |

## 🔍 Job Search Workflow

```mermaid
flowchart TD
    A[User Request] --> B[AI Agent]
    B --> C[Structured Search Parameters]
    C --> D[Arbeitnow API]
    D --> E[Job Filtering]
    E --> F[Relevance Scoring]
    F --> G[Relevant Job Results]
    G --> H[AI Generated Recommendations]

    style B fill:#6366F1,color:#fff
    style F fill:#0891B2,color:#fff
```

The AI agent identifies relevant search parameters,
including job title, location, experience, remote
preferences and technical skills.

Retrieved job listings are filtered and scored before
being provided to the language model.


## ⚡ API Reliability and Performance

The application implements several mechanisms to improve
API reliability and reduce unnecessary network requests.

| Feature | Implementation |
|---|---|
| API Response Caching | 15-minute TTL |
| Rate Limit Protection | Shared cooldown mechanism |
| Retry-After Support | Dynamic cooldown duration |
| Default Cooldown | 300 seconds |
| Request Timeout | 30 seconds |
| Thread Safety | Threading Lock |
| Error Handling | Structured API error responses |

Successful API responses are cached and reused across
user sessions within the same server process.

This reduces redundant API requests while maintaining
independent job filtering and relevance scoring for
each user.

The application also handles HTTP 429, connection
failures and request timeouts gracefully.

Job availability remains dependent on the external
API and its rate limits.


## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | Agent orchestration and tool calling |
| Google Gemini | Large language model |
| Gemini Embeddings | Semantic vector embeddings |
| LangGraph | Conversation memory |
| Streamlit | Interactive application interface |
| Arbeitnow API | Job discovery |
| PyPDF | PDF document processing |
| Pydantic | Structured input validation |
| HTML & CSS | Custom UI and responsive design |
| Python Dotenv | Environment configuration |

## 📂 Project Structure

```text
job-finder-ai-agent/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   ├── favicon.png
│   ├── style.css
│   └── screenshots/
│       ├── welcome-screen.png
│       ├── resume-analysis.png
│       ├── job-search.png
│       └── smart-job-matching.png
│
├── app.py
├── agent.py
├── config.py
├── job_tools.py
├── resume_tools.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.14 (local development version)
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Dharmendra-prasad/job-finder-ai-agent.git
cd job-finder-ai-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file using `.env.example` as a reference.

```env
GOOGLE_API_KEY=your_google_api_key_here
```

Generate your API key from
[Google AI Studio](https://aistudio.google.com/apikey).

Never commit your actual API key to GitHub.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the application in your browser using the local
URL displayed in the terminal.

## 💬 Example Prompts

### Job Discovery

- Find remote Python developer jobs.
- Find AI Engineer opportunities in Berlin.
- Find jobs requiring SQL and Power BI skills.

### Resume Analysis

- Analyze my resume and summarize my professional strengths.
- Identify my technical skills and professional experience.
- Suggest suitable career roles based on my resume.

### Smart Job Matching

- Find suitable jobs based on my resume.
- Recommend remote opportunities matching my technical skills.

## 🔒 Security and Privacy

- API credentials are managed through environment variables.
- Sensitive configuration files are excluded from Git.
- Uploaded resumes are processed using temporary files.
- Temporary resume files are deleted after processing.
- Resume embeddings are maintained in memory.
- Conversation history is not permanently stored.
- Resume content may be transmitted to Google Gemini APIs
  for embeddings and AI-generated responses.

Avoid uploading confidential or sensitive documents
to the public demonstration.

## ⚠️ Current Limitations

- Job availability depends on the Arbeitnow API.
- Job search is limited to configured pagination and result limits.
- Relevance scoring uses rule-based matching.
- Conversation memory is session-based.
- AI-generated recommendations may require verification.
- Application availability depends on hosting and API quotas.

## 🗺️ Development Roadmap

### Phase 1 — Version 1.0.0

- [x] LangChain AI agent
- [x] Gemini LLM integration
- [x] Job search API integration
- [x] Job filtering and relevance scoring
- [x] Resume analysis using RAG
- [x] Semantic embeddings and retrieval
- [x] Conversational memory
- [x] Responsive Streamlit UI
- [x] Custom application branding
- [x] GitHub documentation
- [ ] Public cloud deployment

### Phase 2 — Planned Enhancements

- [ ] Multiple job search API integrations
- [ ] Advanced semantic job matching
- [ ] Resume-to-job compatibility scoring
- [ ] Skill gap analysis
- [ ] API caching and performance optimization
- [ ] Persistent conversation history
- [ ] Advanced error handling and monitoring

## 👨‍💻 About the Developer

### Dharmendra Kumar Prasad

**Software Engineer | Business Intelligence | Generative AI**

Software Engineer with 4+ years of professional experience
in Business Intelligence, Data Analytics, SQL, Python,
Power BI and Qlik Sense.

Passionate about building intelligent applications that
combine data analytics, automation, Generative AI and
Agentic AI.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/dharmendra-kumar-prasad-608358152/)

## ⭐ Support

If you find this project interesting or useful,
consider giving the repository a star.

---

**Designed & Developed by Dharmendra Kumar Prasad**

Job Finder AI Agent · Version 1.0.0
