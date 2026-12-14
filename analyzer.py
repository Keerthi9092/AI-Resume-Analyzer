import re
from collections import Counter

import pymupdf
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Extend this dictionary as you learn more technologies and job families.
SKILL_GROUPS = {
    "Programming languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#", "r", "php", "ruby", "go",
    ],
    "Web development": [
        "html", "css", "react", "angular", "vue", "flask", "django", "fastapi", "node.js",
        "express", "bootstrap", "rest api", "rest apis",
    ],
    "Databases": [
        "mysql", "postgresql", "sqlite", "mongodb", "oracle", "sql", "redis",
    ],
    "Data and AI": [
        "machine learning", "deep learning", "artificial intelligence", "nlp", "natural language processing",
        "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "power bi", "tableau", "data analysis",
    ],
    "Cloud and tools": [
        "aws", "azure", "google cloud", "docker", "kubernetes", "git", "github", "linux",
        "postman", "jenkins", "excel",
    ],
}

ALL_SKILLS = sorted({skill for group in SKILL_GROUPS.values() for skill in group}, key=len, reverse=True)


def extract_pdf_text(pdf_path):
    """Extract selectable text from a PDF. Scanned PDFs need OCR, not included yet."""
    text_parts = []
    with pymupdf.open(pdf_path) as document:
        for page in document:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def _normalize(text):
    text = text.lower()
    text = text.replace("node js", "node.js").replace("scikit learn", "scikit-learn")
    return re.sub(r"\s+", " ", text)


def extract_skills(text):
    normalized = _normalize(text)
    found = []
    for skill in ALL_SKILLS:
        # Word boundaries avoid matching e.g. "r" inside unrelated words.
        pattern = rf"(?<![a-z0-9+#.]){re.escape(skill)}(?![a-z0-9+#.])"
        if re.search(pattern, normalized):
            found.append(skill)
    return sorted(set(found))


def _group_skills(skills):
    result = {}
    for group, group_skills in SKILL_GROUPS.items():
        present = [skill for skill in skills if skill in group_skills]
        if present:
            result[group] = present
    return result


def analyze_resume(resume_text, job_description):
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_description)

    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    extra = sorted(set(resume_skills) - set(job_skills))

    # TF-IDF similarity provides a broader text comparison alongside explicit skill matching.
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform(
            [resume_text, job_description]
        )
        text_similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0]) * 100
    except ValueError:
        text_similarity = 0.0

    skill_score = (len(matched) / len(job_skills) * 100) if job_skills else 0.0
    # Skill coverage has the larger weight because it is easier to interpret and audit.
    score = round((skill_score * 0.7) + (text_similarity * 0.3))
    score = max(0, min(100, score))

    suggestions = []
    if missing:
        suggestions.append(
            "Prioritize the missing role-related skills you genuinely have experience with: "
            + ", ".join(missing[:6]) + ". Add projects or coursework that demonstrate them."
        )
    if text_similarity < 20:
        suggestions.append(
            "Tailor your resume summary and project bullets to the responsibilities and terminology in the job description."
        )
    if not re.search(r"\b(project|developed|built|implemented|created)\b", resume_text, re.I):
        suggestions.append(
            "Add a Projects section with the problem, technologies used, your contribution, and measurable outcome."
        )
    if not suggestions:
        suggestions.append(
            "Your extracted skills align well with this description. Strengthen your application with measurable project outcomes and clear evidence for each skill."
        )
    suggestions.append(
        "Review every suggested skill manually. The analyzer uses keyword extraction and text similarity; it does not verify proficiency or guarantee hiring outcomes."
    )

    return {
        "match_score": score,
        "skill_score": round(skill_score),
        "text_similarity": round(text_similarity),
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "additional_skills": extra,
        "grouped_resume_skills": _group_skills(resume_skills),
        "suggestions": suggestions,
        "resume_word_count": len(re.findall(r"\b[\w+#.]+\b", resume_text)),
    }
