from django.http import HttpResponse
from io import BytesIO
import markdown
from xhtml2pdf import pisa
import re


class PDFGenerator:
    """
    Utility class for generating PDF files from resume content
    """
    
    @staticmethod
    def generate_resume_pdf(profile_name, company_name, job_title, tailored_resume_text):
        """
        Generate a PDF file from tailored resume text
        
        Args:
            profile_name (str): User's name
            company_name (str): Target company name
            job_title (str): Job title
            tailored_resume_text (str): Markdown formatted resume text
            
        Returns:
            HttpResponse: PDF file response for download
        """
        # Convert markdown to HTML
        html_content = PDFGenerator._markdown_to_html(
            tailored_resume_text, 
            profile_name, 
            company_name, 
            job_title
        )
        
        # Create PDF from HTML
        buffer = BytesIO()
        pisa_status = pisa.CreatePDF(
            html_content,
            dest=buffer,
            encoding='utf-8'
        )
        
        # Check for errors
        if pisa_status.err:
            return HttpResponse('Error generating PDF', status=500)
        
        # Get the PDF from the buffer
        pdf = buffer.getvalue()
        buffer.close()
        
        # Create the HttpResponse object with PDF
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{profile_name}_{company_name}_resume.pdf"'
        response.write(pdf)
        
        return response
    
    @staticmethod
    def generate_cover_letter_txt(profile_name, company_name, cover_letter_text):
        """
        Generate a downloadable text file for cover letter
        """
        # Convert markdown to plain text (remove markdown formatting)
        plain_text = PDFGenerator._markdown_to_plain_text(cover_letter_text)
        
        # Create the HttpResponse object with text content
        response = HttpResponse(content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{profile_name}_{company_name}_cover_letter.txt"'
        response.write(plain_text)
        
        return response
    
    @staticmethod
    def _markdown_to_plain_text(markdown_text):
        """
        Convert markdown text to plain text, preserving line breaks and removing markdown syntax
        """
        # Remove markdown bold formatting (**text** -> text)
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', markdown_text)
        
        # Remove markdown italic formatting (*text* -> text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        
        # Convert markdown line breaks to actual line breaks
        text = text.replace('  \n', '\n')  # Two spaces + newline = line break
        text = text.replace('\n\n', '\n')  # Double newlines to single
        
        # Clean up any remaining markdown syntax
        text = re.sub(r'#{1,6}\s*', '', text)  # Remove headers
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Remove links, keep text
        
        return text.strip()
    
    @staticmethod
    def _markdown_to_html(markdown_text, profile_name, company_name, job_title):
        """
        Convert Markdown text to formatted HTML suitable for PDF generation
        
        Args:
            markdown_text (str): Resume content in Markdown format
            profile_name (str): User's name
            company_name (str): Target company name  
            job_title (str): Job title
            
        Returns:
            str: HTML content with embedded CSS styling
        """
        # Convert markdown to HTML
        html_content = markdown.markdown(
            markdown_text,
            extensions=['nl2br', 'fenced_code']
        )
        
        # Wrap in complete HTML document with styling
        full_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{profile_name} - {company_name} Resume</title>
            <style>
                @page {{
                    size: A4;
                    margin: 50px 45px;
                }}
                
                body {{
                    font-family: 'Arial', 'Helvetica', sans-serif;
                    font-size: 14px;
                    line-height: 1.4;
                    color: #333;
                    margin: 0;
                    padding: 0;
                }}
                
                h1 {{
                    color: #CA3832;
                    font-size: 24px;
                    font-weight: bold;
                    margin-top: 0;
                    margin-bottom: 4px;
                    text-align: left;
                }}
                
                h1 + p {{
                    color: #111;
                    font-weight: bold;
                    line-height: 1.2;
                    margin-bottom: 8px;
                }}
                
                h2 {{
                    color: #CA3832;
                    font-size: 18px;
                    font-weight: bold;
                    margin-top: 20px;
                    margin-bottom: 8px;
                    border-bottom: 1px solid #CA3832;
                    padding-bottom: 2px;
                }}
                
                h3 {{
                    color: #CA3832;
                    font-size: 16px;
                    font-weight: bold;
                    margin-top: 16px;
                    margin-bottom: 6px;
                }}
                
                p {{
                    margin-bottom: 13px;
                    text-align: justify;
                }}
                
                p em {{
                    line-height: 1.1;
                }}
                
                ul, ol {{
                    margin-bottom: 13px;
                    padding-left: 1.1em;
                    margin-left: 0;
                }}
                
                li {{
                    margin-bottom: 6px;
                    line-height: 1.4;
                }}
                
                strong {{
                    font-weight: bold;
                }}
                
                em {{
                    font-style: italic;
                }}
                
                a {{
                    color: #CA3832;
                    text-decoration: underline;
                }}
                
                /* Prevent page breaks inside elements */
                h1, h2, h3 {{
                    page-break-after: avoid;
                }}
                
                ul, ol {{
                    page-break-inside: avoid;
                }}
                
                li {{
                    page-break-inside: avoid;
                }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        
        return full_html