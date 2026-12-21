import streamlit as st
from database.db import get_clothes,save_history
from engine.outfit_generator import generate_outfits
from utils.image_utils import image_source

def render():
    st.title("Rekomendasi Outfit")
    st.caption("Foto produk asli dari URL/unggahan diprioritaskan; katalog AI lokal digunakan untuk item yang belum memiliki foto asli.")
    st.write("Masukkan kebutuhan berpakaian. Sistem akan menurunkan fakta, membentuk kandidat, lalu menghitung skor kecocokan.")
    with st.form("outfit_form"):
        c1,c2=st.columns(2)
        gender=c1.selectbox("Gender",["Perempuan","Laki-laki"])
        event=c2.selectbox("Jenis acara",["Kuliah","Hangout","Kencan","Pernikahan","Seminar","Presentasi","Wawancara kerja","Pesta","Acara formal","Acara olahraga"])
        c3,c4=st.columns(2)
        dress=c3.selectbox("Dress code",["Casual","Smart Casual","Formal"])
        style=c4.selectbox("Gaya berpakaian",["Casual","Smart Casual","Formal","Elegant","Streetwear","Minimalist","Korean Style","Vintage","Sporty"])
        c5,c6=st.columns(2)
        favorite=c5.selectbox("Warna favorit",["Bebas","Hitam","Putih","Abu-abu","Beige","Cream","Ivory","Sage","Olive","Emerald","Navy","Biru","Dusty Pink","Cokelat","Silver"])
        avoid=c6.selectbox("Warna yang dihindari",["Tidak ada","Hitam","Putih","Abu-abu","Beige","Cream","Ivory","Sage","Olive","Emerald","Navy","Biru","Dusty Pink","Cokelat","Silver"])
        liked=st.selectbox("Kategori pakaian yang disukai",["Semua","Atasan","Bawahan","Dress","Outerwear","Sepatu","Hijab atau aksesori","Aksesori tambahan"])
        submitted=st.form_submit_button("✨ Generate Outfit",use_container_width=True)
    if submitted:
        prefs={"gender":gender,"acara":event,"dress_code":dress,"formalitas":dress,"gaya":style,
               "warna_favorit":favorite,"warna_dihindari":avoid,"kategori_disukai":liked}
        facts,trace,results=generate_outfits(get_clothes(),prefs,limit=25)
        st.session_state["last_inference"]={"prefs":prefs,"facts":facts,"trace":trace,"results":results}
        if not results:
            st.warning("Belum ditemukan kombinasi yang sesuai. Coba ubah preferensi atau tambahkan data pakaian.")
            return
        save_history(event,prefs,[{"score":r["score"],"items":[x["nama_pakaian"] for x in r["items"]],"harmony":r["harmony"]} for r in results[:5]])
        st.success(f"Proses selesai. {len(results)} kandidat outfit berhasil dievaluasi.")
        st.markdown("### Rekomendasi terbaik")
        for i,r in enumerate(results[:5],1):
            with st.container(border=True):
                left,right=st.columns([4,1])
                left.markdown(f"#### #{i} · {r['harmony']} harmony")
                left.write(" · ".join(x["nama_pakaian"] for x in r["items"]))
                image_items=r["items"]
                if image_items:
                    imgcols=left.columns(min(3,len(image_items)))
                    for ic,item in zip(imgcols,image_items):
                        try:
                            ic.image(image_source(item),
                                     caption=f"{item['kategori']} · {item['nama_pakaian']}",use_container_width=True)
                        except Exception:
                            ic.caption(item["nama_pakaian"]+" (gambar tidak dapat dimuat)")
                left.caption(" | ".join(f"{x['kategori']} · {x['warna_utama']} · {x['gaya']}" for x in r["items"]))
                left.write(r["harmony_reason"])
                left.write("Alasan: "+"; ".join(r["reasons"]))
                right.markdown(f"<div class='score'>{r['score']:.1f}%</div>",unsafe_allow_html=True)
                right.progress(int(r["score"]))
                with st.expander("Rincian skor"):
                    st.dataframe([{"Kriteria":k.title(),"Skor":v,"Bobot (%)":{"acara":25,"warna":25,"preferensi":20,"gaya":15,"formalitas":10,"kategori":5}[k]} for k,v in r["components"].items()],hide_index=True,use_container_width=True)
