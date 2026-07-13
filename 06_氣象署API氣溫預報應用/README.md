# HW2: 氣溫預報 Web App（使用 CWA API）

本專案為 HW2，透過串接中央氣象署 (CWA) API 獲取氣溫資料，並開發即時視覺化氣溫預報的 Web App。

## Live Demo
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://andy19588-web-crawler-hw-hw2-4-4d8tb7.streamlit.app/)

👉 **[點此直接開啟 Live Demo](https://andy19588-web-crawler-hw-hw2-4-4d8tb7.streamlit.app/)**

---

## 專案功能總結與說明

本專案分為四個主要的作業要求部分：

### [HW2-1] 獲取天氣預報資料
- **檔案：** `hw2_1.py`
- **說明：** 使用 `requests` 套件呼叫 CWA 的 `F-A0010-001` (一週農業氣象預報) API。因授權需透過金鑰，我們採用 `.env` 保護 token，並用 Python 存取 JSON 格式資料。程式碼中不僅將回應轉為 Dict，還利用 `json.dumps()` 將資料格式化輸出以便觀察。

### [HW2-2] 分析資料，提取最高與最低氣溫
- **檔案：** `hw2_2.py`
- **說明：** 分析 HW2-1 獲得的 JSON 結構，定位各區 (共 6 區) 各日期的 `MaxT` (最高氣溫) 及 `MinT` (最低氣溫)，最後將其提取並整理為列表 `[{"regionName":..., "dataDate":..., "minT":..., "maxT":...}]` 的乾淨資料結構。

### [HW2-3] 將氣溫資料儲存到 SQLite3 資料庫
- **檔案：** `hw2_3.py`
- **說明：** 將提取後的預報溫度資料儲存進 SQLite3 資料庫（檔案名稱為 `data.db`）。建立資料表 `TemperatureForecasts`，並包含 `id`, `regionName`, `dataDate`, `maxT`, `minT` 等必要欄位。實作中同時包含查詢功能，驗證資料存入的正確性，例如列出所有地區，與只列出「中部地區」的資料。

### [HW2-4] 實作氣溫預報 Web App
- **檔案：** `hw2_4.py`
- **說明：** 以前端介面套件 `streamlit` 開發互動式的 Web App。本專案整合了兩大區塊：
  1. 搭載 `pydeck` 與經緯度數據實作的全台氣溫分佈地圖，可透過下拉選單切換日期，地圖上的標籤會即刻變更溫度顯示。
  2. 動態自 `data.db` 撈取區域資料，透過 matplotlib 繪出地區一週最高與最低溫趨勢折線圖，並附上完整數據表格供檢視。全站支援深色主題呈現最佳視覺體驗。

---

## 介面截圖展示

以下為相關功能與資料庫的範例與截圖（參考資料夾內附圖）：

### 1. 下拉選單選擇地區
![下拉選單範例](./1.png)

### 2. 資料庫欄位結構預覽
![資料庫範例](./2.png)

### 3. 一週氣溫趨勢折線圖
![折線圖範例](./3.png)

### 4. 氣溫資料詳細表格
![表格範例](./4.png)

### 5. 全台氣溫分佈地圖 (含日期選單)
![地圖範例](./5.png)

---

## 快速啟動指南

1. **安裝環境依賴：**
   ```bash
   pip install -r requirements.txt
   ```
2. **申請並設定 API 金鑰：**
   建立 `.env` 檔案，填入您的授權碼：
   ```
   CWA_API_KEY=YOUR_AUTH_KEY_HERE
   ```
3. **建立資料庫與載入資料：**
   ```bash
   python hw2_3.py
   ```
4. **啟動 Web App：**
   ```bash
   streamlit run hw2_4.py
   ```
