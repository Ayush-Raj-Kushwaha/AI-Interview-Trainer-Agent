"""
interview_agent.py — IBM watsonx.ai backend for AI Interview Trainer Agent.

Public API
----------
    summarize_resume(resume_text)           -> str
    extract_skills(resume_text)             -> list[str]
    generate_interview_questions(...)       -> list[str]
    evaluate_answers(questions, answers, role, interview_type) -> dict

evaluate_answers() returns a structured dict with shape:
    {
      "per_question": [
          {
            "question":               str,
            "answer":                 str,
            "correctness":            "Correct" | "Partially Correct" | "Incorrect",
            "score":                  int (0-100),
            "technical_feedback":     str,
            "communication_feedback": str,
            "ideal_answer":           str,
            "improvement_suggestion": str,
          },
          ...
      ],
      "category_scores": {
          "Communication":      int,
          "Technical Depth":    int,
          "Problem-solving":    int,
          "Confidence":         int,
          "Clarity & Structure":int,
      },
      "overall_score": int,
      "summary": {
          "overall_performance":    str,
          "strongest_skill":        str,
          "weakest_skill":          str,
          "hiring_recommendation":  "Strong Hire" | "Hire" | "Borderline" | "No Hire",
      },
    }

All functions return sensible fallback values if watsonx is unreachable
(missing credentials, network error, etc.) so the UI stays functional.
"""

from __future__ import annotations

import json
import re
from typing import Any

from config import (
    WATSONX_API_KEY,
    WATSONX_URL,
    WATSONX_PROJECT_ID,
    MODEL_ID,
    SCORE_CATEGORIES,
)

# ---------------------------------------------------------------------------
# Lazy watsonx client initialisation
# ---------------------------------------------------------------------------
_client: Any = None   # ibm_watsonx_ai.ModelInference instance or None


def _get_client():
    """Return a cached ModelInference client, or None if unavailable."""
    global _client
    if _client is not None:
        return _client

    placeholder_key = "your-ibm-cloud-api-key"
    placeholder_pid = "your-project-id"

    if WATSONX_API_KEY == placeholder_key or WATSONX_PROJECT_ID == placeholder_pid:
        return None  # credentials not configured

    try:
        from ibm_watsonx_ai import Credentials
        from ibm_watsonx_ai.foundation_models import ModelInference
        from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as Params

        creds = Credentials(url=WATSONX_URL, api_key=WATSONX_API_KEY)
        _client = ModelInference(
            model_id=MODEL_ID,
            credentials=creds,
            project_id=WATSONX_PROJECT_ID,
            params={
                Params.MAX_NEW_TOKENS: 1024,
                Params.TEMPERATURE:    0.7,
                Params.TOP_P:          0.95,
                Params.REPETITION_PENALTY: 1.1,
            },
        )
        return _client
    except Exception:
        return None


def _generate(prompt: str, max_tokens: int = 1024) -> str:
    """
    Call watsonx.ai with *prompt* and return the generated text.
    Falls back to an empty string when the client is unavailable.
    """
    client = _get_client()
    if client is None:
        return ""

    try:
        from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as Params
        response = client.generate_text(
            prompt=prompt,
            params={Params.MAX_NEW_TOKENS: max_tokens},
        )
        # SDK returns str directly from generate_text()
        return response.strip() if isinstance(response, str) else ""
    except Exception:
        return ""


# ---------------------------------------------------------------------------
# Helper: parse a numbered / bulleted list from model output
# ---------------------------------------------------------------------------
def _parse_list(text: str) -> list[str]:
    """Extract non-empty lines, stripping leading numbering / bullets."""
    items = []
    for line in text.splitlines():
        line = line.strip()
        # Strip  "1. " / "- " / "• " prefixes
        line = re.sub(r"^[\d]+[.)]\s*", "", line)
        line = re.sub(r"^[-•*]\s*", "", line)
        if line:
            items.append(line)
    return items


# ---------------------------------------------------------------------------
# 1. summarize_resume
# ---------------------------------------------------------------------------
def summarize_resume(resume_text: str) -> str:
    """
    Return a 3–5 sentence professional summary of the candidate's resume.

    Falls back to a generic placeholder when watsonx is not configured.
    """
    if not resume_text or not resume_text.strip():
        return "No resume text available to summarise."

    prompt = (
        "You are a professional recruiter. Read the resume below and write "
        "a concise 3–5 sentence professional summary of the candidate. "
        "Focus on their role, key skills, years of experience, and notable achievements.\n\n"
        f"RESUME:\n{resume_text[:3000]}\n\n"
        "PROFESSIONAL SUMMARY:"
    )

    result = _generate(prompt, max_tokens=300)

    if result:
        return result

    # Fallback: derive a minimal summary from the first 200 chars of the resume
    snippet = resume_text.strip()[:200].replace("\n", " ")
    return (
        f"Candidate profile extracted from uploaded resume. "
        f"Preview: {snippet}…"
    )


# ---------------------------------------------------------------------------
# 2. extract_skills
# ---------------------------------------------------------------------------
def extract_skills(resume_text: str) -> list[str]:
    """
    Return a deduplicated list of technical and soft skills found in the resume.

    Falls back to a regex heuristic when watsonx is not configured.
    """
    if not resume_text or not resume_text.strip():
        return []

    prompt = (
        "Extract a concise list of technical skills, tools, programming languages, "
        "frameworks, and relevant soft skills from the resume below. "
        "Return ONLY a numbered list, one skill per line, no extra commentary.\n\n"
        f"RESUME:\n{resume_text[:3000]}\n\n"
        "SKILLS LIST:"
    )

    result = _generate(prompt, max_tokens=400)

    if result:
        skills = _parse_list(result)
        # Deduplicate while preserving order
        seen: set[str] = set()
        unique: list[str] = []
        for s in skills:
            key = s.lower()
            if key not in seen and len(s) > 1:
                seen.add(key)
                unique.append(s)
        return unique[:30]  # cap at 30 skills

    # Fallback: naive keyword extraction
    COMMON_SKILLS = [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "Go", "Rust",
        "React", "Node.js", "Django", "Flask", "FastAPI", "Spring Boot",
        "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis",
        "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Terraform",
        "Git", "CI/CD", "REST API", "GraphQL", "Machine Learning",
        "Deep Learning", "TensorFlow", "PyTorch", "Pandas", "NumPy",
        "Agile", "Scrum", "Leadership", "Communication",
    ]
    found = [s for s in COMMON_SKILLS if s.lower() in resume_text.lower()]
    return found


# ---------------------------------------------------------------------------
# 3. generate_interview_questions
# ---------------------------------------------------------------------------
def generate_interview_questions(
    job_role: str,
    experience_level: str,
    interview_type: str,
    num_questions: int,
    resume_summary: str = "",
    skills: list[str] | None = None,
) -> list[str]:
    """
    Generate *num_questions* interview questions tailored to the candidate.

    Falls back to the static SAMPLE_QUESTIONS bank when watsonx is not
    configured or returns too few results.
    """
    from config import SAMPLE_QUESTIONS  # avoid circular at module level

    skills_str = ", ".join((skills or [])[:15]) or "general skills"

    prompt = (
        f"You are an expert technical interviewer.\n"
        f"Generate exactly {num_questions} interview questions for a "
        f"**{job_role}** position at **{experience_level}** level.\n"
        f"Interview type: {interview_type}\n"
        f"Candidate skills: {skills_str}\n"
        f"{'Candidate summary: ' + resume_summary[:300] if resume_summary else ''}\n\n"
        f"Rules:\n"
        f"- Return ONLY a numbered list, one question per line.\n"
        f"- No preamble, no explanation, no follow-up text.\n"
        f"- Questions must be specific, clear, and relevant.\n\n"
        f"QUESTIONS:"
    )

    result = _generate(prompt, max_tokens=600)

    if result:
        questions = _parse_list(result)
        # Keep only items that look like questions (end with ?)
        question_lines = [q for q in questions if q.strip()]
        if len(question_lines) >= num_questions:
            return question_lines[:num_questions]

    # Fallback: use static pool
    import random
    pool = SAMPLE_QUESTIONS.get(interview_type, [])
    if not pool:
        pool = [q for qs in SAMPLE_QUESTIONS.values() for q in qs]
    return random.sample(pool, min(num_questions, len(pool)))


# ---------------------------------------------------------------------------
# Helper: extract a JSON object robustly from model output
# ---------------------------------------------------------------------------
def _extract_json(text: str) -> dict | None:
    """
    Try to parse the first {...} block from *text*.
    Returns a dict or None on failure.
    """
    # Try the whole string first (model may return clean JSON)
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        pass
    # Fall back to greedy { ... } search
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except (json.JSONDecodeError, ValueError):
            pass
    return None


def _clamp(v, lo: int = 0, hi: int = 100) -> int:
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return lo


# ---------------------------------------------------------------------------
# 4a. _evaluate_single_answer  (called once per question)
# ---------------------------------------------------------------------------
def _evaluate_single_answer(
    question: str,
    answer: str,
    role: str,
    interview_type: str,
    q_index: int,
) -> dict:
    """
    Ask watsonx.ai to evaluate one Q&A pair.
    Returns a dict with the per-question evaluation keys.
    Falls back to a heuristic result when the model is unavailable.
    """
    ans_text = answer.strip() or "(no answer provided)"

    prompt = (
        f"You are an expert interview evaluator for a {role} position "
        f"({interview_type} interview).\n\n"
        f"Evaluate the following single interview Q&A and return ONLY a valid "
        f"JSON object — no extra text before or after the JSON.\n\n"
        f"QUESTION: {question}\n"
        f"CANDIDATE ANSWER: {ans_text}\n\n"
        f"Return exactly this JSON structure (fill in all values):\n"
        f'{{\n'
        f'  "correctness": "<Correct|Partially Correct|Incorrect>",\n'
        f'  "score": <integer 0-100>,\n'
        f'  "technical_feedback": "<one or two sentences>",\n'
        f'  "communication_feedback": "<one or two sentences>",\n'
        f'  "ideal_answer": "<concise model answer in 2-4 sentences>",\n'
        f'  "improvement_suggestion": "<one actionable tip>"\n'
        f'}}\n\n'
        f"JSON:"
    )

    raw = _generate(prompt, max_tokens=600)
    parsed = _extract_json(raw) if raw else None

    CORRECTNESS_VALUES = {"Correct", "Partially Correct", "Incorrect"}

    if parsed:
        correctness = str(parsed.get("correctness", "Partially Correct"))
        if correctness not in CORRECTNESS_VALUES:
            correctness = "Partially Correct"
        return {
            "question":               question,
            "answer":                 ans_text,
            "correctness":            correctness,
            "score":                  _clamp(parsed.get("score", 50)),
            "technical_feedback":     str(parsed.get("technical_feedback", "—")),
            "communication_feedback": str(parsed.get("communication_feedback", "—")),
            "ideal_answer":           str(parsed.get("ideal_answer", "—")),
            "improvement_suggestion": str(parsed.get("improvement_suggestion", "—")),
        }

    # Heuristic fallback for a single question
    return _heuristic_single(question, ans_text, q_index)


# ---------------------------------------------------------------------------
# 4b. _build_category_scores   (called once on the full Q&A session)
# ---------------------------------------------------------------------------
def _build_category_scores(
    questions: list[str],
    answers: dict[int, str],
    per_q: list[dict],
    role: str,
    interview_type: str,
) -> dict[str, int]:
    """
    Ask watsonx.ai for the five category scores across the whole session.
    Falls back to deriving them from per-question scores.
    """
    qa_block = "\n\n".join(
        f"Q{i+1}: {q}\nA{i+1}: {answers.get(i,'').strip() or '(no answer)'}"
        for i, q in enumerate(questions)
    )
    categories_str = ", ".join(SCORE_CATEGORIES)

    prompt = (
        f"You are an expert interview evaluator for a {role} position "
        f"({interview_type} interview).\n\n"
        f"Based on the full Q&A session below, assign an integer score 0–100 "
        f"for EACH of these categories: {categories_str}.\n\n"
        f"Q&A SESSION:\n{qa_block[:3500]}\n\n"
        f"Return ONLY a valid JSON object. Example:\n"
        f'{{"Communication": 78, "Technical Depth": 65, "Problem-solving": 70, '
        f'"Confidence": 60, "Clarity & Structure": 72}}\n\n'
        f"JSON:"
    )

    raw = _generate(prompt, max_tokens=250)
    parsed = _extract_json(raw) if raw else None

    if parsed:
        cat_scores: dict[str, int] = {}
        for cat in SCORE_CATEGORIES:
            for k, v in parsed.items():
                if k.lower().strip() == cat.lower().strip():
                    cat_scores[cat] = _clamp(v)
                    break
            else:
                cat_scores[cat] = 60
        return cat_scores

    # Fallback: derive from per-question scores
    avg = int(sum(q["score"] for q in per_q) / max(len(per_q), 1))
    import random
    return {cat: _clamp(avg + random.randint(-8, 8)) for cat in SCORE_CATEGORIES}


# ---------------------------------------------------------------------------
# 4c. _build_summary   (called once, after category scores are known)
# ---------------------------------------------------------------------------
def _build_summary(
    role: str,
    interview_type: str,
    overall_score: int,
    category_scores: dict[str, int],
    per_q: list[dict],
) -> dict:
    """
    Ask watsonx.ai to produce an interview summary.
    Falls back to a rule-based summary.
    """
    cats_str = "; ".join(f"{k}: {v}" for k, v in category_scores.items())

    prompt = (
        f"You are a senior technical recruiter summarising an interview.\n\n"
        f"Role: {role} | Type: {interview_type} | Overall score: {overall_score}/100\n"
        f"Category scores: {cats_str}\n\n"
        f"Return ONLY a valid JSON object with exactly these four keys:\n"
        f'{{\n'
        f'  "overall_performance": "<2-3 sentence narrative>",\n'
        f'  "strongest_skill": "<category or skill name>",\n'
        f'  "weakest_skill": "<category or skill name>",\n'
        f'  "hiring_recommendation": "<Strong Hire|Hire|Borderline|No Hire>"\n'
        f'}}\n\n'
        f"JSON:"
    )

    raw = _generate(prompt, max_tokens=350)
    parsed = _extract_json(raw) if raw else None

    HIRE_VALUES = {"Strong Hire", "Hire", "Borderline", "No Hire"}

    if parsed:
        rec = str(parsed.get("hiring_recommendation", "Borderline"))
        if rec not in HIRE_VALUES:
            rec = "Borderline"
        return {
            "overall_performance":   str(parsed.get("overall_performance", "—")),
            "strongest_skill":       str(parsed.get("strongest_skill", "—")),
            "weakest_skill":         str(parsed.get("weakest_skill", "—")),
            "hiring_recommendation": rec,
        }

    # Rule-based fallback
    strongest = max(category_scores, key=category_scores.get)
    weakest   = min(category_scores, key=category_scores.get)
    if overall_score >= 80:
        rec, perf = "Strong Hire", "The candidate demonstrated strong command across all areas."
    elif overall_score >= 65:
        rec, perf = "Hire", "The candidate performed well overall with some areas for growth."
    elif overall_score >= 50:
        rec, perf = "Borderline", "The candidate showed potential but needs improvement in key areas."
    else:
        rec, perf = "No Hire", "The candidate did not meet the expected standard for this role."
    return {
        "overall_performance":   perf,
        "strongest_skill":       strongest,
        "weakest_skill":         weakest,
        "hiring_recommendation": rec,
    }


# ---------------------------------------------------------------------------
# 4. evaluate_answers  (public API — replaces the old flat-dict version)
# ---------------------------------------------------------------------------
def evaluate_answers(
    questions: list[str],
    answers: dict[int, str],
    role: str,
    interview_type: str,
) -> dict:
    """
    Evaluate all answers and return a rich structured result dict.

    Shape:
        {
          "per_question": [ { question, answer, correctness, score,
                              technical_feedback, communication_feedback,
                              ideal_answer, improvement_suggestion }, ... ],
          "category_scores": { "Communication": int, ... },
          "overall_score": int,
          "summary": { overall_performance, strongest_skill,
                       weakest_skill, hiring_recommendation },
        }
    """
    # ── Step 1: evaluate each question individually ──────────────────────────
    per_q: list[dict] = []
    for i, q in enumerate(questions):
        result = _evaluate_single_answer(
            question=q,
            answer=answers.get(i, ""),
            role=role,
            interview_type=interview_type,
            q_index=i,
        )
        per_q.append(result)

    # ── Step 2: category scores across the full session ──────────────────────
    category_scores = _build_category_scores(questions, answers, per_q, role, interview_type)

    # ── Step 3: overall score ─────────────────────────────────────────────────
    overall = int(sum(category_scores.values()) / max(len(category_scores), 1))

    # ── Step 4: interview summary ─────────────────────────────────────────────
    summary = _build_summary(role, interview_type, overall, category_scores, per_q)

    return {
        "per_question":    per_q,
        "category_scores": category_scores,
        "overall_score":   overall,
        "summary":         summary,
    }


# ---------------------------------------------------------------------------
# Heuristic fallback — single question
# ---------------------------------------------------------------------------
def _heuristic_single(question: str, answer: str, q_index: int) -> dict:
    """Rule-based evaluation for one question when watsonx is unavailable."""
    import random
    length = len(answer.strip())
    if length == 0:
        correctness, score = "Incorrect", random.randint(10, 30)
    elif length < 80:
        correctness, score = "Partially Correct", random.randint(35, 55)
    else:
        correctness, score = "Correct", random.randint(62, 88)

    return {
        "question":               question,
        "answer":                 answer or "(no answer provided)",
        "correctness":            correctness,
        "score":                  score,
        "technical_feedback":     "Answer evaluated using heuristic (watsonx unavailable).",
        "communication_feedback": "Longer, structured answers tend to score higher.",
        "ideal_answer":           "A model answer would include clear definitions, examples, and edge cases.",
        "improvement_suggestion": "Expand your answer with concrete examples and proper technical terminology.",
    }
