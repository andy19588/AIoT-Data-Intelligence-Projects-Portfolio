"""
HW2-1: 獲取天氣預報資料
使用 CWA API 獲取台灣各地區一週的天氣預報資料（JSON 格式）
資料集: F-A0010-001 (一週農業氣象預報)
"""

import requests
import json
import os
import sys
import urllib3
from dotenv import load_dotenv

# 修正 Windows 終端機編碼問題
sys.stdout.reconfigure(encoding="utf-8")

# 關閉 SSL 警告（CWA 網站憑證問題）
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===== 載入環境變數 =====
load_dotenv()
API_KEY = os.getenv("CWA_API_KEY")

# ===== API 設定 =====
BASE_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/"
DATA_ID = "F-A0010-001"


def fetch_weather_data():
    """
    調用 CWA API 獲取一週農業氣象預報資料
    回傳: JSON 格式的天氣預報資料 (dict)
    """
    url = f"{BASE_URL}{DATA_ID}"
    params = {
        "Authorization": API_KEY,
        "format": "JSON"
    }

    print("正在調用 CWA API 獲取天氣預報資料...")
    print(f"URL: {url}")
    print(f"參數: format=JSON")
    print("-" * 60)

    try:
        response = requests.get(url, params=params, verify=False)
        response.raise_for_status()  # 若狀態碼非 200，拋出例外

        data = response.json()
        print(f"[OK] API 調用成功！狀態碼: {response.status_code}")
        return data

    except requests.exceptions.RequestException as e:
        print(f"[FAIL] API 調用失敗: {e}")
        return None


def observe_data(data):
    """
    使用 json.dumps 觀察獲得的資料結構
    """
    if data is None:
        print("無資料可觀察")
        return

    print("\n" + "=" * 60)
    print("觀察獲得的資料")
    print("=" * 60)

    # 觀察整體資料結構（僅顯示前 2000 字元，避免輸出過長）
    formatted_json = json.dumps(data, indent=2, ensure_ascii=False)
    print(f"\n資料總長度: {len(formatted_json)} 字元")
    print(f"\n資料前 2000 字元預覽:")
    print("-" * 60)
    print(formatted_json[:2000])
    print("...")

    # 觀察資料的頂層結構
    print(f"\n頂層 keys: {list(data.keys())}")

    if "cwaopendata" in data:
        cwadata = data["cwaopendata"]
        print(f"cwaopendata keys: {list(cwadata.keys())}")
        print(f"  datasetName: {cwadata.get('datasetName', 'N/A')}")

        # 觀察地區資訊
        forecasts = (cwadata.get("resources", {})
                           .get("resource", {})
                           .get("data", {})
                           .get("agrWeatherForecasts", {})
                           .get("weatherForecasts", {}))

        if "location" in forecasts:
            locations = forecasts["location"]
            print(f"\n地區數量: {len(locations)}")
            for loc in locations:
                print(f"   - {loc.get('locationName', 'N/A')}")

    # 將完整資料儲存到檔案以便查看
    output_file = "hw2_1_output.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n完整資料已儲存至: {output_file}")


if __name__ == "__main__":
    # 調用 CWA API 獲取天氣預報資料
    weather_data = fetch_weather_data()

    # 觀察獲得的資料
    observe_data(weather_data)
