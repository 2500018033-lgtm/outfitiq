import streamlit as st
from pathlib import Path
from database.db import init_db
from pages.dashboard import render as dashboard
from pages.recommendation import render as recommendation
from pages.inference import render as inference
from pages.knowledge import render as knowledge
from pages.manage_clothes import render as manage
from pages.history import render as history
from pages.outfit_scanner import render as scanner

st.set_page_config(page_title="OUTFITIQ | Expert System",page_icon="🌿",layout="wide")
css = Path(__file__).parent/"assets"/"style.css"
if css.exists():
    st.markdown(f"<style>{css.read_text(encoding='utf-8')}</style>",unsafe_allow_html=True)
init_db()
st.sidebar.markdown("# 🌿 OUTFITIQ")
st.sidebar.caption("Intelligent Outfit Recommendation")
menu = st.sidebar.radio("NAVIGASI",["Dashboard","Rekomendasi Outfit","AI Outfit Scanner","Proses Inferensi AI","Knowledge Base","Manajemen Pakaian","Riwayat Rekomendasi"])
st.sidebar.markdown("---")
st.sidebar.caption("Expert System · Forward Chaining · Rule-Based Scoring")
if menu=="Dashboard": dashboard()
elif menu=="Rekomendasi Outfit": recommendation()
elif menu=="AI Outfit Scanner": scanner()
elif menu=="Proses Inferensi AI": inference()
elif menu=="Knowledge Base": knowledge()
elif menu=="Manajemen Pakaian": manage()
else: history()
