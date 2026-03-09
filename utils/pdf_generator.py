"""
PDF Generator Module
Generates PDF reports from HTML templates using Jinja2 and WeasyPrint
"""

import os
import requests
import base64
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, Template
from weasyprint import HTML, CSS
from .logger import setup_logger

# Setup logger
logger = setup_logger('pdf_generator')


class PDFGenerator:
    """Generator for creating PDF reports from HTML templates"""
    
    def __init__(self, template_dir: str = "templates", output_dir: str = "reports"):
        """
        Initialize PDF Generator
        
        Args:
            template_dir: Directory containing HTML templates
            output_dir: Directory for saving generated PDFs
        """
        logger.info("Initializing PDF Generator")
        
        self.template_dir = Path(template_dir)
        self.output_dir = Path(output_dir)
        
        logger.debug(f"Template directory: {self.template_dir}")
        logger.debug(f"Output directory: {self.output_dir}")
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.debug("Output directory created/verified")
        
        # Initialize Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=True
        )
        logger.info("PDF Generator initialized successfully")
    
    def download_image(self, image_url: str, save_path: str) -> str:
        """
        Download image from URL and save it locally
        
        Args:
            image_url: URL of the image to download
            save_path: Path where to save the image
            
        Returns:
            Path to the saved image
        """
        logger.info(f"Downloading image from URL: {image_url[:50]}...")
        
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            file_size = os.path.getsize(save_path)
            logger.info(f"Image downloaded successfully: {save_path} ({file_size/1024:.2f} KB)")
            
            return save_path
            
        except Exception as e:
            error_msg = f"Error downloading image: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def image_to_base64(self, image_path: str) -> str:
        """
        Convert image file to base64 data URL for embedding in HTML
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Base64 data URL string
        """
        logger.debug(f"Converting image to base64: {image_path}")
        
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Determine image MIME type from extension
            ext = Path(image_path).suffix.lower()
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp'
            }
            mime_type = mime_types.get(ext, 'image/jpeg')
            
            base64_data = base64.b64encode(image_data).decode('utf-8')
            data_url = f"data:{mime_type};base64,{base64_data}"
            
            logger.debug(f"Image converted to base64 ({len(data_url)} characters)")
            
            return data_url
            
        except Exception as e:
            error_msg = f"Error converting image to base64: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def render_template(self, template_name: str, data: Dict) -> str:
        """
        Render HTML template with provided data
        
        Args:
            template_name: Name of the template file
            data: Dictionary with data to populate the template
            
        Returns:
            Rendered HTML string
        """
        logger.info(f"Rendering template: {template_name}")
        logger.debug(f"Template data keys: {list(data.keys())}")
        
        try:
            template = self.jinja_env.get_template(template_name)
            logger.debug(f"Template loaded: {template_name}")
            
            # Add current date and time to data
            data['report_date'] = datetime.now().strftime('%d.%m.%Y')
            data['report_time'] = datetime.now().strftime('%H:%M')
            data['report_datetime'] = datetime.now().strftime('%d.%m.%Y %H:%M')
            
            rendered_html = template.render(**data)
            logger.info(f"Template rendered successfully. HTML length: {len(rendered_html)} characters")
            
            return rendered_html
            
        except Exception as e:
            error_msg = f"Error rendering template: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def html_to_pdf(self, html_content: str, output_path: str) -> str:
        """
        Convert HTML content to PDF
        
        Args:
            html_content: HTML string to convert
            output_path: Path where PDF should be saved
            
        Returns:
            Path to the generated PDF file
        """
        logger.info(f"Converting HTML to PDF: {output_path}")
        logger.debug(f"HTML content length: {len(html_content)} characters")
        
        try:
            # Create HTML object from string
            html_obj = HTML(string=html_content)
            logger.debug("HTML object created")
            
            # Generate PDF
            html_obj.write_pdf(output_path)
            logger.info(f"PDF generated successfully: {output_path}")
            
            # Log file size
            file_size = os.path.getsize(output_path)
            logger.debug(f"PDF file size: {file_size} bytes ({file_size/1024:.2f} KB)")
            
            return output_path
            
        except Exception as e:
            error_msg = f"Error converting HTML to PDF: {e}"
            logger.error(error_msg, exc_info=True)
            raise Exception(error_msg)
    
    def generate_report(
        self, 
        data: Dict, 
        template_name: str = "report_template.html",
        filename: Optional[str] = None,
        design_image_url: Optional[str] = None
    ) -> str:
        """
        Generate complete PDF report from data
        
        Args:
            data: Dictionary with report data
            template_name: Name of the HTML template to use
            filename: Custom filename for the PDF. If None, generates timestamp-based name
            design_image_url: URL of design image to download and embed (for design reports)
            
        Returns:
            Path to the generated PDF file
            
        Example:
            >>> generator = PDFGenerator()
            >>> data = {
            ...     'client_name': 'Иван Иванов',
            ...     'topic': 'Возврат товара',
            ...     'main_request': 'Клиент хочет вернуть товар',
            ...     'mood': 'Позитивное',
            ...     'next_steps': 'Оформить возврат'
            ... }
            >>> pdf_path = generator.generate_report(data)
            >>> print(f"Report saved to: {pdf_path}")
        """
        logger.info("Starting PDF report generation")
        
        # Handle design image if provided
        if design_image_url:
            logger.info("Processing design image for report")
            
            # Create images directory if it doesn't exist
            images_dir = self.output_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            
            # Download image
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            image_filename = f"design_{timestamp}.png"
            image_path = images_dir / image_filename
            
            self.download_image(design_image_url, str(image_path))
            
            # Convert image to base64 for embedding in PDF
            base64_image = self.image_to_base64(str(image_path))
            data['design_image_path'] = base64_image
            
            logger.info("Design image processed and embedded")
        
        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            report_prefix = "design_report" if "design_" in template_name else "report"
            filename = f"{report_prefix}_{timestamp}.pdf"
            logger.debug(f"Generated filename: {filename}")
        
        # Ensure filename has .pdf extension
        if not filename.endswith('.pdf'):
            filename += '.pdf'
            logger.debug(f"Added .pdf extension: {filename}")
        
        # Full output path
        output_path = self.output_dir / filename
        logger.debug(f"Full output path: {output_path}")
        
        # Render HTML from template
        html_content = self.render_template(template_name, data)
        
        # Convert HTML to PDF
        pdf_path = self.html_to_pdf(html_content, str(output_path))
        
        logger.info(f"PDF report generated successfully: {pdf_path}")
        
        return pdf_path
    
    def generate_report_from_string(
        self,
        html_template: str,
        data: Dict,
        filename: Optional[str] = None
    ) -> str:
        """
        Generate PDF report from HTML string (without using template file)
        
        Args:
            html_template: HTML template as string
            data: Dictionary with report data
            filename: Custom filename for the PDF
            
        Returns:
            Path to the generated PDF file
        """
        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            filename = f"report_{timestamp}.pdf"
        
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        output_path = self.output_dir / filename
        
        # Create Jinja2 template from string
        template = Template(html_template)
        
        # Add datetime fields
        data['report_date'] = datetime.now().strftime('%d.%m.%Y')
        data['report_time'] = datetime.now().strftime('%H:%M')
        data['report_datetime'] = datetime.now().strftime('%d.%m.%Y %H:%M')
        
        # Render template
        html_content = template.render(**data)
        
        # Convert to PDF
        pdf_path = self.html_to_pdf(html_content, str(output_path))
        
        return pdf_path


def generate_pdf_report(
    data: Dict,
    template_dir: str = "templates",
    output_dir: str = "reports",
    template_name: str = "report_template.html",
    filename: Optional[str] = None
) -> str:
    """
    Convenience function to generate PDF report
    
    Args:
        data: Dictionary with report data
        template_dir: Directory containing templates
        output_dir: Directory for saving PDFs
        template_name: Template file name
        filename: Custom filename for output PDF
        
    Returns:
        Path to the generated PDF file
        
    Example:
        >>> data = {'client_name': 'John Doe', 'topic': 'Support request'}
        >>> pdf_path = generate_pdf_report(data)
        >>> print(pdf_path)
    """
    generator = PDFGenerator(template_dir=template_dir, output_dir=output_dir)
    return generator.generate_report(data, template_name=template_name, filename=filename)
