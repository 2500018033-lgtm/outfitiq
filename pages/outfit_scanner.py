import streamlit as st
from database.db import get_clothes, save_history
from engine.outfit_generator import generate_outfits
from utils.image_utils import image_source

# Kriteria dibuat eksplisit agar hasil pemeriksaan dapat dijelaskan.
EVENT_RULES = {
    "Kuliah": {
        "target": "Smart Casual",
        "allowed_formality": ["Casual", "Smart Casual", "Formal"],
        "note": "Pilih pakaian yang rapi, nyaman, dan sesuai aturan kampus.",
        "strict": False,
    },
    "Hangout": {
        "target": "Casual",
        "allowed_formality": ["Casual", "Smart Casual", "Formal"],
        "note": "Gaya santai hingga smart casual umumnya sesuai.",
        "strict": False,
    },
    "Kencan": {
        "target": "Smart Casual",
        "allowed_formality": ["Smart Casual", "Formal"],
        "note": "Sesuaikan pakaian dengan tempat dan aktivitas.",
        "strict": False,
    },
    "Pernikahan": {
        "target": "Formal",
        "allowed_formality": ["Smart Casual", "Formal"],
        "note": "Ikuti dress code pada undangan.",
        "strict": True,
    },
    "Seminar": {
        "target": "Formal",
        "allowed_formality": ["Smart Casual", "Formal"],
        "note": "Tampilan rapi dan profesional lebih disarankan.",
        "strict": True,
    },
    "Presentasi": {
        "target": "Formal",
        "allowed_formality": ["Smart Casual", "Formal"],
        "note": "Pilih pakaian rapi yang mendukung kesan profesional.",
        "strict": True,
    },
    "Wawancara kerja": {
        "target": "Formal",
        "allowed_formality": ["Formal"],
        "note": "Utamakan pakaian profesional.",
        "strict": True,
    },
    "Pesta": {
        "target": "Formal",
        "allowed_formality": ["Smart Casual", "Formal"],
        "note": "Sesuaikan dengan tema dan dress code pesta.",
        "strict": True,
    },
    "Acara formal": {
        "target": "Formal",
        "allowed_formality": ["Formal"],
        "note": "Utamakan pakaian formal dan ikuti ketentuan penyelenggara.",
        "strict": True,
    },
    "Acara olahraga": {
        "target": "Casual",
        "allowed_formality": ["Casual", "Smart Casual"],
        "note": "Gunakan pakaian yang mendukung gerak dan aktivitas.",
        "strict": False,
    },
}

TOP_TYPES = [
    "Tank top", "Kaos", "Polo shirt", "Blouse", "Kemeja", "Tunik",
    "Sweater / knit top", "Dress", "Tidak yakin"
]
BOTTOM_TYPES = [
    "Celana bahan", "Celana jeans", "Celana chino", "Rok", "Tidak terlihat / tidak yakin"
]
SHOE_TYPES = [
    "Pantofel / oxford / loafers", "Flat shoes", "Heels", "Sneakers",
    "Sandal", "Tidak terlihat / tidak yakin"
]


def evaluate_outfit(event, top_type, sleeve, outer, bottom, shoes, formality, dress_code):
    rule = EVENT_RULES[event]
    score = 100
    reasons = []
    blockers = []

    # Aturan utama untuk acara formal dan semi-formal.
    if event in ("Acara formal", "Wawancara kerja"):
        if top_type in ("Tank top", "Kaos", "Polo shirt"):
            score -= 55
            blockers.append(f"{top_type} bukan pilihan atasan yang direkomendasikan untuk {event.lower()}.")
        elif top_type == "Tidak yakin":
            score -= 15
            reasons.append("Jenis atasan belum dapat dipastikan; periksa kembali sebelum berangkat.")
        else:
            reasons.append(f"{top_type} lebih mendekati standar atasan formal.")

        if formality != "Formal":
            score -= 35
            blockers.append(f"Formalitas yang dipilih adalah {formality}, sedangkan acara ini membutuhkan Formal.")
    elif event in ("Pernikahan", "Seminar", "Presentasi", "Pesta"):
        if top_type == "Tank top" and not outer:
            score -= 45
            blockers.append("Tank top tanpa outer kurang sesuai untuk acara yang membutuhkan tampilan rapi.")
        elif top_type in ("Kaos", "Polo shirt") and formality == "Casual":
            score -= 30
            blockers.append(f"{top_type} dengan gaya Casual terlalu santai untuk {event.lower()}.")
        if formality == "Casual":
            score -= 30
            blockers.append(f"Formalitas Casual kurang sesuai; disarankan {rule['target']} atau Formal.")
    else:
        if event == "Kuliah" and top_type == "Tank top" and not outer:
            score -= 50
            blockers.append("Tank top tanpa outer kurang memenuhi kriteria kerapian yang ditetapkan OUTFITIQ untuk kuliah.")
        elif event == "Kuliah" and top_type == "Tank top" and outer:
            reasons.append("Tank top dilapisi outer; pastikan outer tetap dikenakan saat berada di kampus.")
        elif top_type in ("Blouse", "Kemeja", "Tunik", "Sweater / knit top"):
            reasons.append(f"{top_type} umumnya dapat menjadi pilihan rapi untuk kuliah.")

    if sleeve == "Tanpa lengan" and not outer and event in ("Kuliah", "Seminar", "Presentasi", "Wawancara kerja", "Acara formal"):
        if top_type != "Tank top":
            score -= 20
            blockers.append("Atasan tanpa lengan tanpa outer kurang direkomendasikan untuk acara ini.")

    if bottom == "Celana jeans" and event in ("Wawancara kerja", "Acara formal"):
        score -= 25
        blockers.append("Celana jeans umumnya terlalu kasual untuk acara ini.")
    if bottom == "Tidak terlihat / tidak yakin":
        score -= 5
        reasons.append("Bawahan tidak terlihat jelas atau belum dikonfirmasi.")

    if shoes == "Sneakers" and event in ("Wawancara kerja", "Acara formal"):
        score -= 15
        blockers.append("Sneakers kurang formal untuk acara ini; pertimbangkan pantofel, oxford, atau sepatu formal.")
    if shoes == "Sandal" and event in ("Pernikahan", "Seminar", "Presentasi", "Wawancara kerja", "Acara formal"):
        score -= 20
        blockers.append("Sandal kurang sesuai dengan tingkat formalitas acara.")

    if formality not in rule["allowed_formality"]:
        score -= 25
        blockers.append(f"Tingkat formalitas {formality} tidak termasuk tingkat yang disarankan untuk {event}.")
    elif formality == rule["target"]:
        reasons.append(f"Tingkat formalitas {formality} sesuai dengan target acara.")
    else:
        reasons.append(f"Tingkat formalitas {formality} masih dapat diterima, tetapi target yang disarankan adalah {rule['target']}.")

    if dress_code != "Tidak ada" and formality != dress_code:
        score -= 30
        blockers.append(f"Outfit belum memenuhi dress code yang dipilih, yaitu {dress_code}.")

    score = max(0, min(100, score))
    # Blocker penting tidak boleh lolos hanya karena skor komponen lain tinggi.
    status = "Kurang sesuai" if blockers or score < 70 else "Sesuai"
    if not reasons:
        reasons.append(rule["note"])
    return score, status, blockers + reasons


def _recommendations(result):
    target = EVENT_RULES[result["event"]]["target"]
    desired_formality = result["dress_code"] if result["dress_code"] != "Tidak ada" else target
    preferred_style = "Formal" if desired_formality == "Formal" else "Smart Casual"
    prefs = {
        "gender": result["gender"],
        "acara": result["event"],
        "dress_code": desired_formality,
        "formalitas": desired_formality,
        "gaya": preferred_style,
        "warna_favorit": result["color"],
        "warna_dihindari": "Tidak ada",
        "kategori_disukai": "Semua",
    }
    _, _, outfits = generate_outfits(get_clothes(), prefs, limit=40)

    # Untuk acara formal, prioritaskan kombinasi yang tidak mengandung item casual.
    if desired_formality == "Formal":
        formal = [
            outfit for outfit in outfits
            if all(item.get("formalitas") == "Formal" for item in outfit["items"]
                   if item.get("kategori") in ("Atasan", "Bawahan", "Dress", "Outerwear", "Sepatu"))
        ]
        if formal:
            outfits = formal
    return prefs, outfits


def render_manual():
    st.title("📷 Pemeriksaan Outfit Manual")
    st.write("Pilih acara, ambil foto outfit, lalu periksa kecocokannya. Jika kurang sesuai, OUTFITIQ menampilkan kombinasi pengganti dari katalog pakaian beserta foto produknya.")
    st.info(
        "Catatan kemampuan: pada versi ini foto digunakan sebagai dokumentasi. "
        "Jenis pakaian dan atribut masih dikonfirmasi oleh pengguna; sistem belum melakukan deteksi visual otomatis."
    )

    event = st.selectbox("Acara yang akan dihadiri", list(EVENT_RULES.keys()), key="scanner_event_v2")
    st.caption(EVENT_RULES[event]["note"])

    camera_col, upload_col = st.columns(2)
    with camera_col:
        photo = st.camera_input("Ambil foto outfit")
    with upload_col:
        uploaded = st.file_uploader("Atau unggah foto outfit", type=["jpg", "jpeg", "png", "webp"], key="scanner_upload_v2")
    image = photo if photo is not None else uploaded
    if image is not None:
        st.image(image, caption="Foto outfit yang diperiksa", use_container_width=True)

    st.markdown("### Konfirmasi atribut pakaian")
    st.caption("Pilih sesuai pakaian yang benar-benar terlihat pada foto. Jika tidak terlihat, pilih opsi tidak terlihat/tidak yakin.")
    c1, c2 = st.columns(2)
    with c1:
        gender = st.selectbox("Gender koleksi rekomendasi", ["Perempuan", "Laki-laki"], key="scanner_gender_v2")
        top_type = st.selectbox("Jenis atasan / pakaian utama", TOP_TYPES, key="scanner_top_v2")
        sleeve = st.selectbox("Model lengan", ["Lengan panjang", "Lengan pendek", "Tanpa lengan", "Tidak yakin"], key="scanner_sleeve_v2")
        outer = st.checkbox("Memakai outer tertutup (blazer/cardigan/jaket) di atas atasan", key="scanner_outer_v2")
        bottom = st.selectbox("Jenis bawahan", BOTTOM_TYPES, key="scanner_bottom_v2")
    with c2:
        shoes = st.selectbox("Jenis alas kaki", SHOE_TYPES, key="scanner_shoes_v2")
        color = st.selectbox(
            "Warna utama outfit",
            ["Hitam", "Putih", "Abu-abu", "Beige", "Cream", "Ivory", "Cokelat", "Sage", "Olive", "Emerald", "Navy", "Biru", "Dusty Pink", "Merah", "Kuning", "Ungu", "Oranye", "Silver"],
            key="scanner_color_v2",
        )
        formality = st.selectbox("Tingkat formalitas outfit saat ini", ["Casual", "Smart Casual", "Formal"], key="scanner_formality_v2")
        dress_code = st.selectbox("Dress code acara (jika diketahui)", ["Tidak ada", "Casual", "Smart Casual", "Formal"], key="scanner_dress_v2")

    if st.button("🔍 Periksa Kecocokan Outfit", type="primary", use_container_width=True):
        if image is None:
            st.warning("Ambil foto atau unggah foto terlebih dahulu.")
        else:
            score, status, reasons = evaluate_outfit(
                event, top_type, sleeve, outer, bottom, shoes, formality, dress_code
            )
            result = {
                "event": event, "score": score, "status": status, "reasons": reasons,
                "gender": gender, "style": "Formal" if EVENT_RULES[event]["target"] == "Formal" else "Smart Casual",
                "color": color, "formality": formality, "dress_code": dress_code,
                "top_type": top_type, "sleeve": sleeve, "outer": outer,
                "bottom": bottom, "shoes": shoes,
            }
            st.session_state["scanner_result"] = result

    result = st.session_state.get("scanner_result")
    if result:
        st.divider()
        st.subheader("Hasil pemeriksaan")
        st.write(f"**Acara:** {result['event']}")
        if result["status"] == "Sesuai":
            st.success(f"OUTFIT SESUAI — skor {result['score']}/100")
        else:
            st.error(f"OUTFIT KURANG SESUAI — skor {result['score']}/100")
        st.progress(result["score"] / 100)
        for reason in result["reasons"]:
            st.write("• " + reason)

        st.caption(
            "Hasil merupakan evaluasi berbasis aturan dari atribut yang dikonfirmasi pengguna, "
            "bukan deteksi visual otomatis. Periksa juga dress code resmi penyelenggara."
        )

        if result["status"] == "Kurang sesuai":
            st.markdown("## Rekomendasi outfit pengganti")
            st.write(f"Berikut alternatif dari katalog OUTFITIQ yang diprioritaskan untuk acara **{result['event']}**.")
            prefs, outfits = _recommendations(result)
            if not outfits:
                st.warning("Belum ada kombinasi yang memenuhi filter katalog. Tambahkan pakaian formal yang sesuai melalui menu Manajemen Pakaian.")
            else:
                shown = 0
                for index, outfit in enumerate(outfits, 1):
                    # Skip candidates without a core top/dress + bottom/shoes.
                    cats = {item.get("kategori") for item in outfit["items"]}
                    if not (("Atasan" in cats or "Dress" in cats) and ("Bawahan" in cats or "Dress" in cats) and "Sepatu" in cats):
                        continue
                    shown += 1
                    with st.container(border=True):
                        st.markdown(f"### Rekomendasi {shown} · kecocokan {outfit['score']:.0f}/100")
                        cols = st.columns(min(4, len(outfit["items"])))
                        for col, item in zip(cols, outfit["items"]):
                            col.image(
                                image_source(item),
                                caption=f"{item['nama_pakaian']} · {item['warna_utama']}",
                                use_container_width=True,
                            )
                        st.caption(outfit.get("harmony_reason", "Kombinasi dipilih dari katalog OUTFITIQ."))
                        st.caption("Foto rekomendasi memakai foto produk asli dari URL/unggahan jika tersedia; selain itu OUTFITIQ memakai foto katalog AI lokal. Tambahkan foto produk melalui menu Manajemen Pakaian.")
                    if shown >= 4:
                        break
                if shown == 0:
                    st.info("Katalog belum memiliki kombinasi lengkap untuk acara ini. Tambahkan atasan/dress, bawahan, dan sepatu yang sesuai.")
            save_history(
                result["event"],
                prefs,
                [{"score": x["score"], "items": [i["nama_pakaian"] for i in x["items"]], "harmony": x["harmony"]}
                 for x in outfits[:4]],
            )
        else:
            st.success("Outfit dapat digunakan berdasarkan kriteria yang dipilih. Pastikan tetap sesuai aturan khusus lokasi acara.")



def _render_live_camera():
    import json
    import streamlit.components.v1 as components
    from streamlit_autorefresh import st_autorefresh
    from streamlit_webrtc import webrtc_streamer, WebRtcMode
    from utils.live_detection import OutfitVideoProcessor, load_fashion_model

    st.subheader("Live Camera Scanner")
    st.write("Arahkan kamera ke tubuh dan outfit. AI akan mengenali kategori pakaian yang terlihat dan menyebutkannya secara otomatis.")
    event = st.selectbox("Tema acara", list(EVENT_RULES.keys()), key="live_scanner_event")
    st.caption(EVENT_RULES[event]["note"])

    with st.expander("Tentang deteksi dan privasi", expanded=False):
        st.write("Model mendeteksi kategori visual seperti atasan, bawahan, dress, outer, sepatu, tas, topi, dan aksesori. Model tidak menyimpan video; frame diproses selama kamera aktif.")
        st.warning("Kategori pakaian tidak sama dengan penilaian kesopanan. Model belum dapat memastikan panjang pakaian, transparansi, bagian tubuh yang tertutup, atau aturan khusus kampus/acara. Karena itu hasil scanner tidak akan memberi vonis sopan/tidak sopan hanya dari kategori.")
        st.markdown("Model: [Fashion Object Detection di Hugging Face](https://huggingface.co/baselefre/objectdetectionaugmentedclean). Model akan diunduh otomatis saat pertama kali digunakan; koneksi internet diperlukan pada penggunaan pertama.")

    st.markdown("#### Kamera")
    if st.button("Muat model AI", type="primary", key="load_live_fashion_model"):
        with st.spinner("Mengunduh dan memuat model deteksi pakaian. Pertama kali dapat memerlukan waktu."):
            try:
                load_fashion_model()
                st.session_state["outfit_model_ready"] = True
                st.success("Model AI berhasil dimuat. Sekarang aktifkan kamera.")
            except Exception as exc:
                st.session_state["outfit_model_error"] = str(exc)
                st.error("Model gagal dimuat. Periksa koneksi internet dan instalasi dependensi.")
                st.code(str(exc))

    if st.session_state.get("outfit_model_error"):
        st.caption("Jika baru menambahkan dependensi, tutup lalu jalankan ulang Streamlit setelah instalasi selesai.")

    
    if st.session_state.get("outfit_model_ready"):
        ctx = webrtc_streamer(
            key="outfit-live-camera",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=OutfitVideoProcessor,
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )

        if ctx.state.playing:
            st_autorefresh(interval=1800, key="outfit_live_poll")
            processor = ctx.video_processor

            if processor is not None:
                detections, error = processor.get_latest()

                if error:
                    st.error("Terjadi kendala saat menganalisis frame: " + error)

                elif detections:
                    labels = sorted({d["label_id"] for d in detections})
                    names = [d["label"] for d in detections]

                    st.success("Kategori terdeteksi: " + ", ".join(names))

                    cols = st.columns(min(4, len(detections)))
                    for col, item in zip(cols, detections[:4]):
                        col.metric(
                            item["label"],
                            f"{item['confidence'] * 100:.0f}%"
                        )

                    signature = "|".join(labels)

                    if st.session_state.get("last_outfit_voice_signature") != signature:
                        spoken = "OUTFITIQ mendeteksi kategori pakaian: " + ", ".join(names) + "."

                        components.html(
                            "<script>const msg = " + json.dumps(spoken, ensure_ascii=False) + ";"
                            "if ('speechSynthesis' in window) { speechSynthesis.cancel(); "
                            "const u = new SpeechSynthesisUtterance(msg); u.lang='id-ID'; u.rate=0.95; "
                            "speechSynthesis.speak(u); }</script>",
                            height=0,
                        )

                        st.session_state["last_outfit_voice_signature"] = signature

                    detected = set(labels)
                    has_dress = "dress" in detected
                    has_top = "top" in detected or "outer" in detected
                    has_bottom = "bottom" in detected
                    has_shoes = "shoes" in detected

                    missing = []

                    if not (has_dress or has_top):
                        missing.append("atasan atau dress")

                    if not has_dress and not has_bottom:
                        missing.append("bawahan")

                    if not has_shoes:
                        missing.append("sepatu")

                    st.markdown("#### Ringkasan kelengkapan kategori")

                    if missing:
                        st.warning(
                            "Belum terlihat jelas: " + ", ".join(missing) +
                            ". Pastikan seluruh outfit masuk ke dalam area kamera."
                        )
                    else:
                        st.info(
                            "Kategori utama outfit terdeteksi. Ini menunjukkan "
                            "kelengkapan kategori, bukan penilaian formalitas atau kesopanan."
                        )

                    optional = [
                        d["label"] for d in detections
                        if d["label_id"] in ("bag", "accessory", "hat", "outer")
                    ]

                    if optional:
                        st.caption(
                            "Item tambahan yang terdeteksi: " + ", ".join(optional)
                        )

                else:
                    st.info(
                        "Kamera aktif. Berdirilah menghadap kamera dengan pencahayaan "
                        "cukup dan pastikan outfit terlihat dari atas sampai bawah."
                    )

        else:
            st.info("Klik START di panel kamera untuk mulai memindai. Izinkan akses kamera pada browser.")

    else:
        st.info("Klik **Muat model AI** terlebih dahulu. Setelah model siap, panel kamera akan muncul.")



def render():
    st.title("📷 AI Outfit Scanner")
    live_tab, manual_tab = st.tabs(["🎥 Live Camera Scanner", "📝 Pemeriksaan Manual"])
    with live_tab:
        _render_live_camera()
    with manual_tab:
        render_manual()
