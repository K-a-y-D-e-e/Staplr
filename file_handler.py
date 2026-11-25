import csv
from docx import Document
import os

def read_word_document(file_path):
    """Reads content from a Word (.docx) document."""
    try:
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text if text.strip() else "⚠️ The Word file has no readable text."
    except Exception as e:
        return f"⚠️ Error reading Word document: {e}"

def _read_csv_rows(file_path, encoding):
    with open(file_path, newline='', encoding=encoding) as csvfile:
        return [", ".join(row) for row in csv.reader(csvfile)]

def read_csv_file(file_path):
    """Reads data from a CSV file and formats it as a string."""
    try:
        try:
            data = _read_csv_rows(file_path, "utf-8-sig")
        except UnicodeDecodeError:
            data = _read_csv_rows(file_path, "cp1252")  # Typical of Excel exports
        return "\n".join(data) if data else "⚠️ The CSV file is empty."
    except Exception as e:
        return f"⚠️ Error reading CSV file: {e}"

def process_file(file_path):
    """Determines file type and reads its content. Problems are reported as text starting with ⚠️."""
    if not os.path.exists(file_path):
        return "⚠️ Error: File not found."

    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".docx":
        return read_word_document(file_path)

    elif extension == ".csv":
        return read_csv_file(file_path)

    return "⚠️ Unsupported file type. Please upload a .docx or .csv file."
