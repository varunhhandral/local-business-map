import json
import os
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

DATA_FILE = "stores_data.json"
IMAGES_DIR = "images"

DEFAULT_STORES = [
    {
        "id": "the-adda",
        "name": "THE #ADDA",
        "category": "Food & Drinks",
        "lat": 12.90265,
        "lon": 77.51945,
        "image": "images/the-adda.png",
        "promo": "Student & evening hangout specials on tea, coffee, shakes & bites",
        "items": [
            {"item": "Black Tea", "price": 15, "quantity": 40},
            {"item": "Ginger Tea", "price": 18, "quantity": 40},
            {"item": "Masala Tea", "price": 18, "quantity": 40},
            {"item": "Green Tea", "price": 15, "quantity": 30},
            {"item": "Lemon Tea", "price": 15, "quantity": 30},
            {"item": "Lemon Tea with Honey", "price": 22, "quantity": 25},
            {"item": "Lemon Honey Ginger Tea", "price": 22, "quantity": 25},
            {"item": "Normal Coffee", "price": 15, "quantity": 40},
            {"item": "Black Coffee", "price": 15, "quantity": 30},
            {"item": "Dry Ginger Coffee", "price": 22, "quantity": 25},
            {"item": "Normal Milk", "price": 15, "quantity": 25},
            {"item": "Hot Badam Milk", "price": 22, "quantity": 25},
            {"item": "Horlicks", "price": 20, "quantity": 25},
            {"item": "Boost", "price": 20, "quantity": 25},
            {"item": "Hot Chocolate", "price": 45, "quantity": 20},
            {"item": "Hot Chocolate (Special)", "price": 60, "quantity": 15},
            {"item": "Lime Juice", "price": 25, "quantity": 30},
            {"item": "Lime Mint Juice", "price": 30, "quantity": 30},
            {"item": "Watermelon Juice", "price": 35, "quantity": 25},
            {"item": "Muskmelon Juice", "price": 40, "quantity": 25},
            {"item": "Pineapple Juice", "price": 40, "quantity": 25},
            {"item": "Mosambi Juice", "price": 40, "quantity": 25},
            {"item": "Pomegranate Juice", "price": 70, "quantity": 20},
            {"item": "Apple Juice", "price": 60, "quantity": 20},
            {"item": "Pulpy Grape Juice", "price": 65, "quantity": 20},
            {"item": "Banana Milkshake", "price": 35, "quantity": 25},
            {"item": "Badam Milkshake", "price": 55, "quantity": 25},
            {"item": "Oreo Milkshake", "price": 55, "quantity": 25},
            {"item": "Rose Milkshake", "price": 45, "quantity": 20},
            {"item": "Strawberry Milkshake", "price": 45, "quantity": 20},
            {"item": "Mango Milkshake", "price": 60, "quantity": 20},
            {"item": "Apple Milkshake", "price": 70, "quantity": 15},
            {"item": "Muskmelon Milkshake", "price": 45, "quantity": 20},
            {"item": "Pomegranate Milkshake", "price": 70, "quantity": 15},
            {"item": "Chikku Milkshake", "price": 60, "quantity": 15},
            {"item": "Butter Fruit Milkshake", "price": 70, "quantity": 15},
            {"item": "Cold Coffee", "price": 60, "quantity": 25},
            {"item": "Vanilla Ice Cream Shake", "price": 40, "quantity": 20},
            {"item": "Strawberry Ice Cream Shake", "price": 45, "quantity": 20},
            {"item": "Chocolate Ice Cream Shake", "price": 55, "quantity": 20},
            {"item": "Plain French Fries", "price": 50, "quantity": 30},
            {"item": "Peri Peri French Fries", "price": 60, "quantity": 30},
            {"item": "Veg Nuggets", "price": 70, "quantity": 25},
            {"item": "Chicken Nuggets", "price": 80, "quantity": 25},
            {"item": "Veggie Loaded Fries", "price": 120, "quantity": 15},
            {"item": "Chicken Loaded Fries", "price": 140, "quantity": 15},
            {"item": "Veg Roll", "price": 45, "quantity": 25},
            {"item": "Veg Paneer Roll", "price": 60, "quantity": 20},
            {"item": "Paneer Tikka Roll", "price": 75, "quantity": 20},
            {"item": "Aloo Tikka Roll", "price": 55, "quantity": 20},
            {"item": "Mushroom Roll", "price": 70, "quantity": 20},
            {"item": "Egg Roll", "price": 55, "quantity": 20},
            {"item": "Chicken Roll", "price": 75, "quantity": 20},
            {"item": "Egg Chicken Roll", "price": 85, "quantity": 20},
            {"item": "Extra Cheese", "price": 20, "quantity": 40},
        ],
    }
]


def load_stores() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        save_stores(DEFAULT_STORES)
        return DEFAULT_STORES
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) and data else DEFAULT_STORES


def save_stores(stores: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(stores, f, indent=2)


def get_pin_color(category: str) -> str:
    colors = {
        "Food & Drinks": "green",
        "Retail & Goods": "purple",
        "Artisans & Services": "blue",
    }
    return colors.get(category, "red")


st.set_page_config(page_title="Local Business Promotion Map", layout="wide")
st.title("Local Business Promotion Map")
st.caption(
    "Powered by OpenStreetMap & Leaflet — browse local stores, view photos, check live prices & stock, and edit as a retailer."
)

stores = load_stores()
store_names = [s["name"] for s in stores]

mode = st.sidebar.radio("Mode", ["Customer Map & Store View", "Retailer Inventory Editor"])

if mode == "Customer Map & Store View":
    categories = ["All"] + sorted({s.get("category", "Local Shop") for s in stores})
    selected_cat = st.sidebar.selectbox("Filter by Category", categories)

    filtered_stores = (
        stores
        if selected_cat == "All"
        else [s for s in stores if s.get("category", "Local Shop") == selected_cat]
    )

    col_map, col_details = st.columns([3, 2])

    with col_map:
        center_lat = filtered_stores[0]["lat"] if filtered_stores else 12.9027
        center_lon = filtered_stores[0]["lon"] if filtered_stores else 77.5195

        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=16,
            tiles="OpenStreetMap",
        )

        for store in filtered_stores:
            popup_html = (
                f"<b>{store['name']}</b><br>"
                f"<i>{store.get('category', 'Local Shop')}</i><br>"
                f"Offer: {store.get('promo', '')}<br>"
                f"Items listed: {len(store.get('items', []))}"
            )
            folium.Marker(
                location=[store["lat"], store["lon"]],
                popup=folium.Popup(popup_html, max_width=260),
                tooltip=f"{store['name']} — Click for details",
                icon=folium.Icon(
                    color=get_pin_color(store.get("category", "")),
                    icon="shopping-bag",
                    prefix="fa",
                ),
            ).add_to(m)

        st_folium(m, width="100%", height=480, returned_objects=[])

    with col_details:
        if not filtered_stores:
            st.info("No stores match the selected category.")
        else:
            chosen_name = st.selectbox(
                "Select a Store to Inspect",
                [s["name"] for s in filtered_stores],
            )
            store = next(s for s in filtered_stores if s["name"] == chosen_name)

            st.subheader(store["name"])
            st.write(
                f"**Category:** {store.get('category', 'Local Shop')}  |  "
                f"**Offer:** {store.get('promo', 'Ask in store')}"
            )

            img_path = store.get("image", "")
            if img_path and os.path.exists(img_path):
                st.image(img_path, caption=store["name"], use_container_width=True)
            else:
                st.warning(
                    "Store image not found yet. Upload it in the Retailer Inventory Editor or to the `images/` folder on GitHub."
                )

            st.markdown("#### Available Items, Prices & Quantity")
            items = store.get("items", [])
            if items:
                search_query = st.text_input(
                    "Search items",
                    placeholder="Filter by item name...",
                    key=f"search_{store['id']}",
                )
                df = pd.DataFrame(items)
                if search_query.strip():
                    df = df[df["item"].astype(str).str.contains(search_query.strip(), case=False, na=False)]
                df_display = df.rename(
                    columns={"item": "Item", "price": "Price (₹)", "quantity": "Quantity"}
                )
                st.dataframe(df_display, use_container_width=True, hide_index=True)
            else:
                st.info("No items currently listed for this store.")

else:
    st.subheader("Retailer Portal — Edit Prices, Quantities & Store Image")
    chosen_store_name = st.selectbox("Choose Your Store", store_names)
    store_idx = next(i for i, s in enumerate(stores) if s["name"] == chosen_store_name)
    store = stores[store_idx]

    promo_input = st.text_input("Active Promotion Banner", value=store.get("promo", ""))

    st.markdown("**Edit Existing Items (Add/Delete Rows, Update Price or Quantity)**")
    base_df = pd.DataFrame(store.get("items", []), columns=["item", "price", "quantity"])
    edited_df = st.data_editor(
        base_df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "item": st.column_config.TextColumn("Item Name", required=True),
            "price": st.column_config.NumberColumn("Price (₹)", min_value=0, step=1, required=True),
            "quantity": st.column_config.NumberColumn("Quantity", min_value=0, step=1, required=True),
        },
        key=f"editor_{store['id']}",
    )

    st.markdown("**Upload / Replace Store Photo**")
    uploaded_img = st.file_uploader(
        "Upload storefront or featured item image",
        type=["png", "jpg", "jpeg"],
        key=f"upload_{store['id']}",
    )

    if st.button("Save Changes", type="primary"):
        os.makedirs(IMAGES_DIR, exist_ok=True)
        if uploaded_img is not None:
            safe_name = os.path.basename(uploaded_img.name)
            saved_img_path = os.path.join(IMAGES_DIR, f"{store['id']}_{safe_name}")
            with open(saved_img_path, "wb") as img_file:
                img_file.write(uploaded_img.getbuffer())
            store["image"] = saved_img_path

        cleaned_items = []
        for _, row in edited_df.iterrows():
            item_name = row.get("item")
            if pd.notna(item_name) and str(item_name).strip():
                cleaned_items.append(
                    {
                        "item": str(item_name).strip(),
                        "price": int(row["price"]) if pd.notna(row.get("price")) else 0,
                        "quantity": int(row["quantity"]) if pd.notna(row.get("quantity")) else 0,
                    }
                )

        store["promo"] = promo_input.strip()
        store["items"] = cleaned_items
        stores[store_idx] = store
        save_stores(stores)
        st.success("Store details, photo, prices, and quantities saved!")
