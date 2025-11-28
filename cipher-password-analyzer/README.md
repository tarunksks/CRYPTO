# Cipher-Based Password Strength Analyzer

A Flask mini-project that evaluates passwords using a combined Caesar-shift pattern detector, Playfair-style digram frequency analysis, entropy, length, and character diversity.

## Features
- Detects alphabetic or numeric Caesar sequences and highlights them.
- Computes common English digram ratios inspired by Playfair cipher statistics.
- Calculates Shannon entropy, length bonus, and character class diversity.
- Returns score (0–100) plus Strong/Moderate/Weak labels in real time.
- Bootstrap 5 frontend with live preview and progress bar.

## Project Structure
```
cipher-password-analyzer/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
flask --app app run
```

Open http://127.0.0.1:5000/ in your browser.

## Deployment
- Use `gunicorn app:app` for production (Linux/macOS) or a WSGI-compatible host.
- Configure HTTPS/Reverse proxy for security.

## Screenshots (textual mockup)
```
Score: 73 – Moderate
Entropy: 3.2 bits
Caesar penalty: -40
Digram penalty: -10
```

## Testing
- POST `/analyze` with JSON `{"password": "Password123"}`.
- Verify JSON response includes score, label, penalties, and highlight indices.

