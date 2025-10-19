import pytesseract
from PIL import Image

    # Open an image using Pillow
img = Image.open('image.png')

    # Perform OCR
text = pytesseract.image_to_string(img)
print(text)