"""
HW2-2: 分析資料，提取最高與最低氣溫的資料
分析天氣預報資料的 JSON 格式，找出最高與最低氣溫的資料位置，並提取出來
"""

import requests
import json
import os
import sys
import urllib3
from dotenv import load_dotenv

# 修正 Windows 終端機編碼問題
sys.stdout.reconfigure(encoding="utf-8")

# 關閉 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ===== 載入環境變數 =====
load_dotenv()
API_KEY = os.getenv("CWA_API_KEY")

# ===== API 設定 =====
BASE_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/"
DATA_ID = "F-A0010-001"


def fetch_weather_data():
    """
    調用 CWA API 獲取天氣預報資料
    """
    url = f"{BASE_URL}{DATA_ID}"
    params = {
        "Authorization": API_KEY,
        "format": "JSON"
    }

    response = requests.get(url, params=params, verify=False)
    response.raise_for_status()
    return response.json()


def extract_temperature_data(data):
    """
    從天氣預報資料中提取最高與最低氣溫資料

    JSON 資料路徑:
    data -> cwaopendata -> resources -> resource -> data
         -> agrWeatherForecasts -> weatherForecasts -> location -> []
            每個 location 包含:
              - locationName: 地區名稱
              - weatherElements:
                  - MaxT -> daily -> [] -> dataDate, temperature
                  - MinT -> daily -> [] -> dataDate, temperature

    回傳: list of dict，每筆包含 regionName, dataDate, minT, maxT
    """
    temperature_records = []

    print("=" * 60)
    print("分析 JSON 資料結構，提取最高與最低氣溫")
    print("=" * 60)

    try:
        # 取得地區列表
        locations = (data["cwaopendata"]["resources"]["resource"]["data"]
                        ["agrWeatherForecasts"]["weatherForecasts"]["location"])

        for location in locations:
            region_name = location["locationName"]
            print(f"\n地區: {region_name}")
            print("-" * 40)

            # 取得 MaxT 和 MinT 的 daily 資料
            weather_elements = location["weatherElements"]
            max_temp_daily = weather_elements["MaxT"]["daily"]
            min_temp_daily = weather_elements["MinT"]["daily"]

            # 提取每個日期的最高與最低氣溫
            for i in range(min(len(max_temp_daily), len(min_temp_daily))):
                data_date = max_temp_daily[i]["dataDate"]
                max_t = int(max_temp_daily[i]["temperature"])
                min_t = int(min_temp_daily[i]["temperature"])

                record = {
                    "regionName": region_name,
                    "dataDate": data_date,
                    "minT": min_t,
                    "maxT": max_t
                }
                temperature_records.append(record)

                print(f"  {data_date} | 最低溫: {min_t} C | 最高溫: {max_t} C")

    except KeyError as e:
        print(f"[FAIL] JSON 資料結構解析錯誤，找不到 key: {e}")
        return []

    return temperature_records


def observe_extracted_data(records):
    """
    使用 json.dumps 觀察提取的氣溫資料
    """
    print("\n" + "=" * 60)
    print("觀察提取的氣溫資料")
    print("=" * 60)

    formatted_json = json.dumps(records, indent=2, ensure_ascii=False)
    print(f"\n共提取 {len(records)} 筆氣溫資料")
    print(f"\n提取的資料 (JSON 格式):")
    print("-" * 60)
    print(formatted_json)

    # 將提取結果儲存到檔案
    output_file = "hw2_2_output.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"\n提取的資料已儲存至: {output_file}")


if __name__ == "__main__":
    # Step 1: 獲取天氣預報資料
    print("正在調用 CWA API 獲取天氣預報資料...")
    weather_data = fetch_weather_data()
    print("[OK] 資料獲取成功！\n")

    # Step 2: 提取最高與最低氣溫
    temp_records = extract_temperature_data(weather_data)

    # Step 3: 觀察提取的資料
    observe_extracted_data(temp_records)
