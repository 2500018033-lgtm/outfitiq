import streamlit as st
from pathlib import Path
from database.db import get_clothes, save_clothing, delete_clothing, bulk_update_clothing_images
from utils.image_utils import image_source, save_uploaded_image

CATS=["Atasan","Bawahan","Dress","Outerwear","Sepatu","Hijab atau aksesori","Aksesori tambahan"]
COLORS=["Hitam","Putih","Abu-abu","Silver","Beige","Cream","Ivory","Cokelat","Sage","Olive","Emerald","Navy","Biru","Dusty Pink"]
STYLES=["Casual","Smart Casual","Formal","Elegant","Streetwear","Minimalist","Korean Style","Vintage","Sporty"]


def render():
    st.title("Manajemen Data Pakaian")
    st.write("Kelola koleksi pakaian dan foto produk asli. Kamu bisa memasukkan URL foto untuk banyak pakaian sekaligus menggunakan template CSV, tanpa mengunggah satu per satu.")
    df=get_clothes()

    with st.expander("📦 Impor foto produk asli secara massal", expanded=False):
        st.write("Unduh template CSV, isi kolom **url_gambar** dengan tautan langsung ke foto produk, lalu unggah kembali. Satu baris untuk satu ID pakaian.")
        template = df[["id_pakaian", "nama_pakaian", "kategori", "warna_utama"]].copy()
        template["url_gambar"] = ""
        st.download_button("⬇️ Unduh template foto_produk.csv", data=template.to_csv(index=False).encode("utf-8-sig"), file_name="foto_produk.csv", mime="text/csv", use_container_width=True)
        st.caption("Gunakan URL gambar langsung yang diawali http:// atau https://. Pastikan sumber mengizinkan gambar ditampilkan dari website lain.")
        csv_file = st.file_uploader("Unggah CSV yang sudah diisi URL foto", type=["csv"], key="bulk_photo_csv")
        if csv_file is not None:
            try:
                import pandas as pd
                bulk_df = pd.read_csv(csv_file, dtype=str).fillna("")
                required = {"id_pakaian", "url_gambar"}
                if not required.issubset(set(bulk_df.columns)):
                    st.error("Kolom wajib belum lengkap. Pastikan ada id_pakaian dan url_gambar.")
                else:
                    nonempty = bulk_df[bulk_df["url_gambar"].str.strip() != ""]
                    invalid = nonempty[~nonempty["url_gambar"].str.strip().str.match(r"^https?://", case=False)]
                    if len(invalid):
                        st.error("Ada URL tidak valid. Setiap URL foto harus diawali http:// atau https://.")
                    elif st.button("Simpan semua URL foto ke katalog", type="primary", key="apply_bulk_photos"):
                        updated, missing = bulk_update_clothing_images(nonempty.to_dict("records"))
                        st.success(f"Berhasil memperbarui {updated} foto produk.")
                        if missing:
                            st.warning("ID berikut tidak ditemukan: " + ", ".join(missing))
                        st.rerun()
                    else:
                        st.info(f"Terdeteksi {len(nonempty)} URL foto yang siap diimpor. Baris kosong akan dilewati.")
            except Exception as exc:
                st.error(f"File CSV tidak dapat dibaca: {exc}")
    with st.expander("➕ Tambahkan / edit pakaian",expanded=False):
        ids=["Data baru"]+df["id_pakaian"].tolist()
        selected=st.selectbox("Pilih ID untuk diedit (atau Data baru)",ids)
        old={}
        if selected!="Data baru":
            old=df[df["id_pakaian"]==selected].iloc[0].to_dict()
        c1,c2=st.columns(2)
        item_id=c1.text_input("ID pakaian",value=old.get("id_pakaian",""),key="clothing_id")
        name=c2.text_input("Nama pakaian",value=old.get("nama_pakaian",""),key="clothing_name")
        c3,c4=st.columns(2)
        cat=c3.selectbox("Kategori",CATS,index=CATS.index(old["kategori"]) if old.get("kategori") in CATS else 0,key="clothing_cat")
        color=c4.selectbox("Warna utama",COLORS,index=COLORS.index(old["warna_utama"]) if old.get("warna_utama") in COLORS else 0,key="clothing_color")
        c5,c6=st.columns(2)
        style=c5.selectbox("Gaya",STYLES,index=STYLES.index(old["gaya"]) if old.get("gaya") in STYLES else 0,key="clothing_style")
        formal_options=["Casual","Smart Casual","Formal"]
        formal=c6.selectbox("Formalitas",formal_options,index=formal_options.index(old["formalitas"]) if old.get("formalitas") in formal_options else 0,key="clothing_formal")
        gender_options=["Unisex","Perempuan","Laki-laki"]
        gender=st.selectbox("Gender",gender_options,index=gender_options.index(old.get("gender","Unisex")) if old.get("gender") in gender_options else 0,key="clothing_gender")
        events=st.text_input("Acara sesuai (pisahkan dengan titik koma)",value=old.get("acara_sesuai","Kuliah;Hangout"),key="clothing_events")
        desc=st.text_area("Deskripsi",value=old.get("deskripsi",""),key="clothing_desc")
        st.markdown("**Foto pakaian**")
        st.caption("Foto asli dari URL atau unggahan akan ditampilkan. Jika belum ada foto, sistem menampilkan placeholder netral.")
        current_image=old.get("gambar_url","")
        if current_image:
            st.image(image_source({**old, "kategori": old.get("kategori", cat), "gambar_url": current_image}),caption="Foto saat ini",width=180)
        uploaded=st.file_uploader("Unggah foto (JPG, JPEG, PNG, WEBP)",type=["jpg","jpeg","png","webp"],key="clothing_photo")
        image_url=st.text_input("Atau masukkan URL gambar",value=current_image if str(current_image).startswith(("http://","https://")) else "",key="clothing_image_url")
        if st.button("Simpan data pakaian",type="primary",use_container_width=True):
            if not item_id.strip() or not name.strip():
                st.error("ID dan nama pakaian wajib diisi.")
            else:
                try:
                    image_value=image_url.strip() or current_image
                    if uploaded is not None:
                        image_value=save_uploaded_image(uploaded,item_id.strip())
                    save_clothing({"id_pakaian":item_id.strip(),"nama_pakaian":name.strip(),"kategori":cat,"warna_utama":color,
                                   "warna_sekunder":"","gaya":style,"formalitas":formal,"gender":gender,"acara_sesuai":events,
                                   "deskripsi":desc,"gambar_url":image_value})
                    st.success("Data pakaian berhasil disimpan.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal menyimpan foto/data: {exc}")

    st.markdown("### Koleksi pakaian")
    if df.empty:
        st.info("Belum ada data pakaian.")
    else:
        search=st.text_input("Cari nama pakaian atau kategori",placeholder="Contoh: kemeja, sepatu, atasan...")
        filtered=df.copy()
        if search.strip():
            mask=(filtered["nama_pakaian"].astype(str).str.contains(search,case=False,na=False) |
                  filtered["kategori"].astype(str).str.contains(search,case=False,na=False))
            filtered=filtered[mask]
        st.caption(f"Menampilkan {len(filtered)} dari {len(df)} item. Gunakan impor CSV massal untuk mengisi banyak foto sekaligus; item tanpa foto asli akan memakai placeholder netral.")
        cards=st.columns(3)
        for index,(_,item) in enumerate(filtered.iterrows()):
            with cards[index%3]:
                with st.container(border=True):
                    st.image(image_source(item.to_dict()),use_container_width=True)
                    st.markdown(f"**{item['nama_pakaian']}**")
                    st.caption(f"{item['kategori']} · {item['warna_utama']} · {item['gaya']}")
                    st.caption(f"ID: {item['id_pakaian']} · {item['formalitas']}")
                    if item.get("deskripsi"):
                        st.write(str(item["deskripsi"]))

        st.markdown("### Hapus data")
        target=st.selectbox("Pilih ID yang akan dihapus",df["id_pakaian"].tolist(),key="delete_item")
        if st.button("Hapus pakaian",type="secondary"):
            delete_clothing(target)
            st.success("Data dihapus.")
            st.rerun()
