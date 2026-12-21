from engine.color_harmony import harmony

WEIGHTS = {"acara":25,"warna":25,"preferensi":20,"gaya":15,"formalitas":10,"kategori":5}

def score_outfit(items, prefs):
    event = prefs["acara"]
    desired_style = prefs["gaya"]
    desired_formality = prefs["formalitas"]
    favorite = prefs.get("warna_favorit","Bebas")
    disliked = prefs.get("warna_dihindari","Tidak ada")
    event_scores = [100 if event in str(x["acara_sesuai"]).split(";") else 35 for x in items]
    acara = sum(event_scores)/len(event_scores)
    colors = [x["warna_utama"] for x in items]
    harmony_name, warna, harmony_reason = harmony(colors)
    if favorite != "Bebas":
        warna = min(100, warna + (8 if favorite in colors else 0))
    if disliked != "Tidak ada" and disliked in colors:
        warna = max(0,warna-45)
    pref = 100
    if favorite != "Bebas":
        pref = 100 if favorite in colors else 55
    liked = prefs.get("kategori_disukai","Semua")
    if liked != "Semua":
        pref = (pref + (100 if liked in [x["kategori"] for x in items] else 45))/2
    styles = [x["gaya"] for x in items]
    gaya = 100 if desired_style in styles else (78 if any(s in styles for s in ["Minimalist","Elegant","Smart Casual"]) else 55)
    form_map = {"Casual":1,"Smart Casual":2,"Formal":3}
    target = form_map.get(desired_formality,2)
    vals = [form_map.get(x["formalitas"],2) for x in items]
    formalitas = max(35,100-abs(sum(vals)/len(vals)-target)*32)
    kategori = 100 if (any(x["kategori"]=="Dress" for x in items) and any(x["kategori"]=="Sepatu" for x in items)) or (any(x["kategori"]=="Atasan" for x in items) and any(x["kategori"]=="Bawahan" for x in items) and any(x["kategori"]=="Sepatu" for x in items)) else 45
    components = {"acara":acara,"warna":warna,"preferensi":pref,"gaya":gaya,"formalitas":formalitas,"kategori":kategori}
    total = sum(components[k]*WEIGHTS[k]/100 for k in WEIGHTS)
    reasons = [f"Kecocokan acara {acara:.0f}/100",f"Harmoni warna {harmony_name} ({warna:.0f}/100)",f"Preferensi pengguna {pref:.0f}/100",f"Kesesuaian gaya {gaya:.0f}/100",f"Formalitas {formalitas:.0f}/100"]
    return round(total,1), components, harmony_name, harmony_reason, reasons
