# BrandX – Smart Brand Identity Generator

BrandX is a complete AI + ML web application built with Python Flask. It generates a dynamic brand identity using a Decision Tree model to predict an optimal logo color and the Google Gemini API to generate powerful cross-lingual slogans and meanings.

## Features
- **Color Prediction:** A trained Decision Tree classifier matches brand category and mood to an optimal color.
- **AI Text Generation:** Integration with Google Gemini (`gemini-1.5-flash`) for creative brand explanations and slogans in English, Tamil, and Hindi.
- **Dynamic Preview:** A futuristic, dark-themed UI built without external CSS frameworks to showcase the identity.

## Setup Instructions

1. **Prerequisites:** Please ensure you have Python 3.8+ installed.

2. **Install Dependencies:**
   Run the following command to install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Provide API Key:**
   - Copy `.env.example` to `.env`
   - Edit `.env` and paste your actual Google Gemini API Key:
     `GEMINI_API_KEY=your_actual_key`

4. **Train the Model:**
   Before running the app, you need to synthesize the machine learning model.
   ```bash
   python train_model.py
   ```
   This will output `model.pkl` in your working directory.

5. **Run the Application:**
   Start the Flask server:
   ```bash
   python app.py
   ```

6. **View Application:**
   Open your browser and navigate to: `http://127.0.0.1:5000`
