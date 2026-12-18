
import re
import nltk
from nltk.tokenize import sent_tokenize

def clean_text(text):
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^a-zA-Z0-9.,;:!? ]', '', text)
    return text.strip()

def split_clauses(text):
    cleaned_text = clean_text(text)
    clauses = sent_tokenize(cleaned_text)
    return clauses
