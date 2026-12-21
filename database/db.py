import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "outfit_database.db"
CSV_PATH = ROOT / "data" / "foto_produk_.csv"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS pakaian(
          id_pakaian TEXT PRIMARY KEY, nama_pakaian TEXT NOT NULL, kategori TEXT NOT NULL,
          warna_utama TEXT NOT NULL, warna_sekunder TEXT DEFAULT '', gaya TEXT NOT NULL,
          formalitas TEXT NOT NULL, gender TEXT NOT NULL, acara_sesuai TEXT NOT NULL,
          deskripsi TEXT DEFAULT '', gambar_url TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS aturan(
          kode TEXT PRIMARY KEY, kondisi_if TEXT NOT NULL, kesimpulan_then TEXT NOT NULL,
          bobot REAL DEFAULT 1, jenis TEXT DEFAULT 'inferensi', penjelasan TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS acara(
          nama_acara TEXT PRIMARY KEY, formalitas TEXT NOT NULL, gaya_disarankan TEXT NOT NULL,
          deskripsi TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS preferensi_pengguna(
          id INTEGER PRIMARY KEY AUTOINCREMENT, dibuat_pada TEXT DEFAULT CURRENT_TIMESTAMP,
          data_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS riwayat_rekomendasi(
          id INTEGER PRIMARY KEY AUTOINCREMENT, dibuat_pada TEXT DEFAULT CURRENT_TIMESTAMP,
          acara TEXT NOT NULL, preferensi_json TEXT NOT NULL, hasil_json TEXT NOT NULL
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM pakaian").fetchone()[0]
        if count == 0 and CSV_PATH.exists():
            df = pd.read_csv(CSV_PATH).fillna("")
            df.to_sql("pakaian", con, if_exists="append", index=False)
        rules = [
        ("R01","acara=Pernikahan","formalitas_minimal=Smart Casual",1,"inferensi","Pernikahan memerlukan tampilan rapi."),
        ("R02","dress_code=Formal","formalitas_target=Formal",1,"inferensi","Dress code formal menetapkan target formalitas."),
        ("R03","gaya=Elegant AND formalitas_target=Formal","gaya_outfit=Elegant",1,"inferensi","Gaya elegant sesuai acara formal."),
        ("R04","warna_favorit=Hitam","warna_pendamping=Putih|Silver|Abu-abu|Beige",1,"warna","Warna netral hitam fleksibel dipadukan."),
        ("R05","kategori_valid=TRUE","kombinasi_valid=TRUE",1,"kombinasi","Kombinasi wajib memiliki kategori yang tepat."),
        ("R06","gender=Perempuan","gender_target=Perempuan|Unisex",1,"inferensi","Pakaian perempuan dan unisex dapat dipilih."),
        ("R07","gender=Laki-laki","gender_target=Laki-laki|Unisex",1,"inferensi","Pakaian laki-laki dan unisex dapat dipilih."),
        ("R08","acara=Acara olahraga","gaya_disarankan=Sporty",1,"inferensi","Aktivitas olahraga membutuhkan pakaian fungsional."),
        ("R09","dress_code=Casual","formalitas_target=Casual",1,"inferensi","Dress code casual menetapkan formalitas casual."),
        ("R10","dress_code=Smart Casual","formalitas_target=Smart Casual",1,"inferensi","Smart casual berada di antara casual dan formal."),
        ]
        for r in rules:
            con.execute("INSERT OR IGNORE INTO aturan VALUES(?,?,?,?,?,?)",r)
        events = [
        ("Kuliah","Smart Casual","Casual|Smart Casual|Minimalist","Nyaman, rapi, dan praktis."),
        ("Hangout","Casual","Casual|Korean Style|Streetwear|Vintage","Santai dan ekspresif."),
        ("Kencan","Smart Casual","Elegant|Korean Style|Minimalist","Rapi dengan sentuhan personal."),
        ("Pernikahan","Formal","Elegant|Formal|Minimalist","Utamakan tampilan rapi dan sopan."),
        ("Seminar","Formal","Formal|Smart Casual|Minimalist","Profesional dan nyaman."),
        ("Presentasi","Formal","Formal|Minimalist|Elegant","Memberi kesan profesional."),
        ("Wawancara kerja","Formal","Formal|Minimalist","Rapi dan profesional."),
        ("Pesta","Formal","Elegant|Vintage|Formal","Lebih ekspresif namun tetap serasi."),
        ("Acara formal","Formal","Formal|Elegant|Minimalist","Menyesuaikan etika acara formal."),
        ("Acara olahraga","Casual","Sporty","Utamakan mobilitas dan kenyamanan.")
        ]
        for e in events:
            con.execute("INSERT OR IGNORE INTO acara VALUES(?,?,?,?)",e)

def get_clothes():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM pakaian ORDER BY id_pakaian",con)

def get_rules():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM aturan ORDER BY kode",con)

def get_events():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM acara ORDER BY nama_acara",con)

def save_clothing(data):
    cols = ["id_pakaian","nama_pakaian","kategori","warna_utama","warna_sekunder","gaya","formalitas","gender","acara_sesuai","deskripsi","gambar_url"]
    with connect() as con:
        con.execute(f"INSERT OR REPLACE INTO pakaian ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})",
                    [data.get(c,"") for c in cols])

def delete_clothing(item_id):
    with connect() as con:
        con.execute("DELETE FROM pakaian WHERE id_pakaian=?",(item_id,))

def save_history(acara, prefs, results):
    import json
    with connect() as con:
        con.execute("INSERT INTO riwayat_rekomendasi(acara,preferensi_json,hasil_json) VALUES(?,?,?)",
                    (acara,json.dumps(prefs,ensure_ascii=False),json.dumps(results,ensure_ascii=False)))

def get_history():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM riwayat_rekomendasi ORDER BY id DESC",con)

def delete_history(history_id):
    with connect() as con:
        con.execute("DELETE FROM riwayat_rekomendasi WHERE id=?",(int(history_id),))


def bulk_update_clothing_images(rows):
    """Update image URLs for existing clothing IDs in one transaction."""
    updated = 0
    missing_ids = []
    with connect() as con:
        for row in rows:
            item_id = str(row.get("id_pakaian", "")).strip()
            image_url = str(row.get("url_gambar", "")).strip()
            if not item_id or not image_url:
                continue
            exists = con.execute("SELECT 1 FROM pakaian WHERE id_pakaian=?", (item_id,)).fetchone()
            if not exists:
                missing_ids.append(item_id)
                continue
            con.execute("UPDATE pakaian SET gambar_url=? WHERE id_pakaian=?", (image_url, item_id))
            updated += 1
    return updated, missing_ids


def import_product_images():
    """Memperbarui URL foto produk berdasarkan ID pakaian."""
    if not CSV_PATH.exists():
        return 0, ["File foto_produk.csv tidak ditemukan"]

    df = pd.read_csv(CSV_PATH).fillna("")

    required = {"id_pakaian", "url_gambar"}
    if not required.issubset(df.columns):
        return 0, ["Kolom id_pakaian atau url_gambar tidak ditemukan"]

    updated = 0
    missing_ids = []

    with connect() as con:
        for _, row in df.iterrows():
            item_id = str(row["id_pakaian"]).strip()
            image_url = str(row["url_gambar"]).strip()

            if not item_id or not image_url:
                continue

            exists = con.execute(
                "SELECT 1 FROM pakaian WHERE id_pakaian=?",
                (item_id,)
            ).fetchone()

            if exists:
                con.execute(
                    "UPDATE pakaian SET gambar_url=? WHERE id_pakaian=?",
                    (image_url, item_id)
                )
                updated += 1
            else:
                missing_ids.append(item_id)

    return updated, missing_ids
def check_history_database():
    with connect() as con:
        count = con.execute(
            "SELECT COUNT(*) FROM riwayat_rekomendasi"
        ).fetchone()[0]

        return {
            "database": str(DB_PATH.resolve()),
            "total_history": count
        }