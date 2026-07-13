# 🎯 AI Interview Trainer Agent

An AI-powered Interview Preparation Platform built using **IBM watsonx.ai**, **IBM Cloud**, and **Streamlit**.

The application helps candidates prepare for technical and behavioral interviews by analyzing resumes, generating personalized interview questions, evaluating answers with AI, and providing detailed feedback with hiring recommendations.

---

# 🚀 Features

## 📄 Resume Analysis
- Upload PDF or TXT resume
- AI-powered resume summarization
- Automatic skill extraction
- Resume preview

## 🎯 Interview Configuration
- Select Job Role
- Select Experience Level
- Select Interview Type
- Choose Number of Questions

## 🤖 AI Interview
- AI-generated interview questions
- Technical Interview
- Behavioral Interview
- Mixed Interview
- Resume-based questions
- Role-specific questions

## 🧠 AI Answer Evaluation

Each answer is evaluated using IBM watsonx.ai.

For every question the system provides:

- ✅ Correct / Partially Correct / Incorrect
- 🎯 Score
- 💬 Technical Feedback
- 🗣 Communication Feedback
- 💡 Improvement Suggestions
- 📘 Ideal Answer

## 📊 Performance Dashboard

The dashboard provides:

- Overall Score
- Communication Score
- Technical Score
- Problem Solving Score
- Confidence Score
- Clarity Score
- Interview Summary
- Strengths
- Weaknesses
- Hiring Recommendation

---

# ☁ IBM Cloud Services Used

- IBM Cloud
- IBM watsonx.ai
- IBM watsonx.ai Runtime
- IBM Foundation Models
- IBM Prompt Lab

---

# 🛠 Tech Stack

- Python
- Streamlit
- IBM watsonx.ai
- IBM Foundation Models
- PyPDF2
- HTML
- CSS

---

# 📁 Project Structure

```
AI-Interview-Trainer-Agent
│
├── .streamlit
│   └── config.toml
│
├── app.py
├── config.py
├── interview_agent.py
├── resume_parser.py
├── requirements.txt
├── README.md
└── assets/
```

---

# ⚙ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/AI-Interview-Trainer-Agent.git
```

Move into the project

```bash
cd AI-Interview-Trainer-Agent
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

Application will open at

```
http://localhost:8501

https://ai-interview-trainer-agent.streamlit.app
```

---

# 🔐 Configuration

Set the following environment variables before running the project:

```text
WATSONX_API_KEY
WATSONX_PROJECT_ID
WATSONX_URL
WATSONX_MODEL_ID
```
---

# 🔄 Application Workflow

```
Home
        │
        ▼
Resume Upload
        │
        ▼
Resume Analysis
        │
        ▼
Skill Extraction
        │
        ▼
Interview Configuration
        │
        ▼
AI Interview Questions
        │
        ▼
Candidate Answers
        │
        ▼
AI Evaluation
        │
        ▼
Results Dashboard
```

---

# 📸 Screenshots

- Home Page
![alt text](image.png),![alt text](image-1.png)
- Resume Upload
![alt text](image-2.png),![alt text](image-3.png)
- Resume Summary
- Configure Interview
![alt text](image-4.png),![alt text](image-5.png)
- Interview Session
![alt text](image-6.png),![alt text](image-7.png)
- AI Evaluation
![alt text](image-8.png)
- Results Dashboard
![alt text](image-9.png),![alt text](image-10.png),![alt text](image-11.png)
![alt text](image-12.png),![alt text](image-13.png)
---

# 🎯 Key Features

- AI Resume Analysis
- Resume Skill Extraction
- Personalized Interview Questions
- Technical Interview Support
- Behavioral Interview Support
- AI Answer Evaluation
- Correctness Detection
- Ideal Answer Generation
- Hiring Recommendation
- Modern IBM Carbon Inspired UI
- Responsive Design

---

# 🌟 Future Enhancements

- Voice Interview
- Video Interview
- Face Expression Analysis
- HR Dashboard
- Multi-language Support
- ATS Resume Scoring
- Resume Builder
- Mock Coding Interview
- AI Career Advisor

---

# 👨‍💻 Developer

**Ayush Raj Kushwaha**

B.Tech Computer Science Engineering

IBM SkillsBuild Internship Project

---

# 📄 License

This project is developed for learning and academic purposes as part of the **IBM SkillsBuild Internship Program**.

MIT License
