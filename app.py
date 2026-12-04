import json
import os
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium
import base64


def get_base64_image(image_path: str) -> str:
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode("utf-8")


sticker_path = "images/maid_sticker.png"
if os.path.exists(sticker_path):
    sticker_b64 = get_base64_image(sticker_path)
    sticker_icon = folium.CustomIcon(
        icon_image=f"data:image/png;base64,{sticker_b64}",
        icon_size=(64, 64),
    )
    folium.Marker(
        location=[12.9029, 77.5211],
        popup="Local Shop Guide Helper!",
        tooltip="Need help picking a spot?",
        icon=sticker_icon,
    ).add_to(m)

DATA_FILE = "stores_data.json"


def load_stores() -> list[dict]:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_stores(stores: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(stores, f, indent=2)


st.set_page_config(page_title="Local Business Promotion Map", layout="wide")
st.title("Local Business Promotion Map")
st.caption("Powered by OpenStreetMap & Leaflet — explore local deals, view store photos, and manage live stock.")

stores = load_stores()
store_names = [s["name"] for s in stores]

mode = st.sidebar.radio("Mode", ["Customer Map & Store View", "Retailer Inventory Editor"])

if mode == "Customer Map & Store View":
    categories = ["All"] + sorted({s["category"] for s in stores})
    selected_cat = st.sidebar.selectbox("Filter by Category", categories)

    filtered_stores = (
        stores if selected_cat == "All" else [s for s in stores if s["category"] == selected_cat]
    )

    col_map, col_details = st.columns([3, 2])

    with col_map:
        center_lat = filtered_stores[0]["lat"] if filtered_stores else 12.996
        center_lon = filtered_stores[0]["lon"] if filtered_stores else 77.714

        m = folium.Map(location=[center_lat, center_lon], zoom_start=15, tiles="OpenStreetMap")

        for store in filtered_stores:
            popup_html = (
                f"<b>{store['name']}</b><br>"
                f"<i>{store['category']}</i><br>"
                f"Promo: {store['promo']}<br>"
                f"Items listed: {len(store['items'])}"
            )
            folium.Marker(
                location=[store["lat"], store["lon"]],
                popup=folium.Popup(popup_html, max_width=260),
                tooltip=f"{store['name']} — Click for details",
                icon=folium.Icon(color="green", icon="shopping-bag", prefix="fa"),
            ).add_to(m)

        st_folium(m, width="100%", height=460, returned_objects=[])

    with col_details:
        if not filtered_stores:
            st.info("No stores match the selected category.")
        else:
            chosen_name = st.selectbox("Select a Store to Inspect", [s["name"] for s in filtered_stores])
            store = next(s for s in filtered_stores if s["name"] == chosen_name)

            st.subheader(store["name"])
            st.write(f"**Category:** {store['category']}  |  **Offer:** {store['promo']}")

            if store.get("image") and os.path.exists(store["image"]):
                st.image(store["image"], caption=store["name"], use_container_width=True)
            else:
                st.warning("Add a store image in the `images/` folder to display the photo here.")

            st.markdown("#### Available Items, Prices & Quantity")
            df = pd.DataFrame(store["items"])
            if not df.empty:
                df_display = df.rename(
                    columns={"item": "Item", "price": "Price (₹)", "quantity": "Quantity"}
                )
                st.dataframe(df_display, use_container_width=True, hide_index=True)
            else:
                st.info("No items currently listed for this store.")

else:
    st.subheader("Retailer Portal — Edit Prices, Quantities & Items")
    chosen_store_name = st.selectbox("Choose Your Store", store_names)
    store_idx = next(i for i, s in enumerate(stores) if s["name"] == chosen_store_name)
    store = stores[store_idx]

    promo_input = st.text_input("Active Promotion Banner", value=store.get("promo", ""))

    st.markdown("**Edit Existing Items**")
    edited_df = st.data_editor(
        pd.DataFrame(store["items"]),
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "item": st.column_config.TextColumn("Item Name", required=True),
            "price": st.column_config.NumberColumn("Price (₹)", min_value=0, step=1, required=True),
            "quantity": st.column_config.NumberColumn("Quantity", min_value=0, step=1, required=True),
        },
        key=f"editor_{store['id']}",
    )

    st.markdown("**Optional: Upload / Replace Store Image**")
    uploaded_img = st.file_uploader("Upload storefront or featured product image", type=["png", "jpg", "jpeg"])

    if st.button("Save Changes", type="primary"):
        os.makedirs("images", exist_ok=True)
        if uploaded_img is not None:
            img_path = os.path.join("images", f"{store['id']}_{uploaded_img.name}")
            with open(img_path, "wb") as img_file:
                img_file.write(uploaded_img.getbuffer())
            store["image"] = img_path

        cleaned_items = []
        for _, row in edited_df.iterrows():
            if pd.notna(row.get("item")) and str(row.get("item")).strip():
                cleaned_items.append(
                    {
                        "item": str(row["item"]).strip(),
                        "price": int(row["price"]) if pd.notna(row["price"]) else 0,
                        "quantity": int(row["quantity"]) if pd.notna(row["quantity"]) else 0,
                    }
                )

        store["promo"] = promo_input.strip()
        store["items"] = cleaned_items
        stores[store_idx] = store
        save_stores(stores)
        st.success("Store details, image, prices, and quantities updated!")
