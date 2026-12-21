RULES = [
 {"kode":"R01","if":"acara = Pernikahan","then":"formalitas_minimal = Smart Casual"},
 {"kode":"R02","if":"dress_code = Formal","then":"formalitas_target = Formal"},
 {"kode":"R03","if":"gaya = Elegant AND formalitas_target = Formal","then":"gaya_outfit = Elegant"},
 {"kode":"R04","if":"warna_favorit = Hitam","then":"warna_pendamping = Putih, Silver, Abu-abu, Beige"},
 {"kode":"R05","if":"kategori_valid = TRUE","then":"kombinasi_valid = TRUE"},
 {"kode":"R06","if":"gender = Perempuan","then":"gender_target = Perempuan atau Unisex"},
 {"kode":"R07","if":"gender = Laki-laki","then":"gender_target = Laki-laki atau Unisex"},
 {"kode":"R08","if":"acara = Acara olahraga","then":"gaya_disarankan = Sporty"},
 {"kode":"R09","if":"dress_code = Casual","then":"formalitas_target = Casual"},
 {"kode":"R10","if":"dress_code = Smart Casual","then":"formalitas_target = Smart Casual"},
]
