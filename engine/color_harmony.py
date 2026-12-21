COLOR_GROUP = {
 "Hitam":"neutral","Putih":"neutral","Abu-abu":"neutral","Silver":"neutral","Beige":"neutral","Cream":"neutral","Ivory":"neutral","Cokelat":"earth",
 "Sage":"green","Olive":"green","Emerald":"green","Navy":"blue","Biru":"blue","Dusty Pink":"pink"
}
HUE = {"red":0,"orange":30,"yellow":60,"green":120,"cyan":180,"blue":210,"purple":270,"pink":330}
COLOR_HUE = {"Sage":120,"Olive":90,"Emerald":135,"Navy":220,"Biru":210,"Dusty Pink":340,"Cokelat":25}

def group(color):
    return COLOR_GROUP.get(str(color),"neutral")

def harmony(colors):
    colors = [str(c) for c in colors if c]
    if len(colors) < 2:
        return "Neutral", 90, "Warna tunggal atau netral mudah dipadukan."
    groups = [group(c) for c in colors]
    if all(g == "neutral" for g in groups):
        return "Neutral", 100, "Seluruh warna termasuk kelompok netral."
    if len(set(colors)) == 1:
        return "Monochromatic", 100, "Menggunakan satu keluarga warna."
    hues = [COLOR_HUE[c] for c in colors if c in COLOR_HUE]
    if len(hues) >= 2:
        diffs = [min(abs(a-b),360-abs(a-b)) for i,a in enumerate(hues) for b in hues[i+1:]]
        if diffs and all(d <= 45 for d in diffs):
            return "Analogous", 92, "Warna berada pada wilayah rona yang berdekatan."
        if any(150 <= d <= 210 for d in diffs):
            return "Complementary", 88, "Terdapat pasangan rona yang saling berseberangan."
        if len(hues) >= 3 and all(90 <= d <= 150 for d in diffs):
            return "Triadic", 85, "Tiga rona membentuk jarak yang relatif seimbang."
    if all(g in ("neutral","earth") for g in groups) or "neutral" in groups:
        return "Neutral", 90, "Warna netral menjadi penyeimbang kombinasi."
    return "Color-balanced", 72, "Kombinasi warna masih dapat digunakan dengan keseimbangan visual."
