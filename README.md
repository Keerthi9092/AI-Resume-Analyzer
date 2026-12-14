# TalentLens — AI Resume Analyzer & Job Matcher

A beginner-friendly Flask project that compares a PDF resume with a job description. It extracts resume text, detects skills from a curated skill dictionary, calculates skill coverage and TF-IDF text similarity, and produces an explainable report.

## Features

- PDF resume upload (maximum 8 MB)
- Text extraction with PyMuPDF
- Skill extraction across programming, web, database, data/AI, cloud and tools categories
- Match score based on 70% skill coverage + 30% TF-IDF text similarity
- Matched, missing and additional skill lists
- Actionable resume improvement suggestions
- Local analysis history stored in SQLite
- Responsive dashboard UI
- Temporary uploaded PDFs are deleted after processing

## Requirements

- Python 3.11+
- Windows, macOS or Linux

## Run on Windows (VS Code terminal)

1. Extract the ZIP file.
2. Open the `AI-Resume-Analyzer` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If your terminal is Command Prompt (CMD), activate with:

   ```cmd
   venv\Scripts\activate.bat
   ```

5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Start the application:

   ```bash
   python app.py
   ```

7. Open http://127.0.0.1:5000 in your browser.

## How the score works

- **Skill coverage (70%)** = matched detected job skills / all detected job skills × 100.
- **Text similarity (30%)** = cosine similarity between TF-IDF representations of resume text and job description.
- The final score is the weighted sum, rounded to a whole percentage.

This is a transparent heuristic, not a validated hiring model. A high score does not guarantee an interview or job offer. Skill detection depends on the included keyword dictionary and may miss synonyms, context or transferable skills. Extend `SKILL_GROUPS` in `analyzer.py` as you learn.

## Important limitations

- Scanned/image-only PDFs are not OCR processed yet. Use a text-based PDF.
- The app does not call a generative AI service or send resume content to an external provider. Its current analysis is local NLP and keyword matching. An LLM-powered recommendation feature can be added later with an API key.
- SQLite is used so the project runs without installing a separate database server. A MySQL version can be added as an extension.
- This is an educational portfolio project, not a hiring decision tool.

## Project structure

```text
AI-Resume-Analyzer/
├── app.py
├── analyzer.py
├── database.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── result.html
│   └── history.html
├── static/
│   ├── css/style.css
│   └── js/main.js
└── uploads/
```

## Suggested next improvements

1. Add OCR support for scanned PDFs.
2. Add MySQL as an alternative database.
3. Add an optional LLM API integration for richer recommendations.
4. Add automated tests and user authentication.
5. Deploy with a production WSGI server and environment-based secrets.

## GitHub

Create an empty GitHub repository named `AI-Resume-Analyzer`, then run:

```bash
git init
git add .
git commit -m "Build TalentLens AI Resume Analyzer"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/AI-Resume-Analyzer.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Do not commit `.env`, uploaded resumes, the SQLite database, or your virtual environment.
