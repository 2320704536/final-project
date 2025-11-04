# 🌈 Synesthetic Atlas • final project • wang xinru (Secure Version)

An interactive Streamlit art-science project transforming words into sensations.

## 🔐 Security Update
This version **removes embedded tokens**.  
You must create a `.streamlit/secrets.toml` file with:

```toml
hf_token = "your_huggingface_token_here"
```

## Features
- Meaning analysis (Free Dictionary API)
- Emotion detection (HuggingFace model via secrets)
- Color palette generation (Colormind API)
- Image inspiration (Unsplash API)
- Ambient sound (Pixabay fallback)

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501
