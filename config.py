"""
config.py — Central configuration for AI Interview Trainer Agent.
"""

APP_TITLE = "AI Interview Trainer Agent"
APP_ICON = "🎯"
APP_VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# IBM watsonx.ai credentials
# Set these via environment variables or replace the defaults below.
# ---------------------------------------------------------------------------
import os

WATSONX_API_KEY = os.getenv("WATSONX_API_KEY", "YOUR_WATSONX_API_KEY")
WATSONX_URL = os.getenv("WATSONX_URL", "https://au-syd.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "YOUR_PROJECT_ID")
MODEL_ID = os.getenv("WATSONX_MODEL_ID", "llama-3-3-70b-instruct")

# ---------------------------------------------------------------------------
# IBM Design Language colour tokens
# ---------------------------------------------------------------------------
IBM_COLORS = {
    "blue_60":      "#0f62fe",   # IBM Blue – primary interactive
    "blue_70":      "#0043ce",   # darker blue – hover / active
    "blue_10":      "#edf5ff",   # lightest blue – surface tint
    "cool_gray_10": "#f2f4f8",   # page background
    "cool_gray_20": "#dde1e7",   # card / panel border
    "cool_gray_60": "#697077",   # secondary text
    "cool_gray_100":"#121619",   # primary text
    "teal_40":      "#08bdba",   # accent – success / positive
    "green_40":     "#42be65",   # score-high
    "yellow_30":    "#f1c21b",   # score-medium / warning
    "red_50":       "#fa4d56",   # score-low / error
    "white":        "#ffffff",
    "purple_60":    "#8a3ffc",   # accent secondary
}

# ---------------------------------------------------------------------------
# Job role catalogue
# ---------------------------------------------------------------------------
JOB_ROLES = [
    "Software Engineer",
    "Frontend Developer",
    "Backend Developer",
    "Full-Stack Developer",
    "Data Scientist",
    "Machine Learning Engineer",
    "DevOps Engineer",
    "Cloud Architect",
    "Product Manager",
    "UX / UI Designer",
    "Data Analyst",
    "Cybersecurity Engineer",
    "Site Reliability Engineer",
    "Mobile Developer (iOS / Android)",
    "Technical Lead",
]

EXPERIENCE_LEVELS = ["Entry-level (0–2 yrs)", "Mid-level (3–5 yrs)", "Senior (6–10 yrs)", "Principal / Staff (10+ yrs)"]

INTERVIEW_TYPES = ["Technical", "Behavioural", "System Design", "Mixed"]

# ---------------------------------------------------------------------------
# Simulated interview questions (placeholder – no backend required)
# ---------------------------------------------------------------------------
SAMPLE_QUESTIONS: dict[str, list[str]] = {
    "Technical": [
        "Explain the difference between a stack and a queue.",
        "What is the time complexity of binary search?",
        "Describe how a hash map works internally.",
        "What is memoisation and when would you use it?",
        "Walk me through how you would optimise a slow SQL query.",
    ],
    "Behavioural": [
        "Tell me about a time you handled a tight deadline.",
        "Describe a situation where you disagreed with your manager.",
        "Give an example of when you showed initiative on a project.",
        "How do you prioritise tasks when everything feels urgent?",
        "Tell me about a failure and what you learned from it.",
    ],
    "System Design": [
        "Design a URL-shortening service like bit.ly.",
        "How would you build a real-time chat application?",
        "Design a scalable notification service.",
        "Walk me through the architecture of a ride-sharing app.",
        "How would you design a distributed key-value store?",
    ],
    "Mixed": [
        "Walk me through your most impactful project.",
        "How would you design a REST API for an e-commerce site?",
        "Describe your approach to code reviews.",
        "What is CAP theorem and why does it matter?",
        "Tell me about a time you improved system performance.",
    ],
}

# ---------------------------------------------------------------------------
# Results dashboard — mock score breakdown keys
# ---------------------------------------------------------------------------
SCORE_CATEGORIES = [
    "Communication",
    "Technical Depth",
    "Problem-solving",
    "Confidence",
    "Clarity & Structure",
]
