# AIoT & Data Intelligence Projects Portfolio

Welcome to my **AIoT (Artificial Intelligence of Things) & Data Intelligence (DIC)** portfolio. This repository serves as a chronological archive of my practical implementations, course labs, and major projects. It spans front-end web design, embedded programming (Arduino/ESP32/Raspberry Pi), real-time sensor simulation, data visualization, web scraping, and machine learning.

---

## 📂 Portfolio Structure & Highlights

Below is a detailed summary of each project, ordered chronologically to reflect the learning progression:

| Folder Name | Technology Stack | Key Features & Description |
| :--- | :--- | :--- |
| 🌐 **[01_個人響應式網頁設計](./01_個人響應式網頁設計)** | HTML5, CSS3, JavaScript | A modern, Squarespace-inspired single-page responsive personal website showcasing portfolio details and design aesthetics. |
| 🔌 **[02_Arduino程式設計與硬體接線](./02_Arduino程式設計與硬體接線)** | Arduino, C++ | Introductory micro-controller scripting slides, physical pinout layout designs, and basic hardware configuration guidelines. |
| 📊 **[03_Streamlit虛擬感測器模擬器](./03_Streamlit虛擬感測器模擬器)** | Streamlit, SQLite3, Python | Simulates a DHT11 temperature/humidity sensor utilizing randomized loops. Stores readings every 2 seconds into a local DB and visualizes it via Streamlit. |
| 📡 **[04_ESP32實體感測器序列埠串接](./04_ESP32實體感測器序列埠串接)** | ESP32, DHT11, Serial (PySerial) | Reads physical DHT11 sensor data via ESP32, transmits it to a local host PC over a USB Serial link, and registers data into SQLite3 using Python. |
| 🕷️ **[05_網路爬蟲與資料解析](./05_網路爬蟲與資料解析)** | Python, Zipfile, CSV/JSON | Custom crawler scripts to fetch web resources, parse structures, and organize extracted data cleanly into JSON and CSV files. |
| 🌤️ **[06_氣象署API氣溫預報應用](./06_氣象署API氣溫預報應用)** | Streamlit, CWA API, Python | Integrates Taiwan's Central Weather Administration (CWA) API to build a real-time responsive web app forecasting and mapping temperatures. |
| 📈 **[07_CRISP-DM線性回歸應用](./07_CRISP-DM線性回歸應用)** | Streamlit, Scikit-Learn | Interactive tool executing a complete CRISP-DM workflow. Allows users to generate synthetic datasets, train a Linear Regression model, evaluate (MSE, R²), and save weights. |
| 🧬 **[08_乳癌資料多元線性回歸分析](./08_乳癌資料多元線性回歸分析)** | Python, Pandas, Matplotlib | Practical machine learning analyzing the Breast Cancer Wisconsin dataset. Models tumor radius/smoothness to predict mean area under a regression boundary. |
| 👁️ **[09_樹莓派手勢影像辨識](./09_樹莓派手勢影像辨識)** | OpenCV, MobileNetV2, SVM, Pi | Real-time gesture recognition (Rock, Paper, Scissors) deployed on a Raspberry Pi using SVM, MobileNetV2, and EfficientNetB0 models trained on custom datasets. |
| 💡 **[10_辦公室能源偵探專案提案](./10_辦公室能源偵探專案提案)** | TinyML, ESP32, NILM | Project proposal document and presentation mapping out an AIoT-driven Non-Intrusive Load Monitoring (NILM) ecosystem for office ESG goals. |
| ⚡ **[11_ESP32交流電流偵測期末專案](./11_ESP32交流電流偵測期末專案)** | ESP32, SCT-013-000, Web Dashboard | **[Final Project]** High-precision non-invasive AC current monitoring system using ESP32 ADC milli-volt API, digital high-pass filter, and real-time dashboard visualization. |

---

## 🛠️ Key Skills Demonstrated

*   **IoT & Embedded Programming**: C++ (Arduino/ESP32/Raspberry Pi), Serial Communication, Analog/Digital Sensors (DHT11, SCT-013-000 AC Current Transformer).
*   **Data Analysis & Modeling**: Regression Modeling (Simple & Multiple Linear), CRISP-DM Process, Machine Learning (Scikit-Learn, SVM, MobileNetV2, TinyML concepts).
*   **Web Development & Dashboards**: Streamlit, HTML/CSS/Vanilla JS, REST API Integrations (Taiwan CWA API).
*   **Database Management**: SQLite3 integration for local structured sensor-log storage.

---

## 🚀 Getting Started

To explore or run any of the python-based web applications (Streamlit) locally:

1. **Clone this repository**:
   ```bash
   git clone https://github.com/andy19588/AIoT-Data-Intelligence-Projects-Portfolio.git
   cd AIoT-Data-Intelligence-Projects-Portfolio
   ```

2. **Navigate into the desired project folder** (e.g., `03_Streamlit虛擬感測器模擬器`):
   ```bash
   cd 03_Streamlit虛擬感測器模擬器
   ```

3. **Install dependencies** (if a `requirements.txt` is present):
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the application**:
   ```bash
   streamlit run dashboard.py
   # Or the corresponding entrypoint file (e.g., app.py, main.py)
   ```

---
*Created and maintained by [andy19588](https://github.com/andy19588).*
