"""
HW2-3: 將氣溫資料儲存到 SQLite3 資料庫
建立 SQLite3 資料庫 (data.db)，創建 TemperatureForecasts 表，
將氣溫資料存入並查詢驗證
"""

import sqlite3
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

# ===== 資料庫設定 =====
DB_NAME = "data.db"
TABLE_NAME = "TemperatureForecasts"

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
    回傳: list of dict，每筆包含 regionName, dataDate, minT, maxT
    """
    temperature_records = []

    try:
        locations = (data["cwaopendata"]["resources"]["resource"]["data"]
                        ["agrWeatherForecasts"]["weatherForecasts"]["location"])

        for location in locations:
            region_name = location["locationName"]
            weather_elements = location["weatherElements"]
            max_temp_daily = weather_elements["MaxT"]["daily"]
            min_temp_daily = weather_elements["MinT"]["daily"]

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

    except KeyError as e:
        print(f"[FAIL] JSON 資料結構解析錯誤: {e}")
        return []

    return temperature_records


def create_database():
    """
    建立 SQLite3 資料庫及 TemperatureForecasts 資料表
    欄位: id (主鍵), regionName (地區名稱), dataDate (時間),
          maxT (最高氣溫), minT (最低氣溫)
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 建立資料表（若已存在則先刪除，確保資料為最新）
    cursor.execute(f"DROP TABLE IF EXISTS {TABLE_NAME}")
    cursor.execute(f"""
        CREATE TABLE {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            regionName TEXT NOT NULL,
            dataDate TEXT NOT NULL,
            maxT INTEGER NOT NULL,
            minT INTEGER NOT NULL
        )
    """)

    conn.commit()
    print(f"[OK] 資料庫 '{DB_NAME}' 及資料表 '{TABLE_NAME}' 建立成功！")
    return conn


def insert_data(conn, records):
    """
    將氣溫資料存入資料庫
    """
    cursor = conn.cursor()

    for record in records:
        cursor.execute(f"""
            INSERT INTO {TABLE_NAME} (regionName, dataDate, maxT, minT)
            VALUES (?, ?, ?, ?)
        """, (record["regionName"], record["dataDate"],
              record["maxT"], record["minT"]))

    conn.commit()
    print(f"[OK] 成功存入 {len(records)} 筆氣溫資料！")


def query_all_regions(conn):
    """
    查詢: 列出所有地區名稱
    """
    cursor = conn.cursor()
    cursor.execute(f"SELECT DISTINCT regionName FROM {TABLE_NAME}")
    regions = cursor.fetchall()

    print("\n" + "=" * 60)
    print("查詢結果: 所有地區名稱")
    print("=" * 60)
    for i, region in enumerate(regions, 1):
        print(f"  {i}. {region[0]}")

    return regions


def query_central_region(conn):
    """
    查詢: 列出中部地區的氣溫資料
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT id, regionName, dataDate, maxT, minT
        FROM {TABLE_NAME}
        WHERE regionName = '中部地區'
        ORDER BY dataDate
    """)
    rows = cursor.fetchall()

    print("\n" + "=" * 60)
    print("查詢結果: 中部地區的氣溫資料")
    print("=" * 60)
    print(f"{'id':<5} {'regionName':<12} {'dataDate':<15} {'MaxT':<8} {'MinT':<8}")
    print("-" * 50)
    for row in rows:
        print(f"{row[0]:<5} {row[1]:<12} {row[2]:<15} {row[3]:<8} {row[4]:<8}")

    return rows


def query_all_data(conn):
    """
    查詢: 列出所有資料（驗證用）
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT id, regionName, dataDate, maxT, minT
        FROM {TABLE_NAME}
        ORDER BY id
    """)
    rows = cursor.fetchall()

    print("\n" + "=" * 60)
    print("查詢結果: 所有氣溫資料")
    print("=" * 60)
    print(f"{'id':<5} {'regionName':<12} {'dataDate':<15} {'MaxT':<8} {'MinT':<8}")
    print("-" * 50)
    for row in rows:
        print(f"{row[0]:<5} {row[1]:<12} {row[2]:<15} {row[3]:<8} {row[4]:<8}")

    return rows


if __name__ == "__main__":
    # Step 1: 獲取天氣預報資料
    print("正在調用 CWA API 獲取天氣預報資料...")
    weather_data = fetch_weather_data()
    print("[OK] 資料獲取成功！\n")

    # Step 2: 提取氣溫資料
    print("正在提取氣溫資料...")
    temp_records = extract_temperature_data(weather_data)
    print(f"[OK] 共提取 {len(temp_records)} 筆氣溫資料\n")

    # Step 3: 建立資料庫並存入資料
    conn = create_database()
    insert_data(conn, temp_records)

    # Step 4: 查詢驗證
    # 列出所有地區名稱
    query_all_regions(conn)

    # 列出中部地區的氣溫資料
    query_central_region(conn)

    # 列出所有資料
    query_all_data(conn)

    # 關閉資料庫連線
    conn.close()
    print(f"\n[OK] 資料庫連線已關閉。資料庫檔案: {DB_NAME}")
