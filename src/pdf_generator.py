import os
import requests
import markdown
from bs4 import BeautifulSoup
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageTemplate, Frame
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

class ISOReportGenerator:
    def __init__(self):
        self.font_name = "Roboto"
        self.bold_font_name = "Roboto-Bold"
        self._setup_fonts()
        self.styles = self._create_iso_styles()

    def _setup_fonts(self):
        """Downloads and registers Roboto font for Unicode support (Vietnamese)."""
        font_dir = "fonts"
        if not os.path.exists(font_dir):
            os.makedirs(font_dir)

        # Standard Roboto Google Fonts URLs
        fonts = {
            "Roboto-Regular.ttf": "https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Regular.ttf",
            "Roboto-Bold.ttf": "https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Bold.ttf",
            "Roboto-Italic.ttf": "https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Italic.ttf",
            "Roboto-BoldItalic.ttf": "https://github.com/google/fonts/raw/main/apache/roboto/Roboto-BoldItalic.ttf"
        }

        # Attempt to download if not exists
        for filename, url in fonts.items():
            path = os.path.join(font_dir, filename)
            if not os.path.exists(path) or os.path.getsize(path) < 1000: # Check for validity
                print(f"Downloading {filename}...")
                try:
                    r = requests.get(url, timeout=10)
                    if r.status_code == 200:
                        with open(path, 'wb') as f:
                            f.write(r.content)
                    else:
                        print(f"Failed to download {filename}: Status {r.status_code}")
                except Exception as e:
                    print(f"Warning: Could not download font {filename}: {e}")
        
        # Register fonts
        try:
            # Register individual weights
            pdfmetrics.registerFont(TTFont('Roboto', os.path.join(font_dir, 'Roboto-Regular.ttf')))
            pdfmetrics.registerFont(TTFont('Roboto-Bold', os.path.join(font_dir, 'Roboto-Bold.ttf')))
            pdfmetrics.registerFont(TTFont('Roboto-Italic', os.path.join(font_dir, 'Roboto-Italic.ttf')))
            pdfmetrics.registerFont(TTFont('Roboto-BoldItalic', os.path.join(font_dir, 'Roboto-BoldItalic.ttf')))
            
            # Register family
            pdfmetrics.registerFontFamily(
                'Roboto',
                normal='Roboto',
                bold='Roboto-Bold',
                italic='Roboto-Italic',
                boldItalic='Roboto-BoldItalic'
            )
            self.font_name = "Roboto"
            self.bold_font_name = "Roboto-Bold"
            
        except Exception as e:
            print(f"Roboto registration failed: {e}. Attempting Window System Fonts...")
            # Fallback for Windows users (Vietnamese support via Arial/Times)
            try:
                # Common Windows Font Paths
                win_font_path = "C:\\Windows\\Fonts\\arial.ttf" 
                if os.path.exists(win_font_path):
                    pdfmetrics.registerFont(TTFont('Arial', win_font_path))
                    self.font_name = "Arial"
                    self.bold_font_name = "Arial" # Approximation if bold ttf not loaded
                    print("Fallback to Windows Arial successful.")
                else:
                    raise Exception("Arial not found")
            except Exception as e2:
                print(f"Fallback failed: {e2}. Using built-in Helvetica (No Vietnamese support).")
                self.font_name = "Helvetica"
                self.bold_font_name = "Helvetica-Bold"

    def _create_iso_styles(self):
        """Defines ISO-like document styles."""
        styles = getSampleStyleSheet()
        
        # Base Body Style
        styles.add(ParagraphStyle(
            name='ISO_Body',
            parent=styles['Normal'],
            fontName=self.font_name,
            fontSize=11,
            leading=16, # Line spacing
            spaceAfter=10,
            alignment=4 # Justify
        ))

        # Title
        styles.add(ParagraphStyle(
            name='ISO_Title',
            parent=styles['Heading1'],
            fontName=self.bold_font_name if self.font_name == 'Roboto' else 'Helvetica-Bold',
            fontSize=24,
            leading=30,
            spaceAfter=20,
            textColor=colors.HexColor('#1A73E8'),
            alignment=1 # Center
        ))

        # Heading 1
        styles.add(ParagraphStyle(
            name='ISO_H1',
            parent=styles['Heading2'],
            fontName=self.bold_font_name if self.font_name == 'Roboto' else 'Helvetica-Bold',
            fontSize=16,
            leading=20,
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.HexColor('#202124'),
            borderPadding=5,
            borderWidth=0,
            borderColor=colors.white
        ))
        
        # Heading 2
        styles.add(ParagraphStyle(
            name='ISO_H2',
            parent=styles['Heading3'],
            fontName=self.bold_font_name if self.font_name == 'Roboto' else 'Helvetica-Bold',
            fontSize=14,
            leading=18,
            spaceBefore=10,
            spaceAfter=8,
            textColor=colors.HexColor('#5f6368')
        ))

        return styles

    def _process_element(self, element):
        """Recursive function to process HTML elements into ReportLab tags."""
        text = ""
        for child in element.children:
            if child.name is None: # NavigableString
                text += str(child)
            elif child.name == 'strong' or child.name == 'b':
                text += f"<b>{self._process_element(child)}</b>"
            elif child.name == 'em' or child.name == 'i':
                text += f"<i>{self._process_element(child)}</i>"
            elif child.name == 'code':
                text += f"<font face='Courier' color='#d63384'>{self._process_element(child)}</font>"
            else:
                text += self._process_element(child)
        return text

    def generate_pdf(self, markdown_content, output_filename="report.pdf"):
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=A4,
            rightMargin=2.54*cm, leftMargin=2.54*cm,
            topMargin=2.54*cm, bottomMargin=2.54*cm
        )
        
        # Convert Markdown to HTML
        html_content = markdown.markdown(markdown_content)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        story = []
        
        # Add Title (Static for now, or extracted)
        story.append(Paragraph("BÁO CÁO PHÂN TÍCH TÀI LIỆU", self.styles['ISO_Title']))
        story.append(Paragraph("DEEPSUM AI GENERATED REPORT", self.styles['ISO_Body'])) # Subtitleish
        story.append(Spacer(1, 1*cm))

        # Iterate through HTML elements
        for element in soup.contents:
            if element.name == 'h1':
                text = self._process_element(element)
                story.append(Paragraph(text, self.styles['ISO_H1']))
            elif element.name == 'h2':
                text = self._process_element(element)
                story.append(Paragraph(text, self.styles['ISO_H2']))
            elif element.name == 'h3':
                text = self._process_element(element)
                # Map h3 to bold body or slightly smaller header
                story.append(Paragraph(f"<b>{text}</b>", self.styles['ISO_Body']))
            elif element.name == 'p':
                text = self._process_element(element)
                if text.strip():
                    story.append(Paragraph(text, self.styles['ISO_Body']))
            elif element.name == 'ul':
                for li in element.find_all('li', recursive=False):
                    text = self._process_element(li)
                    # Bullet point symbol
                    story.append(Paragraph(f"• {text}", self.styles['ISO_Body'], bulletText='•'))
            elif element.name == 'ol':
                 for i, li in enumerate(element.find_all('li', recursive=False)):
                    text = self._process_element(li)
                    story.append(Paragraph(f"{i+1}. {text}", self.styles['ISO_Body']))
            
        doc.build(story)
        return output_filename
