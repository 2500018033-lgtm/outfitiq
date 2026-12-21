import json
import streamlit as st
from database.db import get_history,delete_history
def render():
    st.title("Riwayat Rekomendasi")
    df=get_history()
    from database.db import DB_PATH

def render():
    st.title("Riwayat Rekomendasi")

    st.write("Lokasi database:", str(DB_PATH))

    df = get_history()

    st.write("Jumlah data terbaca:", len(df))

    if df.empty:
        st.info("Belum ada riwayat.")
        return
    if df.empty:
        st.info("Belum ada riwayat. Hasil rekomendasi akan tersimpan setelah Generate Outfit dijalankan.")
        return
    st.dataframe(df[["id","dibuat_pada","acara"]],use_container_width=True,hide_index=True)
    selected=st.selectbox("Lihat detail riwayat",df["id"].tolist())
    row=df[df["id"]==selected].iloc[0]
    st.markdown("### Preferensi pengguna")
    st.json(json.loads(row["preferensi_json"]))
    st.markdown("### Hasil rekomendasi tersimpan")
    st.json(json.loads(row["hasil_json"]))
    if st.button("Hapus riwayat ini"):
        delete_history(selected); st.success("Riwayat dihapus."); st.rerun()
