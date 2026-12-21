from itertools import combinations
from engine.forward_chaining import forward_chain
from engine.rule_scoring import score_outfit
from database.db import get_rules, init_db

def compatible_gender(item_gender, target):
    return item_gender in ("Unisex",target)

def generate_outfits(df, prefs, limit=30):
    init_db()
    db_rules = [{"kode":r["kode"],"if":r["kondisi_if"],"then":r["kesimpulan_then"]} for r in get_rules().to_dict("records")]
    facts, trace = forward_chain({
        "gender":prefs["gender"],"acara":prefs["acara"],"dress_code":prefs["dress_code"],
        "gaya":prefs["gaya"],"warna_favorit":prefs["warna_favorit"]
    }, rules=db_rules)
    data = df.to_dict("records")
    eligible = [x for x in data if compatible_gender(x["gender"],prefs["gender"])]
    if prefs.get("warna_dihindari") != "Tidak ada":
        # Keep disliked-color items available for transparent scoring, but they will be penalized.
        pass
    event = prefs["acara"]
    # Candidate pool: event-compatible items first; fallback allows scoring to rank less exact items.
    event_pool = [x for x in eligible if event in str(x["acara_sesuai"]).split(";")]
    if len(event_pool) < 8:
        event_pool = eligible
    tops = [x for x in event_pool if x["kategori"]=="Atasan"]
    bottoms = [x for x in event_pool if x["kategori"]=="Bawahan"]
    dresses = [x for x in event_pool if x["kategori"]=="Dress"]
    shoes = [x for x in event_pool if x["kategori"]=="Sepatu"]
    outers = [x for x in event_pool if x["kategori"]=="Outerwear"]
    accessories = [x for x in event_pool if x["kategori"] in ("Hijab atau aksesori","Aksesori tambahan")]
    candidates = []
    def add(combo):
        if len(combo) < 2: return
        ids = [x["id_pakaian"] for x in combo]
        if len(ids) != len(set(ids)): return
        score, comps, hname, hreason, reasons = score_outfit(combo,prefs)
        candidates.append({"items":combo,"score":score,"components":comps,"harmony":hname,
                           "harmony_reason":hreason,"reasons":reasons})
    # Limit combinations to avoid combinatorial explosion; deterministic ordering.
    for t in tops[:12]:
        for b in bottoms[:12]:
            for s in shoes[:10]:
                add([t,b,s])
                for o in outers[:5]:
                    add([t,b,s,o])
    for d in dresses[:12]:
        for s in shoes[:10]:
            add([d,s])
            for a in accessories[:8]:
                add([d,s,a])
    # Add one accessory to selected base candidates, then sort and deduplicate.
    candidates.sort(key=lambda x:x["score"],reverse=True)
    unique, seen = [], set()
    for c in candidates:
        key = tuple(sorted(x["id_pakaian"] for x in c["items"]))
        if key not in seen:
            seen.add(key); unique.append(c)
        if len(unique)>=limit: break
    return facts, trace, unique
