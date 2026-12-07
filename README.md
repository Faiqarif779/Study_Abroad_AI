# 🌍 Study Abroad AI

### An AI-powered scholarship guidance and study-abroad planning platform

Study Abroad AI is a Python-based application designed to help students explore international scholarship opportunities, evaluate their academic readiness, and organize their study-abroad preparation journey.

The platform combines Large Language Models (LLMs), a structured scholarship catalog, and student profile management to provide personalized guidance.

**Live Demo:** https://faiq-studyabroadai.streamlit.app/

**Source Code:** https://github.com/Faiqarif779/Study_Abroad_AI

---

## ✨ Features

- **Student Profile Management:** Store academic, financial, and career information.
- **AI Scholarship Analyzer:** Generate personalized scholarship-readiness assessments.
- **Personalized Roadmap:** Generate structured preparation plans based on student profiles.
- **Scholarship Discovery:** Explore and filter scholarship opportunities.
- **Country Comparison:** Compare selected study destinations.
- **AI Scholarship Advisor:** Ask questions about scholarships and studying abroad.
- **Application Tracker:** Organize scholarship applications and their progress.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Groq API | LLM integration |
| SQLite | Data storage |
| Pandas | Data handling |
| JSON | Scholarship and country data |

## 🧠 AI Capabilities

The application uses an LLM to provide:

- Student profile analysis
- Scholarship preparation guidance
- Personalized roadmap generation
- Conversational scholarship assistance

AI-generated information should be independently verified using official scholarship and university sources.

## 📁 Project Structure

```text
Study_Abroad_AI/
├── streamlit_app.py
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── groq_client.py
│   ├── ai_services.py
│   └── database.py
├── data/
│   ├── scholarships.json
│   └── countries.json
└── storage/
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Faiqarif779/Study_Abroad_AI.git
cd Study_Abroad_AI
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API credentials

Create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

Never commit API keys or secrets to GitHub.

### 4. Run the application

```bash
streamlit run streamlit_app.py
```

## 🔐 Security and Data

- API credentials should be stored in environment variables or Streamlit Secrets.
- Do not commit private credentials or personal database files.
- This project is an MVP and should not be used to store sensitive personal information in a public deployment without proper authentication and user-data isolation.

## 🗺️ Future Improvements

- Retrieval-Augmented Generation (RAG) for scholarship information.
- Verified scholarship data with official source references.
- User authentication and individual student accounts.
- Persistent cloud database.
- Automated scholarship deadline monitoring.
- Automated testing and improved error handling.

## ⚠️ Disclaimer

Study Abroad AI is an educational guidance tool. It does not guarantee scholarship eligibility, admission, or funding. Users should verify all requirements and deadlines through official sources.

## 👨‍💻 Developer

Developed as an independent AI application project to explore Generative AI, LLM integration, Python development, and practical scholarship guidance.

**GitHub:** [@Faiqarif779](https://github.com/Faiqarif779)

## 📸 Application Screenshots

### Dashboard
<img width="1731" height="800" alt="image" src="https://github.com/user-attachments/assets/bc363326-6965-4ad9-b2a6-3bcde4c2e39c" />

### Student Profile
<img width="1731" height="800" alt="image" src="https://github.com/user-attachments/assets/46d76ee8-157a-430c-a589-7cfe981210b8" />
<img width="1731" height="800" alt="image" src="https://github.com/user-attachments/assets/0d6cee20-9dd7-4e8d-bf54-d997f989286a" />

### AI Advisor
<img width="1731" height="800" alt="image" src="https://github.com/user-attachments/assets/fd419040-7cdf-442e-961b-ab9238222b30" />

### Personalized Roadmap
<img width="1731" height="800" alt="image" src="https://github.com/user-attachments/assets/c70af42a-7dff-46ec-9e83-2fc1a5ecaa6e" />




