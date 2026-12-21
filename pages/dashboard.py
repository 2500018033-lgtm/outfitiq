import streamlit as st
from database.db import get_clothes,get_rules,get_history,get_events
def render():
    st.title("OUTFITIQ")
    st.subheader("Temukan kombinasi outfit yang selaras dengan acara dan gaya personalmu.")
    st.write("Sistem pakar berbasis aturan yang menggabungkan inferensi Forward Chaining dan evaluasi Rule-Based Scoring.")
    clothes=get_clothes(); rules=get_rules(); hist=get_history(); events=get_events()
    a,b,c,d=st.columns(4)
    a.metric("Data pakaian",len(clothes)); b.metric("Kategori",clothes["kategori"].nunique())
    c.metric("Aturan pakar",len(rules)); d.metric("Riwayat rekomendasi",len(hist))
    st.markdown("### Cara kerja sistem")
    x,y,z=st.columns(3)
    x.info("**01 · Inferensi**\n\nInput pengguna diproses menjadi fakta dan aturan IF-THEN.")
    y.info("**02 · Kombinasi**\n\nSistem membentuk kandidat pakaian yang valid.")
    z.info("**03 · Evaluasi**\n\nSetiap kandidat diberi skor dan diurutkan.")
    st.markdown("### Cakupan acara")
    st.dataframe(events[["nama_acara","formalitas","gaya_disarankan"]],use_container_width=True,hide_index=True)
