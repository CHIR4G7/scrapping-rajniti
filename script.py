#!/usr/bin/env python3
"""
PDF Loader Script

This script provides multiple methods to load and extract text from PDF files.
It includes examples using different libraries: PyPDF2, pdfplumber, and fitz (PyMuPDF).
"""

import os
import sys
from pathlib import Path
from typing import Optional, List


def load_pdf_with_pypdf2(pdf_path: str) -> str:
    """
    Load PDF using PyPDF2 library.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text from the PDF
    """
    try:
        import PyPDF2
        
        text = ""
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            print(f"Number of pages: {len(pdf_reader.pages)}")
            
            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page_text
                
        return text
        
    except ImportError:
        print("PyPDF2 not installed. Install with: pip install PyPDF2")
        return ""
    except Exception as e:
        print(f"Error loading PDF with PyPDF2: {e}")
        return ""


def load_pdf_with_pdfplumber(pdf_path: str) -> str:
    """
    Load PDF using pdfplumber library (better for tables and formatting).
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text from the PDF
    """
    try:
        import pdfplumber
        
        text = ""
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Number of pages: {len(pdf.pages)}")
            
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Page {page_num + 1} ---\n"
                    text += page_text
                    
        return text
        
    except ImportError:
        print("pdfplumber not installed. Install with: pip install pdfplumber")
        return ""
    except Exception as e:
        print(f"Error loading PDF with pdfplumber: {e}")
        return ""


def load_pdf_with_fitz(pdf_path: str) -> str:
    """
    Load PDF using PyMuPDF (fitz) library.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text from the PDF
    """
    try:
        import fitz  # PyMuPDF
        
        text = ""
        doc = fitz.open(pdf_path)
        
        print(f"Number of pages: {doc.page_count}")
        
        for page_num in range(doc.page_count):
            page = doc[page_num]
            page_text = page.get_text()
            text += f"\n--- Page {page_num + 1} ---\n"
            text += page_text
            
        doc.close()
        return text
        
    except ImportError:
        print("PyMuPDF not installed. Install with: pip install PyMuPDF")
        return ""
    except Exception as e:
        print(f"Error loading PDF with PyMuPDF: {e}")
        return ""


def get_pdf_metadata(pdf_path: str) -> dict:
    """
    Extract metadata from PDF file.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        dict: PDF metadata
    """
    try:
        import PyPDF2
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            metadata = pdf_reader.metadata
            
            return {
                'title': metadata.get('/Title', 'N/A'),
                'author': metadata.get('/Author', 'N/A'),
                'subject': metadata.get('/Subject', 'N/A'),
                'creator': metadata.get('/Creator', 'N/A'),
                'producer': metadata.get('/Producer', 'N/A'),
                'creation_date': metadata.get('/CreationDate', 'N/A'),
                'modification_date': metadata.get('/ModDate', 'N/A'),
                'pages': len(pdf_reader.pages)
            }
            
    except Exception as e:
        print(f"Error extracting metadata: {e}")
        return {}


def load_pdf(pdf_path: str, method: str = "auto") -> str:
    """
    Load PDF with specified method or auto-detect best available library.
    
    Args:
        pdf_path (str): Path to the PDF file
        method (str): Method to use ('pypdf2', 'pdfplumber', 'fitz', or 'auto')
        
    Returns:
        str: Extracted text from the PDF
    """
    if not os.path.exists(pdf_path):
        print(f"Error: File '{pdf_path}' not found!")
        return ""
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"Warning: '{pdf_path}' may not be a PDF file")
    
    print(f"Loading PDF: {pdf_path}")
    print(f"File size: {os.path.getsize(pdf_path)} bytes")
    
    # Extract metadata
    metadata = get_pdf_metadata(pdf_path)
    if metadata:
        print("\nPDF Metadata:")
        for key, value in metadata.items():
            print(f"  {key.capitalize()}: {value}")
        print()
    
    if method == "auto":
        # Try libraries in order of preference
        methods = [
            ("pdfplumber", load_pdf_with_pdfplumber),
            ("fitz", load_pdf_with_fitz),
            ("pypdf2", load_pdf_with_pypdf2)
        ]
        
        for method_name, method_func in methods:
            text = method_func(pdf_path)
            if text.strip():
                print(f"Successfully loaded PDF using {method_name}")
                return text
        
        print("Failed to load PDF with any available library")
        return ""
    
    elif method == "pypdf2":
        return load_pdf_with_pypdf2(pdf_path)
    elif method == "pdfplumber":
        return load_pdf_with_pdfplumber(pdf_path)
    elif method == "fitz":
        return load_pdf_with_fitz(pdf_path)
    else:
        print(f"Unknown method: {method}")
        return ""


def save_extracted_text(text: str, output_path: str):
    """
    Save extracted text to a file.
    
    Args:
        text (str): Extracted text
        output_path (str): Path to save the text file
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as file:
            file.write(text)
        print(f"Text saved to: {output_path}")
    except Exception as e:
        print(f"Error saving text: {e}")


def main():
    """
    Main function to demonstrate PDF loading.
    """
    # Example usage
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        # Prompt user for PDF path
        pdf_path = input("Enter path to PDF file: ").strip()
        
        # Handle quoted paths
        if pdf_path.startswith('"') and pdf_path.endswith('"'):
            pdf_path = pdf_path[1:-1]
        elif pdf_path.startswith("'") and pdf_path.endswith("'"):
            pdf_path = pdf_path[1:-1]
    
    if not pdf_path:
        print("No PDF path provided!")
        return
    
    # Load the PDF
    text = load_pdf(pdf_path, method="auto")
    
    if text:
        print(f"\n{'='*50}")
        print("EXTRACTED TEXT:")
        print(f"{'='*50}")
        print(text[:1000])  # Show first 1000 characters
        
        if len(text) > 1000:
            print(f"\n... (truncated, total length: {len(text)} characters)")
        
        # Option to save to file
        save_choice = input("\nSave extracted text to file? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes']:
            output_path = f"{Path(pdf_path).stem}_extracted.txt"
            save_extracted_text(text, output_path)
    else:
        print("Failed to extract text from PDF")


if __name__ == "__main__":
    # Install required packages if not available
    required_packages = ["PyPDF2", "pdfplumber", "PyMuPDF"]
    
    print("PDF Loader Script")
    print("================")
    print("This script can load PDF files using multiple libraries.")
    print("Install required packages with:")
    for package in required_packages:
        print(f"  pip install {package}")
    print()
    
    main()