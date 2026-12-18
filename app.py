
import re
import os
import uuid
from datetime import datetime
from xml.sax.saxutils import escape

import pdfplumber
import pytesseract
from PIL import Image
from docx import Document

from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    flash
)

from werkzeug.utils import secure_filename

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from risk_score import (
    analyze_risks,
    calculate_risk_score
)

# --------------------------------------------------
# TESSERACT OCR CONFIGURATION
# --------------------------------------------------

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.isfile(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

app.secret_key = "riskradder_project_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

REPORT_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "reports"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "pdf",
    "docx",
    "txt",
    "png",
    "jpg",
    "jpeg"
}

# --------------------------------------------------
# FILE VALIDATION
# --------------------------------------------------

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )

# --------------------------------------------------
# DOCUMENT TEXT EXTRACTION
# --------------------------------------------------

def read_document(filepath):

    extension = filepath.rsplit(".", 1)[1].lower()

    extracted_text = ""

    try:

        # PDF FILE
        if extension == "pdf":

            with pdfplumber.open(filepath) as pdf:

                pages = []

                for page in pdf.pages:

                    page_text = page.extract_text()

                    if page_text:
                        pages.append(page_text)

                extracted_text = "\n".join(pages)

        # DOCX FILE
        elif extension == "docx":

            document = Document(filepath)

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
            ]

            extracted_text = "\n".join(paragraphs)

        # TXT FILE
        elif extension == "txt":

            with open(
                filepath,
                "r",
                encoding="utf-8",
                errors="ignore"
            ) as file:

                extracted_text = file.read()

        # IMAGE FILE
        elif extension in ["png", "jpg", "jpeg"]:

            if not os.path.isfile(TESSERACT_PATH):
                raise FileNotFoundError(
                    "Tesseract OCR was not found at "
                    + TESSERACT_PATH
                    + ". Install Tesseract or update TESSERACT_PATH."
                )

            image = Image.open(filepath)

            extracted_text = pytesseract.image_to_string(image)

    except Exception as error:

        raise ValueError(
            "Unable to read the document: " + str(error)
        )

    return extracted_text

# --------------------------------------------------
# CATEGORY STATISTICS
# --------------------------------------------------

def get_category_statistics(risks):

    statistics = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for risk in risks:

        level = risk.get("level", "Low")

        if level in statistics:
            statistics[level] += 1

    return statistics

# --------------------------------------------------
# GENERATE PDF REPORT
# --------------------------------------------------

def generate_report(text, risks, score, level):

    filename = (
        "RiskRadder_Report_"
        + uuid.uuid4().hex[:8]
        + ".pdf"
    )

    filepath = os.path.join(
        REPORT_FOLDER,
        filename
    )

    document = SimpleDocTemplate(
        filepath,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "RiskRadder - Risk Analysis Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 0.3 * inch))

    story.append(
        Paragraph(
            "Generated on: "
            + datetime.now().strftime("%d-%m-%Y %H:%M"),
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            f"Overall Risk Score: {score}/100",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f"Risk Level: {escape(str(level))}",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 0.3 * inch))

    story.append(
        Paragraph(
            "Document Summary",
            styles["Heading2"]
        )
    )

    word_count = len(text.split())

    sentence_count = len([
        sentence
        for sentence in text.replace("!", ".").replace("?", ".").split(".")
        if sentence.strip()
    ])

    story.append(
        Paragraph(
            f"Total Words: {word_count}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Total Sentences: {sentence_count}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 0.3 * inch))

    story.append(
        Paragraph(
            "Detected Risk Clauses",
            styles["Heading2"]
        )
    )

    if not risks:

        story.append(
            Paragraph(
                "No matching risk clauses were detected.",
                styles["Normal"]
            )
        )

    else:

        for index, risk in enumerate(risks, start=1):

            category = escape(str(risk.get("category", "")))
            risk_level = escape(str(risk.get("level", "")))
            keyword = escape(str(risk.get("keyword", "")))
            description = escape(str(risk.get("description", "")))
            clause = escape(str(risk.get("clause", "")))

            story.append(
                Paragraph(
                    f"{index}. {category} ({risk_level})",
                    styles["Heading3"]
                )
            )

            story.append(
                Paragraph(
                    "Keyword: " + keyword,
                    styles["Normal"]
                )
            )

            story.append(
                Paragraph(
                    "Explanation: " + description,
                    styles["Normal"]
                )
            )

            story.append(
                Paragraph(
                    "Clause: " + clause,
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 0.2 * inch))

    story.append(Spacer(1, 0.3 * inch))

    story.append(
        Paragraph(
            "Disclaimer: This report is generated through "
            "automated educational analysis. It is not "
            "professional legal advice.",
            styles["Italic"]
        )
    )

    document.build(story)

    return filename

# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    return render_template("index.html")

# --------------------------------------------------
# ANALYZE DOCUMENT
# --------------------------------------------------

@app.route("/analyze", methods=["POST"])
def analyze():

    text = request.form.get(
        "pasted_text",
        ""
    ).strip()

    uploaded_file = (
        request.files.get("file")
        or request.files.get("document")
        or request.files.get("photo")
    )

    # Read uploaded file if provided
    if uploaded_file and uploaded_file.filename:

        if not allowed_file(uploaded_file.filename):

            flash("Unsupported file format.")

            return redirect(url_for("home"))

        filename = secure_filename(
            uploaded_file.filename
        )

        unique_filename = (
            uuid.uuid4().hex + "_" + filename
        )

        filepath = os.path.join(
            UPLOAD_FOLDER,
            unique_filename
        )

        uploaded_file.save(filepath)

        try:

            text = read_document(filepath)

        except Exception as error:

            flash(str(error))

            return redirect(url_for("home"))

        finally:

            if os.path.exists(filepath):
                os.remove(filepath)

    # Check empty input
    if not text:

        flash(
            "Please paste text or upload a document."
        )

        return redirect(url_for("home"))

    # Analyze document
    risks = analyze_risks(text)

    score, level = calculate_risk_score(risks)

    statistics = get_category_statistics(risks)

    # Generate PDF report
    report_filename = generate_report(
        text,
        risks,
        score,
        level
    )

    # Display results
    return render_template(
        "result.html",
        risks=risks,
        score=score,
        level=level,
        statistics=statistics,
        total_risks=len(risks),
        report_filename=report_filename,
        analyzed_text=text
    )

# --------------------------------------------------
# DOWNLOAD PDF REPORT
# --------------------------------------------------

@app.route("/download/<filename>")
def download_report(filename):

    return send_from_directory(
        REPORT_FOLDER,
        filename,
        as_attachment=True
    )

# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    flash("File size must be below 10 MB.")

    return redirect(url_for("home"))

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
