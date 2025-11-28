import streamlit as st
import pandas as pd
pd.set_option("styler.render.max_elements", 5000000)

# --- Konfiguracja strony ---
st.set_page_config(
    page_title="ETL App",
    page_icon="✨",
    layout="wide"
)

# --- CSS ---
st.markdown("""
<style>
body, .stButton>button, .stExpander, .stDataFrame { font-family: 'Poppins', sans-serif; }
h1, h2, h3 { font-family: 'Montserrat', sans-serif; font-weight: 700; text-align: center; color: #4B0082; }
h1 { font-size: 2.5rem; font-weight: 700; } h2, h3 { font-weight: 600; }
body, .main, .block-container { background: #f8faff; }
.main .block-container { padding-top: 1rem; }
.stButton>button { background: linear-gradient(135deg, #6a0dad, #9b30ff); color: white; border-radius: 12px; padding: 0.6em 1.5em; border: none; font-weight: bold; box-shadow: 0px 3px 6px rgba(0,0,0,0.16); transition: all 0.3s ease; cursor: pointer; min-width: 200px; }
.stButton>button:hover { background: linear-gradient(135deg, #7f1ed1, #b84fff); transform: translateY(-2px); }
.stExpander { background: #ffffff; border-radius: 12px; padding: 0.8em 1em; box-shadow: 0px 4px 15px rgba(0,0,0,0.08); margin-bottom: 0.5em; }
div.stDataFrame > div { border-radius: 12px; overflow: hidden; box-shadow: 0px 4px 20px rgba(0,0,0,0.08); }
.stDataFrame th { background-color: #6a0dad !important; color: white !important; font-weight: bold; }
.stDataFrame td { background-color: #fafafa; color: #333; }
</style>
""", unsafe_allow_html=True)

# --- Nagłówki ---
st.title("✨ ETL Pipeline App")
st.subheader("Wgraj plik CSV → Transformuj → Pobierz plik")

# --- Układ kolumn 3:1 ---
left, right = st.columns([3,1])

with left:
    st.header("📋 Podgląd danych")
    csv_file = st.file_uploader("", type=["csv"], key="uploader")

    # --- Przykladowe dane ---
    if st.button("📂 Wczytaj przykładowe dane"):
        sample_data = pd.DataFrame({
            "id": [1,2,3,4],
            "name": ["Alice", "Bob", "Charlie", "David"],
            "age": [25, 30, 22, 35],
            "city": ["Warsaw", "Krakow", "Gdansk", "Poznan"]
        })
        st.session_state.df = sample_data.copy()
        st.success("Wczytano przykładowe dane!")

    # --- Wczytanie pliku CSV ---
    if csv_file and "df" not in st.session_state:
        st.session_state.df = pd.read_csv(csv_file)

    # --- Transformacje i podgląd ---
    if "df" in st.session_state:
        df = st.session_state.df

        

        # --- Wyświetl aktualny DataFrame ---
        st.subheader("Wczytane dane (aby zobaczyć przetworzone dane pobierz plik u dołu)")
        st.dataframe(st.session_state.df.head(1000).style.set_properties(**{'background-color': '#fafafa', 'color': '#333'}))

        # --- Usuń duplikaty ---
        if st.button("✨ Usuń duplikaty.", key="usun_duplikaty"):
            df_before = len(df)
            st.session_state.df = df.drop_duplicates()
            removed = df_before - len(st.session_state.df)
            if removed > 0:
                st.success(f"Usunięto {removed} duplikatów.")
            else:
                st.info("Nie znaleziono duplikatów.")

with right:
    if "df" in st.session_state:
        df = st.session_state.df
        st.header("🛠 Panel narzędzi")

        # --- Usuwanie kolumn ---
        with st.expander("🗑 Usuwanie kolumn."):
            kolumny_do_usuniecia = st.multiselect("Podaj kolumny do usunięcia:", df.columns, key="usun_kolumny")
            if st.button("Usuń wybrane kolumny.", key="usun_button"):
                if kolumny_do_usuniecia:
                    st.session_state.df = df.drop(columns=kolumny_do_usuniecia)
                    st.success(f"Usunięto kolumny: {', '.join(kolumny_do_usuniecia)}")
                else:
                    st.warning("Musisz wybrać kolumny do usunięcia.")

        # --- Dodawanie kolumn ---
        with st.expander("➕ Dodaj kolumny."):
            nowa_kolumna = st.text_input("Podaj nazwę nowej kolumny:", key="dodaj_nazwa")
            domyslna_wartosc = st.text_input("Podaj domyślną wartość:", key="dodaj_wartosc")
            if st.button("Dodaj kolumnę.", key="dodaj_button"):
                if nowa_kolumna and domyslna_wartosc:
                    st.session_state.df[nowa_kolumna] = domyslna_wartosc
                    st.success("Pomyślnie dodano kolumnę.")
                else:
                    st.warning("Musisz podać nazwę kolumny i domyślną wartość.")

        # --- Obsługa nulli ---
        with st.expander("⚠️ Obsługa nulli."):
            with st.expander("📊 Pokaż ilość nulli w kolumnach."):
                null_df = pd.DataFrame({
                    "Kolumna": df.columns,
                    "Liczba NULL": df.isna().sum().values,
                    "Procent NULL (%)": (df.isna().mean()*100).round(2).values
                })
                st.dataframe(null_df.sort_values(by="Liczba NULL", ascending=False).style.set_properties(**{'background-color': '#fafafa', 'color': '#333'}))

            with st.expander("✏️ Zastąp nulle."):
                wybrane_kolumny_null = st.multiselect("Wybierz kolumny do zastąpienia nulli:", df.columns, key="null_kolumny")
                zastep_val = st.text_input("Jaką wartością chcesz zastąpić nulle?", key="null_val")
                if st.button("Zastąp nulle.", key="null_button"):
                    if wybrane_kolumny_null and zastep_val:
                        for kol in wybrane_kolumny_null:
                            st.session_state.df[kol].fillna(zastep_val, inplace=True)
                        st.success("Pomyślnie zapełniono nulle.")
                    else:
                        st.warning("Musisz zaznaczyć kolumny i wartość.")

        # --- Łączenie kolumn ---
        with st.expander("🔗 Połącz wartości kolumn."):
            wybrane_kolumny_join = st.multiselect("Wybierz kolumny:", df.columns, key="join_kolumny")
            sep = st.text_input("Podaj przerywnik:", key="join_sep")
            col_name = st.text_input("Podaj nazwę nowej kolumny:", key="join_nazwa")
            if st.button("Połącz kolumny.", key="join_button"):
                if sep and wybrane_kolumny_join and col_name:
                    st.session_state.df[col_name] = df[wybrane_kolumny_join].astype(str).agg(f'{sep}'.join, axis=1)
                    st.success("Pomyślnie stworzono kolumnę.")

        # --- Edycja kolumn ---
        with st.expander("✏️Edytuj kolumny."):
            wybr_kol_edit = st.multiselect("Wybierz kolumny do edycji:", df.columns, key="edit_kolumny")
            if st.button("CAPS", key="caps_button"):
                if wybr_kol_edit:
                    for kol in wybr_kol_edit: st.session_state.df[kol] = st.session_state.df[kol].astype(str).str.upper()
                    st.success("Operacja CAPS zakończona.")
            if st.button("Zmniejsz", key="lower_button"):
                if wybr_kol_edit:
                    for kol in wybr_kol_edit: st.session_state.df[kol] = st.session_state.df[kol].astype(str).str.lower()
                    st.success("Operacja zmniejsz zakończona.")
            if st.button("Kapitalizuj", key="capitalize_button"):
                if wybr_kol_edit:
                    for kol in wybr_kol_edit: st.session_state.df[kol] = st.session_state.df[kol].astype(str).str.capitalize()
                    st.success("Operacja kapitalizacji zakończona.")

            with st.expander("Zmień wartości."):
                z_val = st.text_input("Z:", key="replace_z")
                na_val = st.text_input("Na:", key="replace_na")
                if st.button("Zmień wartości", key="replace_button"):
                    if z_val and na_val and wybr_kol_edit:
                        for kol in wybr_kol_edit: st.session_state.df[kol] = st.session_state.df[kol].astype(str).replace(z_val, na_val)
                        st.success("Pomyślnie zmieniono wartości.")

# --- Pobieranie danych ---
st.markdown("---")
st.header("📥 Pobierz przetworzone dane")

if "df" in st.session_state:
    df = st.session_state.df

    # CSV
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    # JSON
    json_bytes = df.to_json(orient="records", force_ascii=False, indent=2).encode("utf-8")
    # SQL
    table_name = "etl_table"
    cols = ", ".join([f"`{c}`" for c in df.columns])
    values_list = []
    for _, row in df.iterrows():
        row_vals = []
        for val in row:
            if pd.isna(val):
                row_vals.append("NULL")
            else:
                row_vals.append("'" + str(val).replace("'", "''") + "'")
        values_list.append("(" + ", ".join(row_vals) + ")")
    sql_script = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join([f'`{c}` TEXT' for c in df.columns])});\n"
    sql_script += f"INSERT INTO {table_name} ({cols}) VALUES\n" + ",\n".join(values_list) + ";"
    sql_bytes = sql_script.encode("utf-8")

    st.download_button("💾 Pobierz SQL", sql_bytes, "dane_etl.sql", "text/sql")
    st.download_button("📄 Pobierz CSV", csv_bytes, "dane_etl.csv", "text/csv")
    st.download_button("🧾 Pobierz JSON", json_bytes, "dane_etl.json", "application/json")
else:
    st.info("Wgraj dane aby uruchomić pobieranie ⬆")
