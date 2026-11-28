# AI Study Assistant

An AI-powered study assistant that helps students understand academic material from PDF documents.

## Features

- PDF text extraction using PyMuPDF
- OCR support for scanned pages using Tesseract
- AI-powered explanations using Google Gemini
- Optional web research using Tavily
- Streaming responses
- Exam-oriented explanations in simple language
- Download extracted PDF text

## Tech Stack

- Python
- Streamlit
- PyMuPDF
- Tesseract OCR
- Google Gemini API
- Tavily API

## Installation

1. Clone the repository
2. Install the required dependencies:

   `pip install -r requirements.txt`

3. Install Tesseract OCR separately and ensure it is available on your system.

4. Create your local `config.py` file using `config.example.py` as a template.

5. Add your own API keys to `config.py`.

6. Run the application:

   `python -m streamlit run app.py`

## Security

API keys are not included in this repository. Users must configure their own keys locally.

## Project Status

Developed as an academic project.