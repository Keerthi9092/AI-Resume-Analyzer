import os
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from analyzer import analyze_resume, extract_pdf_text
from database import init_db, save_analysis, get_recent_analyses, get_analysis

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
ALLOWED_EXTENSIONS = {"pdf"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-development-secret")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB

UPLOAD_DIR.mkdir(exist_ok=True)
init_db()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", recent=get_recent_analyses(limit=4))


@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files:
        flash("Please choose a PDF resume to upload.", "error")
        return redirect(url_for("index"))

    uploaded = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()
    job_title = request.form.get("job_title", "").strip() or "Target role"

    if not uploaded or uploaded.filename == "":
        flash("Please select a resume PDF.", "error")
        return redirect(url_for("index"))
    if not allowed_file(uploaded.filename):
        flash("Only PDF files are supported in this version.", "error")
        return redirect(url_for("index"))
    if len(job_description) < 40:
        flash("Please enter a job description with at least 40 characters.", "error")
        return redirect(url_for("index"))

    safe_name = secure_filename(uploaded.filename)
    unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{safe_name}"
    file_path = UPLOAD_DIR / unique_name

    try:
        uploaded.save(file_path)
        resume_text = extract_pdf_text(file_path)
        if len(resume_text.strip()) < 40:
            flash("We couldn't read enough text from this PDF. Please use a text-based PDF, not a scanned image.", "error")
            return redirect(url_for("index"))

        report = analyze_resume(resume_text, job_description)
        report["job_title"] = job_title
        report["filename"] = safe_name
        report["created_at"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
        analysis_id = save_analysis(
            job_title=job_title,
            filename=safe_name,
            score=report["match_score"],
            matched_count=len(report["matched_skills"]),
            missing_count=len(report["missing_skills"]),
            report=report,
        )
        return redirect(url_for("result", analysis_id=analysis_id))
    except Exception as exc:
        app.logger.exception("Resume analysis failed")
        flash("Something went wrong while reading this PDF. Please try another PDF file.", "error")
        return redirect(url_for("index"))
    finally:
        # The uploaded file is processed and removed; only the report is retained.
        try:
            if file_path.exists():
                file_path.unlink()
        except OSError:
            app.logger.warning("Could not remove temporary upload: %s", file_path)


@app.route("/result/<int:analysis_id>")
def result(analysis_id):
    record = get_analysis(analysis_id)
    if not record:
        flash("That analysis could not be found.", "error")
        return redirect(url_for("index"))
    return render_template("result.html", report=record["report"], record=record)


@app.route("/history")
def history():
    return render_template("history.html", analyses=get_recent_analyses(limit=50))


@app.errorhandler(413)
def file_too_large(_error):
    flash("The PDF is too large. Please upload a file smaller than 8 MB.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
