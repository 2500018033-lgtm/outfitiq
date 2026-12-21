"""Uji smoke test lima skenario untuk engine rekomendasi."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from engine.outfit_generator import generate_outfits

DATA=Path(__file__).resolve().parents[1]/"data"/"dataset_pakaian.csv"
CASES=[
 {"gender":"Perempuan","acara":"Pernikahan","dress_code":"Formal","formalitas":"Formal","gaya":"Elegant","warna_favorit":"Hitam","warna_dihindari":"Tidak ada","kategori_disukai":"Semua"},
 {"gender":"Laki-laki","acara":"Kuliah","dress_code":"Smart Casual","formalitas":"Smart Casual","gaya":"Minimalist","warna_favorit":"Navy","warna_dihindari":"Tidak ada","kategori_disukai":"Atasan"},
 {"gender":"Perempuan","acara":"Hangout","dress_code":"Casual","formalitas":"Casual","gaya":"Korean Style","warna_favorit":"Sage","warna_dihindari":"Hitam","kategori_disukai":"Bawahan"},
 {"gender":"Laki-laki","acara":"Wawancara kerja","dress_code":"Formal","formalitas":"Formal","gaya":"Formal","warna_favorit":"Biru","warna_dihindari":"Dusty Pink","kategori_disukai":"Sepatu"},
 {"gender":"Perempuan","acara":"Acara olahraga","dress_code":"Casual","formalitas":"Casual","gaya":"Sporty","warna_favorit":"Abu-abu","warna_dihindari":"Tidak ada","kategori_disukai":"Sepatu"},
]
def main():
    df=pd.read_csv(DATA).fillna("")
    for i,prefs in enumerate(CASES,1):
        facts,trace,results=generate_outfits(df,prefs,limit=5)
        print(f"SCENARIO {i}: {prefs['acara']} | {prefs['gaya']}")
        print("  Rules terpenuhi:",", ".join(x["kode"] for x in trace if x["status"]=="TERPENUHI"))
        print("  Kandidat:",len(results))
        if results:
            best=results[0]
            print(f"  Terbaik: {', '.join(x['nama_pakaian'] for x in best['items'])} | skor {best['score']:.1f}% | harmoni {best['harmony']}")
        else:
            print("  Tidak ada kandidat")
if __name__=="__main__": main()
