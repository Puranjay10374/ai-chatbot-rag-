"""
OCR Utilities for Image Text Extraction
Handles text extraction from images in PDFs and scanned documents.
"""

import os
import io
from typing import List, Tuple, Optional
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
from pdf2image import convert_from_path
import logging

logger = logging.getLogger(__name__)

# AUTO-DETECT TESSERACT ON WINDOWS (if not in PATH)
if os.name == 'nt':  # Windows only
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Tesseract-OCR\tesseract.exe',
    ]
    # Also check common AppData locations
    appdata_path = os.path.expanduser(r'~\AppData\Local\Tesseract-OCR\tesseract.exe')
    possible_paths.append(appdata_path)
    
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            logger.info(f"Auto-detected Tesseract at: {path}")
            break


class ImageOCRProcessor:
    """
    Processes images and PDFs to extract text using OCR.
    Handles both embedded images in PDFs and scanned document pages.
    """
    
    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Initialize the OCR processor.
        
        Args:
            tesseract_cmd: Path to tesseract executable. 
                          If None, assumes tesseract is in PATH.
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        # Verify tesseract installation
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR initialized successfully")
        except Exception as e:
            logger.warning(f"Tesseract not found or not properly installed: {e}")
            logger.warning("OCR features will be limited. Please install Tesseract OCR.")
    
    def extract_text_from_image(self, image: Image.Image, lang: str = 'eng') -> str:
        """
        Extract text from a single image using OCR.
        
        Args:
            image: PIL Image object
            lang: Language code for OCR (default: 'eng' for English)
        
        Returns:
            Extracted text as string
        """
        try:
            # Perform OCR
            text = pytesseract.image_to_string(image, lang=lang)
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from image: {e}")
            return ""
    
    def extract_images_from_pdf(self, pdf_path: str) -> List[Tuple[int, Image.Image]]:
        """
        Extract all images from a PDF file.
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of tuples (page_number, image)
        """
        images = []
        
        try:
            pdf_document = fitz.open(pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Get images from page
                image_list = page.get_images(full=True)
                
                for img_index, img in enumerate(image_list):
                    try:
                        # Get image bytes
                        xref = img[0]
                        base_image = pdf_document.extract_image(xref)
                        image_bytes = base_image["image"]
                        
                        # Convert to PIL Image
                        image = Image.open(io.BytesIO(image_bytes))
                        images.append((page_num + 1, image))
                        
                    except Exception as e:
                        logger.warning(f"Could not extract image {img_index} from page {page_num + 1}: {e}")
            
            pdf_document.close()
            
        except Exception as e:
            logger.error(f"Error extracting images from PDF {pdf_path}: {e}")
        
        return images
    
    def is_scanned_pdf(self, pdf_path: str, sample_pages: int = 3) -> bool:
        """
        Detect if a PDF is likely a scanned document (image-based).
        
        Args:
            pdf_path: Path to PDF file
            sample_pages: Number of pages to sample for detection
        
        Returns:
            True if PDF appears to be scanned, False otherwise
        """
        try:
            pdf_document = fitz.open(pdf_path)
            pages_to_check = min(sample_pages, len(pdf_document))
            
            text_found = 0
            for page_num in range(pages_to_check):
                page = pdf_document[page_num]
                text = page.get_text().strip()
                
                # If page has substantial text, it's not purely scanned
                if len(text) > 50:
                    text_found += 1
            
            pdf_document.close()
            
            # If most sampled pages have little text, likely scanned
            return text_found < (pages_to_check / 2)
            
        except Exception as e:
            logger.error(f"Error checking if PDF is scanned: {e}")
            return False
    
    def extract_text_from_scanned_pdf(self, pdf_path: str, lang: str = 'eng', 
                                     dpi: int = 300) -> str:
        """
        Extract text from a scanned PDF by converting pages to images and using OCR.
        
        Args:
            pdf_path: Path to PDF file
            lang: Language code for OCR
            dpi: DPI for PDF to image conversion (higher = better quality but slower)
        
        Returns:
            Extracted text from all pages
        """
        all_text = []
        
        try:
            # Convert PDF pages to images
            logger.info(f"Converting PDF to images at {dpi} DPI...")
            images = convert_from_path(pdf_path, dpi=dpi)
            
            logger.info(f"Processing {len(images)} pages with OCR...")
            for page_num, image in enumerate(images, start=1):
                logger.info(f"OCR processing page {page_num}/{len(images)}...")
                text = self.extract_text_from_image(image, lang=lang)
                
                if text:
                    all_text.append(f"\n--- Page {page_num} ---\n{text}")
            
            return "\n".join(all_text)
            
        except Exception as e:
            logger.error(f"Error extracting text from scanned PDF: {e}")
            return ""
    
    def extract_text_from_pdf_with_ocr(self, pdf_path: str, lang: str = 'eng') -> str:
        """
        Extract text from PDF, including OCR for images.
        Combines native text extraction with OCR for embedded images.
        
        Args:
            pdf_path: Path to PDF file
            lang: Language code for OCR
        
        Returns:
            Complete text extracted from PDF (native + OCR)
        """
        all_text = []
        
        try:
            pdf_document = fitz.open(pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Extract native text
                native_text = page.get_text().strip()
                
                # Extract text from images on this page
                image_list = page.get_images(full=True)
                image_texts = []
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = pdf_document.extract_image(xref)
                        image_bytes = base_image["image"]
                        
                        # Convert to PIL Image and OCR
                        image = Image.open(io.BytesIO(image_bytes))
                        ocr_text = self.extract_text_from_image(image, lang=lang)
                        
                        if ocr_text:
                            image_texts.append(f"[Image {img_index + 1} text]: {ocr_text}")
                    
                    except Exception as e:
                        logger.warning(f"Could not OCR image on page {page_num + 1}: {e}")
                
                # Combine native text and OCR text
                page_text = f"\n--- Page {page_num + 1} ---\n"
                if native_text:
                    page_text += native_text
                if image_texts:
                    page_text += "\n\n" + "\n\n".join(image_texts)
                
                all_text.append(page_text)
            
            pdf_document.close()
            
            return "\n".join(all_text)
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF with OCR: {e}")
            return ""
    
    def process_image_file(self, image_path: str, lang: str = 'eng') -> str:
        """
        Extract text from a standalone image file.
        
        Args:
            image_path: Path to image file (PNG, JPG, etc.)
            lang: Language code for OCR
        
        Returns:
            Extracted text
        """
        try:
            image = Image.open(image_path)
            return self.extract_text_from_image(image, lang=lang)
        except Exception as e:
            logger.error(f"Error processing image file {image_path}: {e}")
            return ""


def check_tesseract_installation() -> Tuple[bool, str]:
    """
    Check if Tesseract OCR is properly installed.
    
    Returns:
        Tuple of (is_installed, version_or_error_message)
    """
    try:
        version = pytesseract.get_tesseract_version()
        return True, f"Tesseract {version} installed"
    except Exception as e:
        return False, str(e)
