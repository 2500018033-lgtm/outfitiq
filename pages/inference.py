import streamlit as st
def render():
    st.title("Proses Inferensi AI")
    st.write("Halaman ini menampilkan jejak aturan dari rekomendasi terakhir yang dihasilkan.")
    data=st.session_state.get("last_inference")
    if not data:
        st.info("Belum ada proses inferensi pada sesi ini. Buka menu Rekomendasi Outfit dan tekan Generate Outfit terlebih dahulu.")
        return
    st.markdown("### 1. Fakta awal")
    st.json(data["prefs"])
    st.markdown("### 2. Aturan IF-THEN yang diperiksa")
    for rule in data["trace"]:
        with st.expander(f"{rule['kode']} · {rule['status']}"):
            st.write(f"IF {rule['if']} THEN {rule['then']}")
            st.write("Fakta baru:",rule["fakta_baru"])
    st.markdown("### 3. Fakta setelah inferensi")
    st.json(data["facts"])
    st.markdown("### 4. Kandidat outfit hasil evaluasi")
    for i,r in enumerate(data["results"][:5],1):
        st.write(f"**Kandidat {i} — {r['score']:.1f}%**: "+", ".join(x["nama_pakaian"] for x in r["items"]))
    st.caption("Aturan yang berstatus TERPENUHI telah menambahkan fakta baru. Aturan lain tetap ditampilkan agar proses penalaran transparan.")
