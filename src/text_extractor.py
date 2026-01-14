import io
from typing import Union
import pandas as pd
from pypdf import PdfReader
from docx import Document
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup

def extract_text_from_file(uploaded_file) -> str:
    """
    Extracts text from a Streamlit UploadedFile object.
    Supports: PDF, DOCX, DOC, XLSX, XLS, EPUB.
    """
    try:
        if uploaded_file is None:
            return ""
        
        file_type = uploaded_file.name.split('.')[-1].lower()
        
        if file_type == 'pdf':
            return _read_pdf(uploaded_file)
        elif file_type in ['docx', 'doc']:
            # Note: python-docx mainly supports docx. 'doc' might fail if it's strictly binary legacy format.
            # But we'll try treating it as docx or handle error.
            return _read_docx(uploaded_file)
        elif file_type in ['xlsx', 'xls']:
            return _read_excel(uploaded_file)
        elif file_type == 'epub':
            return _read_epub(uploaded_file)
        else:
            return "Error: Unsupported file format."
            
    except Exception as e:
        return f"Error extracting text: {str(e)}"

def _read_pdf(file) -> str:
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def _read_docx(file) -> str:
    doc = Document(file)
    text = []
    for para in doc.paragraphs:
        text.append(para.text)
    return "\n".join(text)

def _read_excel(file) -> str:
    # Read all sheets, convert to string representation
    xl = pd.ExcelFile(file)
    text = []
    for sheet_name in xl.sheet_names:
        df = xl.parse(sheet_name)
        text.append(f"--- Sheet: {sheet_name} ---")
        text.append(df.to_string())
    return "\n\n".join(text)

def _read_epub(file) -> str:
    # EbookLib requires a file path usually, but we have a BytesIO from Streamlit.
    # We might need to save it temporarily or use open_ebook if it supports file-like objects.
    # Standard ebooklib.read_epub takes a path.
    # Workaround: Write to a temp file or use a library that supports stream.
    # For simplicity/safety, let's write to a temporary file.
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".epub") as tmp:
        tmp.write(file.getvalue())
        tmp_path = tmp.name
        
    try:
        book = epub.read_epub(tmp_path)
        text = []
        
        # Attempt to get metadata
        try:
            title = book.get_metadata('DC', 'title')[0][0]
            author = book.get_metadata('DC', 'creator')[0][0]
            text.append(f"Title: {title}")
            text.append(f"Author: {author}")
            text.append("-" * 20)
        except:
            pass
            
        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                soup = BeautifulSoup(item.get_content(), 'html.parser')
                # Add some spacing between chapters/sections
                section_text = soup.get_text(separator='\n\n')
                text.append(section_text)
                
        final_text = "\n".join(text)
        # Basic cleaning of excessive whitespace
        import re
        final_text = re.sub(r'\n{3,}', '\n\n', final_text)
        return final_text
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
