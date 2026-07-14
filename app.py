import json
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Skånegatan Restaurangkarta",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    .stProgress > div > div { border-radius: 10px; }
    [data-testid="stMetricValue"] { font-size: 1.8rem; font-weight: 700; }
    [data-testid="stMetricLabel"] { font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

# ─── Restaurant data ──────────────────────────────────────────────────────────
# Coordinates are approximate – Skånegatan, Södermalm, Stockholm
RESTAURANTS = [
    {
        "name": "Bistro Bananas",
        "address": "Skånegatan 47",
        "cuisine": "🍕 Pizza & Bar",
        "lat": 59.3144,
        "lon": 18.0703,
        "description": (
            "Livlig kvarterskrog i det klassiska strykjärnshuset vid Götgatan. "
            "Otroligt goda pizzor i härlig atmosfär – tar ej bordsbokningar."
        ),
    },
    {
        "name": "Tabbouli",
        "address": "Skånegatan 51",
        "cuisine": "🌿 Libanesisk",
        "lat": 59.3145,
        "lon": 18.0714,
        "description": "Libanesisk restaurang med autentiska smaker och vällagad mat.",
    },
    {
        "name": "Bistro & Bar Liberdade",
        "address": "Skånegatan 51",
        "cuisine": "🇧🇷 Brasiliansk-Japansk fusion",
        "lat": 59.3145,
        "lon": 18.0717,
        "description": (
            "Unik brasiliansk-japansk fusion. "
            "Tiorätters provmeny med kreativa smakpar i en intim miljö."
        ),
    },
    {
        "name": "Koh Phangan",
        "address": "Skånegatan 57",
        "cuisine": "🌴 Thailändsk",
        "lat": 59.3147,
        "lon": 18.0729,
        "description": (
            "Klassisk thai i tropisk bambumiljö sedan 1994. "
            "Pad Thai, vårrullar och coconut chicken soup."
        ),
    },
    {
        "name": "Habibi",
        "address": "Skånegatan 71",
        "cuisine": "🌙 Nordafrikansk / Marockansk",
        "lat": 59.3150,
        "lon": 18.0764,
        "description": (
            "Stockholms enda nordafrikanska bar. "
            "Marockansk tagine, smårätter, spännande cocktails och DJ på helger."
        ),
    },
    {
        "name": "Shanti Gossip",
        "address": "Skånegatan",
        "cuisine": "🐟 Bengalisk streetfood",
        "lat": 59.3152,
        "lon": 18.0779,
        "description": (
            "Bengalisk mat med rötter i tradition och modern street food. "
            "Fokus på fisk, lamm och smakrika grönsaksrätter – inklusive den omtalade fyllda auberginen."
        ),
    },
    {
        "name": "Bar Agrikultur",
        "address": "Skånegatan 79",
        "cuisine": "⭐ Nordisk Vinbar",
        "lat": 59.3153,
        "lon": 18.0791,
        "description": (
            "Michelin Bib Gourmand ⭐ – intim vinbar med 24 sittplatser. "
            "Svenska råvaror, smårätter och husdesticillerad gin. Inga bokningar."
        ),
    },
    {
        "name": "La Republica",
        "address": "Skånegatan 80",
        "cuisine": "🌶️ Latinamerikansk",
        "lat": 59.3153,
        "lon": 18.0794,
        "description": "Latinamerikanskt kök med smakrika rätter och livlig stämning.",
    },
    {
        "name": "Glupsk",
        "address": "Skånegatan 80",
        "cuisine": "🦞 Skaldjur",
        "lat": 59.3153,
        "lon": 18.0797,
        "description": "Skaldjursrestaurang med havets läckerheter i fokus.",
    },
    {
        "name": "Kaferang Nytorget",
        "address": "Skånegatan 81",
        "cuisine": "☕ Café & Restaurang",
        "lat": 59.3154,
        "lon": 18.0800,
        "description": "Populärt café och restaurang nära Nytorget. Perfekt för brunch och europeiska rätter.",
    },
    {
        "name": "Mazraa",
        "address": "Skånegatan 82",
        "cuisine": "🫒 Palestinsk Bistro & Vinbar",
        "lat": 59.3154,
        "lon": 18.0803,
        "description": (
            "Palestinsk bistro och vinbar från teamet bakom Falafelbaren. "
            "Za'atar, sumak, nybakat bröd och generösa röror."
        ),
    },
    {
        "name": "Bistro Boheme Söder",
        "address": "Skånegatan 83",
        "cuisine": "🥘 Tapas",
        "lat": 59.3154,
        "lon": 18.0806,
        "description": "Tapasrestaurang med varierade smårätter och mysig bohemisk atmosfär.",
    },
    {
        "name": "Il Siciliano",
        "address": "Skånegatan 84",
        "cuisine": "🍝 Siciliansk Italiensk",
        "lat": 59.3155,
        "lon": 18.0809,
        "description": (
            "Genuin siciliansk matlagning. "
            "Antipasti, traditionell pasta, vedugnsgrillad pizza, kött och fisk från Medelhavet."
        ),
    },
    {
        "name": "La Olita",
        "address": "Skånegatan 87",
        "cuisine": "🌮 Mexikansk",
        "lat": 59.3155,
        "lon": 18.0817,
        "description": (
            "Färgstark mexikansk streetfood nära Nytorget. "
            "Tacos, quesadillas, klassiska tillbehör och gyllene churros!"
        ),
    },
    {
        "name": "LU Nytorget",
        "address": "Skånegatan 88",
        "cuisine": "🥟 Kantonesisk",
        "lat": 59.3156,
        "lon": 18.0820,
        "description": (
            "Autentisk kantonesisk gatumat från Hongkong – family style. "
            "Wontons, dumplings, wokade nudlar och grillad anka."
        ),
    },
    {
        "name": "Texas Longhorn",
        "address": "Skånegatan 88",
        "cuisine": "🥩 Amerikansk Grill",
        "lat": 59.3156,
        "lon": 18.0823,
        "description": "Klassisk american steakhouse med saftiga grillrätter och hamburgare.",
    },
    {
        "name": "M.O.A.S. – Meat on a Stick",
        "address": "Skånegatan 88",
        "cuisine": "🍢 Kebab & Grill",
        "lat": 59.3157,
        "lon": 18.0826,
        "description": "Välbetygsatt och populärt kebabstick-ställe nära Nytorget.",
    },
    {
        "name": "OMAYMA Nytorget",
        "address": "Skånegatan 88",
        "cuisine": "🫙 Mellanöstern",
        "lat": 59.3157,
        "lon": 18.0829,
        "description": "Mellanösternrestaurang med smakrika och generösa rätter nära Nytorget.",
    },
]

# ─── Session state ────────────────────────────────────────────────────────────
if "visited" not in st.session_state:
    st.session_state.visited = {r["name"]: False for r in RESTAURANTS}

# ─── Header ──────────────────────────────────────────────────────────────────
st.title("🍽️ Skånegatan Restaurangkarta")
st.markdown(
    "Stockholms mysigaste restauranggata på Södermalm – bocka av stället du har testat! "
    "Kartan uppdateras direkt med gröna markörer för besökta krogar."
)

# ─── Stats bar ───────────────────────────────────────────────────────────────
total = len(RESTAURANTS)
visited_count = sum(1 for v in st.session_state.visited.values() if v)
pct = visited_count / total

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("🗺️ Restauranger", total)
with m2:
    st.metric("✅ Besökta", visited_count)
with m3:
    st.metric("🔍 Kvar", total - visited_count)
with m4:
    st.metric("🏆 Framsteg", f"{int(pct * 100)} %")

st.progress(pct)

if visited_count == total:
    st.success("🎉 Grattis – du har besökt ALLA restauranger på Skånegatan! Imponerande!")

st.divider()

# ─── Two-column layout ────────────────────────────────────────────────────────
# IMPORTANT: editor_col code runs FIRST so session state is updated
# before the map is rendered in map_col.
map_col, editor_col = st.columns([3, 2], gap="medium")

# ── Right column: editor (runs first in Python so state is fresh for map) ──
with editor_col:
    st.subheader("🗒️ Restauranglistan")
    st.caption("Bocka i rutan för krogar du har testat – kartan uppdateras direkt.")

    df = pd.DataFrame(
        [
            {
                "✅": st.session_state.visited.get(r["name"], False),
                "Restaurang": r["name"],
                "Kök": r["cuisine"],
                "Adress": r["address"],
            }
            for r in RESTAURANTS
        ]
    )

    edited_df = st.data_editor(
        df,
        column_config={
            "✅": st.column_config.CheckboxColumn(
                "Besökt?",
                help="Kryssa i om du har besökt restaurangen",
                default=False,
                width="small",
            ),
            "Restaurang": st.column_config.TextColumn("Restaurang", disabled=True, width="medium"),
            "Kök": st.column_config.TextColumn("Kök", disabled=True, width="medium"),
            "Adress": st.column_config.TextColumn("Adress", disabled=True, width="small"),
        },
        hide_index=True,
        use_container_width=True,
        height=490,
    )

    # Propagate checkbox changes into session state
    for _, row in edited_df.iterrows():
        st.session_state.visited[row["Restaurang"]] = row["✅"]

    st.divider()
    st.caption("💡 Spara dina besök som en fil och ladda upp den nästa gång!")

    save_col, load_col = st.columns(2)
    with save_col:
        json_data = json.dumps(st.session_state.visited, ensure_ascii=False, indent=2)
        st.download_button(
            "💾 Spara framsteg",
            data=json_data,
            file_name="skanegatan_besok.json",
            mime="application/json",
            use_container_width=True,
        )
    with load_col:
        uploaded = st.file_uploader(
            "Ladda upp",
            type="json",
            label_visibility="collapsed",
        )
        if uploaded is not None:
            try:
                loaded = json.load(uploaded)
                for name, val in loaded.items():
                    if name in st.session_state.visited:
                        st.session_state.visited[name] = bool(val)
                st.success("Framsteg laddade!")
                st.rerun()
            except Exception:
                st.error("Kunde inte läsa filen.")

# ── Left column: map (runs second, uses fully updated session state) ──
with map_col:
    st.subheader("🗺️ Karta")
    st.caption("Klicka på en markör för mer info. 🔴 = Ej besökt &nbsp;|&nbsp; 🟢 = Besökt")

    m = folium.Map(
        location=[59.3151, 18.0762],
        zoom_start=16,
        tiles="CartoDB positron",
        prefer_canvas=True,
    )

    # Map legend
    legend_html = """
    <div style="
        position: fixed;
        bottom: 28px; left: 28px;
        background: white;
        padding: 10px 14px;
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.18);
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 12px;
        z-index: 1000;
        line-height: 1.8;
    ">
        <b style="font-size:13px;">Teckenförklaring</b><br>
        <span style="display:inline-block;width:12px;height:12px;border-radius:50%;
            background:#22c55e;margin-right:6px;vertical-align:middle;border:2px solid #16a34a;"></span>Besökt<br>
        <span style="display:inline-block;width:12px;height:12px;border-radius:50%;
            background:#ef4444;margin-right:6px;vertical-align:middle;border:2px solid #b91c1c;"></span>Ej besökt
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    for r in RESTAURANTS:
        is_visited = st.session_state.visited.get(r["name"], False)
        fill_color = "#22c55e" if is_visited else "#ef4444"
        border_color = "#16a34a" if is_visited else "#b91c1c"
        status_text = "✅ Besökt!" if is_visited else "⬜ Ej besökt ännu"
        status_color = "#16a34a" if is_visited else "#b91c1c"

        popup_html = f"""
        <div style="
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            min-width: 210px;
            max-width: 270px;
            padding: 4px 2px;
        ">
            <b style="font-size:15px;">{r['name']}</b><br>
            <span style="color:#555;font-size:12px;">{r['cuisine']}</span><br>
            <span style="color:#999;font-size:11px;">📍 {r['address']}</span>
            <hr style="margin:8px 0;border:none;border-top:1px solid #eee;">
            <p style="font-size:12px;margin:0;color:#333;line-height:1.5;">
                {r['description']}
            </p>
            <br>
            <b style="color:{status_color};font-size:13px;">{status_text}</b>
        </div>
        """

        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=11,
            color=border_color,
            fill=True,
            fill_color=fill_color,
            fill_opacity=0.88,
            weight=2.5,
            popup=folium.Popup(popup_html, max_width=290),
            tooltip=folium.Tooltip(
                f"<b>{r['name']}</b><br>"
                f"<span style='color:#666;font-size:11px;'>{r['cuisine']}</span>",
                style=(
                    "font-family:-apple-system,sans-serif;"
                    "font-size:12px;padding:6px 10px;"
                    "border-radius:6px;"
                ),
            ),
        ).add_to(m)

    st_folium(m, height=570, use_container_width=True)
