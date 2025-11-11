import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Virgin Marketplace", layout="wide")

# ====== Clean, basic visible theme (white/grey) ======
st.markdown("""
<style>
.stApp { background-color: #FFFFFF !important; color:#000 !important; font-family: Arial, Helvetica, sans-serif; }
h1,h2,h3,h4, label, p, div { color:#000 !important; }
.card { background:#F7F7F7; padding:16px; border-radius:10px; border:1px solid #E2E2E2; }
img { border-radius: 6px; }
.stButton>button { background:#EAEAEA !important; color:#000 !important; border-radius:8px; padding:0.5rem 1rem; border:1px solid #D5D5D5; }
.stMetric { padding: 6px 0; }
hr { border: none; border-top: 1px solid #E6E6E6; margin: 8px 0 16px 0; }
</style>
""", unsafe_allow_html=True)

BASE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(BASE, "marketplace_items.csv"))

# New query param API only
material_name = st.query_params.get("material", "")

st.title("Virgin Atlantic – Resell & Refurb Marketplace")

# Sidebar: simple, clean
with st.sidebar:
    st.header("Filter")
    categories = ["All"] + sorted(df["category"].unique().tolist())
    cat = st.selectbox("Category", categories, index=0)
    search = st.text_input("Search by name")

# Apply filters
filtered = df.copy()
if cat != "All":
    filtered = filtered[filtered["category"] == cat]
if search:
    filtered = filtered[filtered["material"].str.contains(search, case=False, na=False)]

def digital_passport_panel(item):
    st.subheader("Digital Passport")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Component Type", str(item["component_type"]))
    c2.metric("Fair Market Value", f"£{int(item['fair_market_value']):,}")
    c3.metric("CO₂ Saved", f"{int(item['co2_saved']):,} kg")
    c4.metric("Refurbishment Status", str(item["refurb_status"]))
    st.markdown("<hr/>", unsafe_allow_html=True)

def render_item(item):
    st.header(item["material"])
    img_path = os.path.join(BASE, "images", str(item["image_file"]))
    if os.path.exists(img_path):
        st.image(img_path, use_column_width=True)

    # Passport strip
    digital_passport_panel(item)

    # Action bar
    st.subheader("Actions")
    a1, a2, a3 = st.columns(3)
    a1.button("Resell")
    a2.button("Refurbish")
    a3.button("Recycle")

# If deep-linked via QR param ?material=...
if material_name and material_name in df["material"].values:
    row = df[df["material"] == material_name].iloc[0]
    render_item(row)
else:
    # OG-style browse grid (clean)
    st.subheader("Browse Materials")
    records = filtered.to_dict(orient="records")
    for i in range(0, len(records), 3):
        cols = st.columns(3)
        for col, rec in zip(cols, records[i:i+3]):
            with col:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                p = os.path.join(BASE, "images", str(rec["image_file"]))
                if os.path.exists(p):
                    st.image(p, use_column_width=True)
                st.markdown(f"**{rec['material']}**")
                st.caption(f"{rec['category']} • {rec['refurb_status']}")
                if st.button(f"View {rec['material']}", key=f"view_{i}_{rec['material']}"):
                    st.query_params.update({"material": rec["material"]})
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
