import re
import io
from google.cloud import vision
from django.conf import settings
from django.core.files.uploadedfile import InMemoryUploadedFile

def extract_medicines_from_image(image_file):
    """
    Accepts an image file (InMemoryUploadedFile or file-like object)
    Returns list of dicts: [{"name": "Lisinopril", "dosage": "10mg", "frequency": None, "duration_days": 30}, ...]
    """
    client = vision.ImageAnnotatorClient()
    content = image_file.read()
    image = vision.Image(content=content)
    response = client.text_detection(image=image)
    texts = response.text_annotations
    
    if not texts:
        return []
    
    full_text = texts[0].description
    
    # Pattern examples: "Lisinopril 10mg", "Metformin 500mg", "Atorvastatin 20 mg"
    # Also captures "20 mg" with space
    pattern = r'([A-Za-z]+)\s+(\d+(?:\.\d+)?)\s*(mg|mcg|g|ml)'
    matches = re.findall(pattern, full_text, re.IGNORECASE)
    
    medicines = []
    for match in matches:
        name = match[0].capitalize()
        dosage = f"{match[1]} {match[2]}"
        # Avoid duplicates
        if not any(m['name'] == name and m['dosage'] == dosage for m in medicines):
            medicines.append({
                'name': name,
                'dosage': dosage,
                'frequency': None,   # will be filled by user
                'duration_days': 30,
                'timing': []         # will be set by user
            })
    
    # If no structured pattern found, fallback to returning full text as one item?
    # In real app you might want to send full_text for manual edit.
    if not medicines:
        medicines.append({
            'name': 'Detected Medicine',
            'dosage': '',
            'frequency': None,
            'duration_days': 30,
            'timing': [],
            'full_text_hint': full_text[:200]  # for debugging
        })
    
    return medicines