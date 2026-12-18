
import pdfplumber
from docx import Document
import os


def read_document(file_path):

    file_name = os.path.basename(file_path).lower()

    if file_name.endswith(".pdf"):

        text = ""

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        return text

    elif file_name.endswith(".docx"):

        document = Document(file_path)

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return text

    elif file_name.endswith(".txt"):

        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            return file.read()

    else:
        raise ValueError("Unsupported file format")
