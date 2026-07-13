"""
HW2-4: 氣溫預報 Web App
使用 Streamlit 建立氣溫預報 Web App，
提供下拉選單讓使用者選擇地區，
使用折線圖與表格顯示一週的氣溫資料，
資料來源為 SQLite3 資料庫
"""

import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import pydeck as pdk

# ===== 設定中文字型 =====
matplotlib.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "SimHei", "Arial Unicode MS"]
matplotlib.rcParams["axes.unicode_minus"] = False

# ===== 資料庫設定 =====
DB_NAME = "data.db"
TABLE_NAME = "TemperatureForecasts"

# 各區大致經緯度，用於繪製氣溫地圖
COORDS = {
    "北部地區": {"lat": 25.0330, "lon": 121.5654},
    "中部地區": {"lat": 24.1477, "lon": 120.6736},
    "南部地區": {"lat": 22.6208, "lon": 120.3120},
    "東北部地區": {"lat": 24.7524, "lon": 121.7536},
    "東部地區": {"lat": 23.9872, "lon": 121.6068},
    "東南部地區": {"lat": 22.7561, "lon": 121.1555}
}

def get_regions():
    """ 從 SQLite 資料庫查詢所有地區名稱 """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(f"SELECT DISTINCT regionName FROM {TABLE_NAME}")
    regions = [row[0] for row in cursor.fetchall()]
    conn.close()
    return regions

def get_all_dates():
    """ 從 SQLite 資料庫查詢所有日期名稱 """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(f"SELECT DISTINCT dataDate FROM {TABLE_NAME} ORDER BY dataDate")
    dates = [row[0] for row in cursor.fetchall()]
    conn.close()
    return dates

def get_temperature_data(region_name):
    """ 從 SQLite 資料庫查詢指定地區的氣溫資料 """
    conn = sqlite3.connect(DB_NAME)
    query = f"""
        SELECT dataDate, minT, maxT
        FROM {TABLE_NAME}
        WHERE regionName = ?
        ORDER BY dataDate
    """
    df = pd.read_sql_query(query, conn, params=(region_name,))
    conn.close()
    return df

def get_map_data(date):
    """ 從 SQLite 查詢某日期全台氣溫 """
    conn = sqlite3.connect(DB_NAME)
    query = f"""
        SELECT regionName, minT, maxT
        FROM {TABLE_NAME}
        WHERE dataDate = ?
    """
    df = pd.read_sql_query(query, conn, params=(date,))
    conn.close()
    return df


# ===== Streamlit 頁面配置 =====
st.set_page_config(
    page_title="氣溫預報 Web App",
    page_icon="🌡️",
    layout="wide"
)

# ===== 自訂深色主題樣式 =====
st.markdown("""
<style>
    .main-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: bold;
        color: #E0E0E0;
        margin-bottom: 1rem;
        font-family: 'Microsoft JhengHei', sans-serif;
    }
    .stSelectbox label {
        font-size: 1.1rem;
        color: #B0B0B0;
    }
</style>
""", unsafe_allow_html=True)

# ===== 主標題 =====
st.markdown('<h1 class="main-title">Temperature Forecast Web App</h1>', unsafe_allow_html=True)

# 檢查資料庫錯誤
try:
    regions = get_regions()
    dates = get_all_dates()
except Exception:
    st.error("無法連接資料庫，請先執行 hw2_3.py 建立資料庫！")
    st.stop()

if not regions:
    st.warning("資料庫中沒有資料，請先執行 hw2_3.py 存入資料！")
    st.stop()


# ==========================================
# 新增功能: 溫度分佈地圖 (可選擇日期)
# ==========================================
st.subheader("全台氣溫分佈地圖")
col_map1, col_map2 = st.columns([1, 2])

with col_map1:
    selected_date = st.selectbox("Select Date for Map View", dates)

map_df = get_map_data(selected_date)

# 寫入經緯度與文字標籤
map_df['lat'] = map_df['regionName'].map(lambda x: COORDS.get(x, {}).get('lat', 23.5))
map_df['lon'] = map_df['regionName'].map(lambda x: COORDS.get(x, {}).get('lon', 121.0))
# 地圖上顯示最高溫
map_df['temp_text'] = map_df['maxT'].astype(str) + "°C"

# 定義 Pydeck 圖層
scatter_layer = pdk.Layer(
    "ScatterplotLayer",
    map_df,
    get_position="[lon, lat]",
    get_color="[255, 75, 75, 200]",
    get_radius=12000,
)

text_layer = pdk.Layer(
    "TextLayer",
    map_df,
    get_position="[lon, lat]",
    get_text="temp_text",
    get_size=18,
    get_color="[255, 255, 255, 255]",
    get_alignment_baseline="'bottom'",
)

view_state = pdk.ViewState(latitude=23.7, longitude=121.0, zoom=6, pitch=0)

# 繪製地圖並加註 Tooltip
st.pydeck_chart(
    pdk.Deck(
        layers=[scatter_layer, text_layer],
        initial_view_state=view_state,
        tooltip={"text": "{regionName}\n最高溫: {maxT}°C\n最低溫: {minT}°C"}
    )
)

st.markdown("---")

# ==========================================
# 原始功能: 地區趨勢折線圖與表格
# ==========================================
st.subheader("地區氣溫趨勢分析")
selected_region = st.selectbox("Select a Region", regions)

df = get_temperature_data(selected_region)

if df.empty:
    st.warning(f"{selected_region} 沒有氣溫資料")
    st.stop()

# 分割左右兩欄顯示圖表與資料庫
col1, col2 = st.columns([3, 2])

# ===== 折線圖 =====
with col1:
    st.markdown(f"**Temperature Trends for {selected_region}**")
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#0E1117")
    ax.set_facecolor("#0E1117")

    # 繪製最低溫與最高溫折線
    ax.plot(df["dataDate"], df["minT"], marker="o", linewidth=2,
            color="#4FC3F7", label="MinT", markersize=5)
    ax.plot(df["dataDate"], df["maxT"], marker="o", linewidth=2,
            color="#FF8A65", label="MaxT", markersize=5)

    ax.set_xlabel("Date", color="#B0B0B0", fontsize=12)
    ax.set_ylabel("Temperature (°C)", color="#B0B0B0", fontsize=12)
    ax.tick_params(axis="x", colors="#B0B0B0", rotation=30)
    ax.tick_params(axis="y", colors="#B0B0B0")
    ax.legend(facecolor="#1E1E1E", edgecolor="#444", labelcolor="#E0E0E0", fontsize=10)
    ax.grid(True, alpha=0.2, color="#555")

    for spine in ax.spines.values():
        spine.set_color("#444")

    plt.tight_layout()
    st.pyplot(fig)

# ===== 表格 =====
with col2:
    st.markdown(f"**Temperature Data for {selected_region}**")
    display_df = df.rename(columns={
        "dataDate": "dataDate",
        "minT": "MinT",
        "maxT": "MaxT"
    })
    st.dataframe(display_df, use_container_width=True, hide_index=False)
