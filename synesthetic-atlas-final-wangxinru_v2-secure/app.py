import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from PIL import Image

# ---------------------- CONFIG ----------------------
st.set_page_config(page_title="Synesthetic Atlas • final project • wang xinru", page_icon="💫", layout="wide")

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
  background: linear-gradient(135deg, #dbeafe 0%, #e0e7ff 40%, #f0f9ff 100%);
  background-attachment: fixed;
}
[data-testid="stSidebar"] {
  background: rgba(255,255,255,0.6);
}
h1, h2, h3, p, label {
  color: #1e293b !important;
}
.block-container {
  backdrop-filter: blur(8px);
  border-radius: 20px;
  padding: 2rem;
  background: rgba(255,255,255,0.4);
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}
.glass {
  background: rgba(255,255,255,0.45);
  border-radius: 16px;
  padding: 16px 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

st.title("💫 Synesthetic Atlas • final project • wang xinru")
st.caption("Transform words into sensations of color, sound, and emotion.")

# ---------------------- SIDEBAR ----------------------
with st.sidebar:
    st.header("🔤 Enter a word")
    word = st.text_input("Type a concept (e.g., rain, jazz, coffee, dream)", "dream")
    run = st.button("✨ Generate Sensory Map", use_container_width=True)

# ---------------------- API HELPERS ----------------------
@st.cache_data(ttl=600)
def get_meaning(word):
    try:
        r = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=15)
        if r.status_code == 200:
            data = r.json()[0]
            meaning = data["meanings"][0]["definitions"][0]["definition"]
            example = data["meanings"][0]["definitions"][0].get("example", "")
            return meaning, example
    except Exception:
        pass
    return "No definition found.", ""

@st.cache_data(ttl=600)
def get_emotion(word):
    try:
        token = st.secrets.get("hf_token", None)
        if not token:
            return {"error": "Missing Hugging Face token in secrets."}
        r = requests.post("https://api-inference.huggingface.co/models/j-hartmann/emotion-english-distilroberta-base",
                          headers={"Authorization": f"Bearer {token}"},
                          json={"inputs": word})
        if r.status_code == 200:
            data = r.json()
            emotions = {d["label"]: d["score"] for d in data[0]}
            return emotions
        else:
            return {"neutral": 1.0}
    except Exception:
        return {"neutral": 1.0}

@st.cache_data(ttl=600)
def get_colors():
    try:
        r = requests.post("http://colormind.io/api/", json={"model": "default"})
        if r.status_code == 200:
            return r.json()["result"]
    except Exception:
        pass
    return [[200,200,200],[180,180,180],[160,160,160],[140,140,140],[120,120,120]]

@st.cache_data(ttl=600)
def get_image(word):
    try:
        url = f"https://source.unsplash.com/800x600/?{word}"
        return url
    except Exception:
        return ""

# ---------------------- MAIN ----------------------
if run and word:
    st.subheader(f"🌈 Sensory Map for '{word}'")

    # Meaning
    with st.spinner("Fetching definition..."):
        meaning, example = get_meaning(word)
    st.markdown(f"<div class='glass'><h3>🧠 Meaning</h3><p>{meaning}</p><p style='opacity:0.7'><i>{example}</i></p></div>", unsafe_allow_html=True)

    # Emotion
    with st.spinner("Analyzing emotion..."):
        emotions = get_emotion(word)
    if "error" in emotions:
        st.warning("⚠️ Missing Hugging Face token. Please set your token in Streamlit secrets.")
    else:
        emo_df = pd.DataFrame(list(emotions.items()), columns=["Emotion", "Score"]).sort_values("Score", ascending=False)
        fig = px.bar(emo_df, x="Emotion", y="Score", title="Emotion Profile", color="Emotion",
                     color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig, use_container_width=True)

    # Colors
    with st.spinner("Generating color palette..."):
        palette = get_colors()
    st.markdown("<h3>🎨 Color Palette</h3>", unsafe_allow_html=True)
    cols = st.columns(len(palette))
    for i, rgb in enumerate(palette):
        hex_code = '#%02x%02x%02x' % tuple(rgb)
        cols[i].markdown(f"<div style='background:{hex_code};height:80px;border-radius:10px'></div><p style='text-align:center'>{hex_code}</p>", unsafe_allow_html=True)

    # Image
    with st.spinner("Loading imagery..."):
        img_url = get_image(word)
        st.markdown("<h3>📸 Visual Atmosphere</h3>", unsafe_allow_html=True)
        st.image(img_url, use_column_width=True)

    # Sound
    st.markdown("<h3>🎧 Soundscape</h3>", unsafe_allow_html=True)
    st.audio("https://cdn.pixabay.com/download/audio/2022/03/15/audio_b9b733d85f.mp3?filename=dreamy-ambient-110857.mp3")

    # Footer
    st.markdown("---")
    st.markdown("<p style='text-align:center;opacity:.7'>Created by Wang Xinru — Synesthetic Atlas • final project</p>", unsafe_allow_html=True)
else:
    st.info("Enter a word and click '✨ Generate Sensory Map' to begin.")
