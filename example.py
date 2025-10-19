#!/usr/bin/env python3
"""
Simple PDF Loader Example

A basic example of how to use the PDF loading functionality.
"""

from script import load_pdf, save_extracted_text
import os

def example_usage():
    """
    Example of how to use the PDF loader functions.
    """
    # Example 1: Load a PDF file
    pdf_file = "datav1.pdf"  # Replace with your PDF file path
    
    if os.path.exists(pdf_file):
        print(f"Loading PDF: {pdf_file}")
        
        # Load with auto-detection of best library
        text = load_pdf(pdf_file, method="auto")
        
        if text:
            print(f"Successfully extracted {len(text)} characters")
            print("First 200 characters:")
            print(text[:200])
            
            # Save to text file
            output_file = "extracted_text.txt"
            save_extracted_text(text, output_file)
        else:
            print("Failed to extract text from PDF")
    else:
        print(f"PDF file '{pdf_file}' not found!")
        print("Please update the 'pdf_file' variable with the path to your PDF")

if __name__ == "__main__":
    example_usage()
