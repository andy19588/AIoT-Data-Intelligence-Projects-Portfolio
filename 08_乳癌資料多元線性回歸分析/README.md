# HW3 - Linear Regression Analysis (CRISP-DM)

## 資料來源與研究脈絡

- **資料集名稱**：Breast Cancer Wisconsin (Diagnostic) Dataset
- **來源連結**：[Kaggle - Breast Cancer Wisconsin Data](https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data)
- **Kaggle 排名/表現**：此為經典開源資料集，常作為機器學習入門專案。本專案採線性回歸進行預測，目的為研究特徵相關性與迴歸區間，而非單純追求排名。
- **研究脈絡**：乳癌是全球女性最常見的癌症之一，早期診斷對於提高存活率至關重要。在臨床診斷中，腫瘤的面積 (`area_mean`) 是一個極為關鍵的惡性程度指標。本研究旨在探討能否透過其他從數位化醫學影像中提取的測量特徵（如細胞核的半徑、質地、周長、平滑度等），建立一個準確的線性回歸模型來預測腫瘤面積。這不僅有助於驗證特徵間的數學關係，更能透過預測區間的建構，評估輔助診斷系統的可靠性。
- **特徵數量**：選用 15 個特徵（原始資料集共 30 個數值特徵）
- **樣本數**：569 筆
- **目標變數**：`area_mean`（腫瘤平均面積，連續數值）

---

## CRISP-DM 流程說明

### 1. Business Understanding（商業理解）

**目標**：根據乳癌腫瘤的各項測量特徵，預測腫瘤面積 (`area_mean`)。

**背景**：在乳癌診斷過程中，腫瘤的面積是評估腫瘤大小的重要指標之一。透過其他較容易量測的特徵（如質地、光滑度、對稱性等）來預測腫瘤面積，有助於輔助臨床診斷與篩檢流程。

**預期效益**：
- 建立能準確預測腫瘤面積的回歸模型
- 找出對腫瘤面積影響最大的特徵
- 比較單一回歸與多元回歸的預測效能

---

### 2. Data Understanding（資料理解）

**資料概述**：
| 項目 | 說明 |
|------|------|
| 資料筆數 | 569 |
| 特徵數 | 30 個數值特徵 + 1 個類別特徵 (diagnosis) |
| 目標變數 | `area_mean` (連續數值) |
| 缺失值 | 無 |

**選用特徵（15 個）**：

| 類別 | 特徵名稱 |
|------|----------|
| Mean | `radius_mean`, `texture_mean`, `perimeter_mean`, `smoothness_mean`, `compactness_mean`, `concavity_mean`, `concave points_mean`, `symmetry_mean`, `fractal_dimension_mean` |
| SE | `radius_se`, `texture_se`, `perimeter_se`, `area_se`, `smoothness_se`, `compactness_se` |

**EDA 發現**：
- `area_mean` 呈右偏分布，範圍約 143 ~ 2501
- `radius_mean`、`perimeter_mean` 與 `area_mean` 高度相關（r > 0.95）
- 部分特徵間存在嚴重共線性

**生成圖表**：

#### 相關性熱力圖
![相關性熱力圖](output/01_correlation_heatmap.png)

#### 目標變數分布圖
![目標變數分布圖](output/02_target_distribution.png)

---

### 3. Data Preparation（資料準備）

**處理步驟**：
1. **移除無關欄位**：移除 `id`、`diagnosis`、`Unnamed: 32`
2. **缺失值處理**：資料無缺失值，無需處理
3. **特徵選擇**：
   - 使用與目標變數的 **Pearson 相關係數** 篩選相關性 > 0.1 的特徵
   - 使用 **VIF (Variance Inflation Factor)** 檢測多元共線性
   - 移除 `radius_mean`、`perimeter_mean`（與 `area_mean` 高度共線，VIF 極高）
4. **資料分割**：80% 訓練集 / 20% 測試集（`random_state=42`）

**生成圖表**：

#### 特徵選擇視覺化（相關性 + VIF）
![特徵選擇視覺化](output/03_feature_selection.png)

---

### 4. Modeling（建模）

建立兩種線性回歸模型：

#### Model 1: Simple Linear Regression（單一線性回歸）
- 使用與目標變數相關性最高的單一特徵
- 使用 `statsmodels.OLS` 建模，可取得完整統計量

#### Model 2: Multiple Linear Regression（多元線性回歸）
- 使用特徵選擇後的所有特徵
- 使用 `statsmodels.OLS` 建模

兩個模型都使用 `statsmodels` 進行建模，以便取得：
- 迴歸係數及其 p-value
- 95% 信賴區間 (Confidence Interval)
- 95% 預測區間 (Prediction Interval)

---

### 5. Evaluation（評估）

**評估指標**：

| 指標 | 說明 |
|------|------|
| R² | 決定係數，解釋變異比例 |
| Adjusted R² | 調整後 R²，考慮特徵數量 |
| RMSE | 均方根誤差 |
| MAE | 平均絕對誤差 |

**殘差分析**：
- Residuals vs Predicted — 檢查殘差是否隨機分布
- Residual Distribution — 檢查殘差是否近似常態
- Q-Q Plot — 常態性檢驗
- Actual vs Predicted — 檢查預測準確度

**生成圖表**：

#### 單一回歸預測圖（含信賴區間 + 預測區間）
![單一回歸預測圖](output/04_simple_lr_prediction.png)

#### 多元回歸預測圖（含信賴區間 + 預測區間）
![多元回歸預測圖](output/05_multiple_lr_prediction.png)

#### 殘差分析四合一圖
![殘差分析](output/06_residual_analysis.png)

#### 實際值 vs 預測值對比圖
![實際值 vs 預測值](output/07_actual_vs_predicted.png)

#### 特徵係數圖
![特徵係數圖](output/08_feature_coefficients.png)

---

### 6. Deployment（部署）

**結論**：
- 多元線性回歸模型的預測效能顯著優於單一線性回歸
- 透過特徵選擇移除高度共線性的特徵，有效降低模型複雜度
- 模型可用於輔助預測乳癌腫瘤面積，為臨床診斷提供參考

**使用方式**：
```bash
# 安裝依賴
pip install -r requirements.txt

# 執行分析
python main.py
```

**輸出結果**：所有圖表儲存於 `output/` 目錄中。

---

## AI 輔助開發與摘要 (GPT & NotebookLM)

### GPT 對話紀錄
在本次專案開發中，使用了 ChatGPT / Claude 作為輔助工具，對話內容涵蓋：
1. **問題定義與特徵選擇**：請 AI 協助從 Breast Cancer Dataset 的 30 個特徵中，挑選適合做迴歸分析的欄位與目標變數。
2. **統計方法實作**：詢問如何在 Python 中使用 `statsmodels` 實作具有「信賴區間 (Confidence Interval)」與「預測區間 (Prediction Interval)」的線性回歸。
3. **程式碼除錯與重構**：請 AI 協助修正 Matplotlib 繪圖時的維度不匹配問題，並將程式碼模組化。

### NotebookLM 摘要
*(以下為 NotebookLM 針對本專案程式碼與分析結果生成的摘要)*
> 本專案使用 Breast Cancer Wisconsin 資料集，基於 CRISP-DM 流程建立線性回歸模型以預測腫瘤面積 (`area_mean`)。分析過程中發現原始特徵間存在高度共線性，透過 Pearson 相關係數與 VIF (變異數膨脹因子) 的檢驗，成功篩選出較具代表性的特徵。比較「單一線性回歸」與「多元線性回歸」後，多元回歸模型展現了較低的均方根誤差 (RMSE) 與較高的解釋力 (Adjusted R²)。最終，本研究不僅產出了預測數值，還繪製了包含 95% 信賴區間與預測區間的可視化圖表，為臨床輔助決策提供了統計學上的信賴度參考。

---

## 專案結構

```
4112056002_HW3/
├── main.py              # 主程式（CRISP-DM 完整流程）
├── data.csv             # 資料集
├── requirements.txt     # Python 套件需求
├── README.md            # 報告說明文件
└── output/              # 輸出圖表目錄
    ├── 01_correlation_heatmap.png
    ├── 02_target_distribution.png
    ├── 03_feature_selection.png
    ├── 04_simple_lr_prediction.png
    ├── 05_multiple_lr_prediction.png
    ├── 06_residual_analysis.png
    ├── 07_actual_vs_predicted.png
    └── 08_feature_coefficients.png
```
