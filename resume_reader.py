import pdfplumber
import docx
import json
import re
import os

# Part 1: read pdf and docx as plain text.
def pdf_reader(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages: 
            text += page.extract_text() + "\n"
    return text

def docx_reader(file_path):
    doc = docx.Document(file_path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text


# Part 2: split the section 
def split_sections(text):
    """
    Splits resume into sections like Education, Experience, Skills, etc.
    using simple regex-based heuristics.
    """
    section_headers = [
        "education", "experience", "work experience", "projects",
        "skills", "certifications", "achievements", "publications"
    ]
    sections = {}
    lines = text.split("\n")
    current_section = "other"
    sections[current_section] = []

    for line in lines:
        clean_line = line.strip()
        if not clean_line:
            continue

        header_match = next((s for s in section_headers if s in clean_line.lower()), None)
        if header_match:
            current_section = header_match.title()
            sections[current_section] = []
        else:
            sections[current_section].append(clean_line)

    # Convert lists to text blocks
    for k, v in sections.items():
        sections[k] = "\n".join(v)

    return sections

# Part 4: parse it
def parse_resume(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        text = pdf_reader(file_path)
    elif ext == ".docx":
        text = docx_reader(file_path)
    else:
        raise ValueError("Unsupported file type! Please use .pdf or .docx")

    # Basic cleanup
    text = re.sub(r'[ \t]+', ' ', text)  

    # Split into sections
    sections = split_sections(text)

    # Try to extract simple entities
    email = re.search(r'[\w\.-]+@[\w\.-]+', text)
    phone = re.search(r'\+?\d[\d\s\-]{7,}\d', text)
    name = text.split("\n")[0].strip() if text else "Unknown"

    resume_data = {
        "name": name,
        "email": email.group(0) if email else None,
        "phone": phone.group(0) if phone else None,
        "sections": sections
    }

    return resume_data


# Part 5: save to json
def save_to_json(data, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# --- Example run ---
if __name__ == "__main__":
    # Test for docx
    file_path_1 = "resume1.docx"
    parsed_1 = parse_resume(file_path_1)
    save_to_json(parsed_1, "parsed_resume.json")
    print(json.dumps(parsed_1, indent=2))

    # Test for pdf
    file_path_2 = "resume2.pdf"
    parsed_2 = parse_resume(file_path_2)
    save_to_json(parsed_2, "parsed_resume.json")
    print(json.dumps(parsed_2, indent=2))


