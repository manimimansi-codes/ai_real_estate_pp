# 🏠 AI Real Estate Price Predictor

A Flask web app that predicts property prices in India using a machine learning model.

## Features
- Smart area-based BHK auto-selection (1–4 BHK)
- Strict area range validation
- Price prediction based on area, bedrooms, location, age, floor, facing
- Clean, responsive UI

## Tech Stack
- Python, Flask
- scikit-learn
- HTML/CSS/JavaScript

## Setup

```bash
# Clone
git clone https://github.com/manimimansi-codes/ai_real_estate_pp.git
cd ai_real_estate_pp

# Create virtual environment
python -m venv env
env\Scripts\activate          # Windows
# source env/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run
python app.py
