import streamlit as st
from database.db import get_clothes,get_rules,get_events
def render():
    st.title("Knowledge Base")
    tab1,tab2,tab3=st.tabs(["Data pakaian","Aturan IF-THEN","Data acara"])
    with tab1:
        df=get_clothes()
        q=st.text_input("Cari nama, warna, gaya, atau kategori")
        cat=st.selectbox("Filter kategori",["Semua"]+sorted(df["kategori"].unique().tolist()))
        if cat!="Semua": df=df[df["kategori"]==cat]
        if q: df=df[df.astype(str).apply(lambda row:row.str.contains(q,case=False).any(),axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
    with tab2:
        st.dataframe(get_rules(),use_container_width=True,hide_index=True)
        st.markdown("**Aturan harmoni warna**")
        st.write("- Neutral: kombinasi hitam, putih, abu-abu, beige, cream, ivory, silver.")
        st.write("- Monochromatic: satu keluarga warna dengan variasi tingkat terang/gelap.")
        st.write("- Analogous: rona berdekatan pada roda warna.")
        st.write("- Complementary: pasangan rona berseberangan.")
        st.write("- Triadic: tiga rona dengan jarak relatif seimbang.")
        st.markdown("**Aturan kombinasi**")
        st.write("- Kombinasi dasar: atasan + bawahan + sepatu, atau dress + sepatu.")
        st.write("- Outerwear dan aksesori bersifat pelengkap.")
        st.write("- Gender harus cocok atau Unisex.")
    with tab3:
        st.dataframe(get_events(),use_container_width=True,hide_index=True)
