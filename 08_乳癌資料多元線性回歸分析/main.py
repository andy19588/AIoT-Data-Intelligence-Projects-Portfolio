"""
CRISP-DM Linear Regression Analysis
Dataset: Breast Cancer Wisconsin (Diagnostic)
Source: https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data
Target: area_mean (連續數值，適合回歸分析)
Features: 選取 15 個特徵進行分析
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm
from scipy import stats
import warnings
import os

warnings.filterwarnings('ignore')
plt.rcParams['font.size'] = 12
plt.rcParams['figure.dpi'] = 150

os.makedirs('output', exist_ok=True)

# ============================================================
# Step 1: Business Understanding
# ============================================================
print("=" * 60)
print("CRISP-DM Step 1: Business Understanding")
print("=" * 60)
print("""
目標：根據乳癌腫瘤的各項測量特徵，預測腫瘤面積 (area_mean)
背景：乳癌診斷中，腫瘤的面積是重要的評估指標之一。
      透過其他容易測量的特徵來預測腫瘤面積，有助於臨床診斷。
資料來源：Breast Cancer Wisconsin (Diagnostic) Dataset
連結：https://www.kaggle.com/datasets/uciml/breast-cancer-wisconsin-data
""")

# ============================================================
# Step 2: Data Understanding
# ============================================================
print("=" * 60)
print("CRISP-DM Step 2: Data Understanding")
print("=" * 60)

df = pd.read_csv('data.csv')

# 移除不需要的欄位
if 'Unnamed: 32' in df.columns:
    df.drop(columns=['Unnamed: 32'], inplace=True)

print(f"\n資料集大小: {df.shape}")
print(f"總欄位數: {df.shape[1]}")
print(f"\n欄位名稱:\n{df.columns.tolist()}")
print(f"\n資料類型:\n{df.dtypes}")
print(f"\n描述性統計:\n{df.describe().round(4)}")
print(f"\n缺失值:\n{df.isnull().sum()}")

# 選擇用於回歸的特徵 (15個 mean 和 se 特徵，排除 area_mean 作為 target)
selected_cols = [
    'radius_mean', 'texture_mean', 'perimeter_mean',
    'smoothness_mean', 'compactness_mean', 'concavity_mean',
    'concave points_mean', 'symmetry_mean', 'fractal_dimension_mean',
    'radius_se', 'texture_se', 'perimeter_se',
    'area_se', 'smoothness_se', 'compactness_se'
]
target_col = 'area_mean'

print(f"\n目標變數: {target_col}")
print(f"選用特徵數量: {len(selected_cols)}")
print(f"選用特徵: {selected_cols}")

# 相關性熱力圖
analysis_df = df[selected_cols + [target_col]]
fig, ax = plt.subplots(figsize=(14, 11))
corr_matrix = analysis_df.corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, annot=True, cmap='RdBu_r', center=0, fmt='.2f',
            ax=ax, mask=mask, square=True, linewidths=0.5)
plt.title('Feature Correlation Heatmap', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig('output/01_correlation_heatmap.png')
plt.close()
print("\n[已儲存] output/01_correlation_heatmap.png")

# 目標變數分布
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].hist(df[target_col], bins=40, edgecolor='black', alpha=0.7, color='steelblue')
axes[0].set_title(f'Distribution of {target_col}', fontsize=14, fontweight='bold')
axes[0].set_xlabel(target_col)
axes[0].set_ylabel('Frequency')
bp = axes[1].boxplot(df[target_col], patch_artist=True)
bp['boxes'][0].set_facecolor('steelblue')
axes[1].set_title(f'Boxplot of {target_col}', fontsize=14, fontweight='bold')
axes[1].set_ylabel(target_col)
plt.tight_layout()
plt.savefig('output/02_target_distribution.png')
plt.close()
print("[已儲存] output/02_target_distribution.png")

# ============================================================
# Step 3: Data Preparation
# ============================================================
print("\n" + "=" * 60)
print("CRISP-DM Step 3: Data Preparation")
print("=" * 60)

X = df[selected_cols].copy()
y = df[target_col].copy()

print(f"\n缺失值檢查: {X.isnull().sum().sum()} 個缺失值")
print(f"特徵矩陣大小: {X.shape}")
print(f"目標變數大小: {y.shape}")

# ============================================================
# Step 4: Feature Selection
# ============================================================
print("\n" + "=" * 60)
print("Feature Selection (特徵選擇)")
print("=" * 60)

# Method 1: 與目標變數的相關性
print("\n--- Method 1: Correlation with Target ---")
correlations = X.corrwith(y).abs().sort_values(ascending=False)
print(correlations.round(4))

# Method 2: VIF
print("\n--- Method 2: Variance Inflation Factor (VIF) ---")
X_vif = sm.add_constant(X)
vif_data = pd.DataFrame({
    'Feature': X.columns,
    'VIF': [variance_inflation_factor(X_vif.values, i+1) for i in range(X.shape[1])]
}).sort_values('VIF', ascending=False)
print(vif_data.to_string(index=False))

# 根據 VIF 和相關性選擇特徵
# 移除 VIF > 50 且與目標高度共線的特徵
high_vif = vif_data[vif_data['VIF'] > 50]['Feature'].tolist()
print(f"\nVIF > 50 的特徵 (可能共線性過高): {high_vif}")

# 保留相關性 > 0.1 的特徵，並移除嚴重共線性
corr_threshold = 0.1
corr_features = correlations[correlations > corr_threshold].index.tolist()

# 移除 radius_mean 和 perimeter_mean (與 area_mean 高度共線)
remove_features = ['radius_mean', 'perimeter_mean']
final_features = [f for f in corr_features if f not in remove_features]

print(f"\n最終選定特徵 ({len(final_features)}個): {final_features}")
X_selected = X[final_features]

# 重新計算 VIF
X_sel_vif = sm.add_constant(X_selected)
vif_final = pd.DataFrame({
    'Feature': X_selected.columns,
    'VIF': [variance_inflation_factor(X_sel_vif.values, i+1) for i in range(X_selected.shape[1])]
}).sort_values('VIF', ascending=False)
print(f"\n最終特徵 VIF:\n{vif_final.to_string(index=False)}")

# 特徵選擇視覺化
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
colors1 = ['coral' if f in remove_features else 'steelblue' for f in correlations.index]
correlations.plot(kind='barh', ax=axes[0], color=colors1)
axes[0].set_title('Feature Correlation with Target', fontsize=14, fontweight='bold')
axes[0].set_xlabel('|Correlation|')
axes[0].axvline(x=corr_threshold, color='red', linestyle='--', label=f'Threshold={corr_threshold}')
axes[0].legend()

vif_sorted = vif_data.sort_values('VIF', ascending=True)
colors2 = ['coral' if f in remove_features else 'steelblue' for f in vif_sorted['Feature']]
axes[1].barh(vif_sorted['Feature'], vif_sorted['VIF'], color=colors2)
axes[1].set_title('Variance Inflation Factor (VIF)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('VIF')
axes[1].axvline(x=50, color='red', linestyle='--', label='Threshold=50')
axes[1].legend()
plt.tight_layout()
plt.savefig('output/03_feature_selection.png')
plt.close()
print("\n[已儲存] output/03_feature_selection.png")

# Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X_selected, y, test_size=0.2, random_state=42
)
print(f"\n訓練集大小: {X_train.shape}")
print(f"測試集大小: {X_test.shape}")

# ============================================================
# Step 5: Modeling
# ============================================================
print("\n" + "=" * 60)
print("CRISP-DM Step 4: Modeling")
print("=" * 60)

# --- Model 1: Simple Linear Regression ---
print("\n--- Model 1: Simple Linear Regression (單一特徵) ---")
best_feature = correlations.drop(remove_features, errors='ignore').index[0]
print(f"使用特徵: {best_feature}")

X_train_simple = X_train[[best_feature]]
X_test_simple = X_test[[best_feature]]

model_simple = sm.OLS(y_train, sm.add_constant(X_train_simple)).fit()
print(model_simple.summary())

# --- Model 2: Multiple Linear Regression ---
print("\n--- Model 2: Multiple Linear Regression (多元回歸) ---")
model_multi = sm.OLS(y_train, sm.add_constant(X_train)).fit()
print(model_multi.summary())

# ============================================================
# Step 6: Evaluation
# ============================================================
print("\n" + "=" * 60)
print("CRISP-DM Step 5: Evaluation")
print("=" * 60)

def evaluate_model(model, X_test_data, y_test_data, model_name):
    X_tc = sm.add_constant(X_test_data)
    preds = model.predict(X_tc)
    mse = mean_squared_error(y_test_data, preds)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test_data, preds)
    r2 = r2_score(y_test_data, preds)
    n, p = len(y_test_data), X_test_data.shape[1]
    adj_r2 = 1 - (1 - r2) * (n - 1) / (n - p - 1)
    print(f"\n{model_name}:")
    print(f"  R²:          {r2:.4f}")
    print(f"  Adjusted R²: {adj_r2:.4f}")
    print(f"  MSE:         {mse:.4f}")
    print(f"  RMSE:        {rmse:.4f}")
    print(f"  MAE:         {mae:.4f}")
    return preds, r2, adj_r2, rmse, mae

pred_s, r2_s, adj_r2_s, rmse_s, mae_s = evaluate_model(
    model_simple, X_test_simple, y_test, "Simple Linear Regression"
)
pred_m, r2_m, adj_r2_m, rmse_m, mae_m = evaluate_model(
    model_multi, X_test, y_test, "Multiple Linear Regression"
)

# 模型比較表
comparison = pd.DataFrame({
    'Metric': ['R²', 'Adjusted R²', 'RMSE', 'MAE'],
    'Simple LR': [f'{r2_s:.4f}', f'{adj_r2_s:.4f}', f'{rmse_s:.4f}', f'{mae_s:.4f}'],
    'Multiple LR': [f'{r2_m:.4f}', f'{adj_r2_m:.4f}', f'{rmse_m:.4f}', f'{mae_m:.4f}']
})
print(f"\n模型比較:\n{comparison.to_string(index=False)}")

# ============================================================
# 預測圖 + 信賴區間 / 預測區間
# ============================================================

# --- Plot 1: Simple LR 預測圖 ---
X_tc_s = sm.add_constant(X_test_simple)
pred_obj_s = model_simple.get_prediction(X_tc_s)
pred_summ_s = pred_obj_s.summary_frame(alpha=0.05)

sort_idx = X_test_simple[best_feature].values.argsort()
x_sorted = X_test_simple[best_feature].values[sort_idx]
y_sorted = y_test.values[sort_idx]
pred_sorted = pred_summ_s['mean'].values[sort_idx]
ci_lo = pred_summ_s['mean_ci_lower'].values[sort_idx]
ci_hi = pred_summ_s['mean_ci_upper'].values[sort_idx]
pi_lo = pred_summ_s['obs_ci_lower'].values[sort_idx]
pi_hi = pred_summ_s['obs_ci_upper'].values[sort_idx]

fig, ax = plt.subplots(figsize=(12, 7))
ax.scatter(x_sorted, y_sorted, alpha=0.4, s=20, color='gray', label='Actual', zorder=3)
ax.plot(x_sorted, pred_sorted, color='#2196F3', linewidth=2, label='Prediction', zorder=4)
ax.fill_between(x_sorted, ci_lo, ci_hi, alpha=0.35, color='#2196F3', label='95% Confidence Interval')
ax.fill_between(x_sorted, pi_lo, pi_hi, alpha=0.12, color='#F44336', label='95% Prediction Interval')
ax.set_xlabel(best_feature, fontsize=13)
ax.set_ylabel('area_mean', fontsize=13)
ax.set_title(f'Simple Linear Regression: Prediction with Intervals\n(Feature: {best_feature})',
             fontsize=14, fontweight='bold')
ax.legend(fontsize=11, loc='upper left')
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/04_simple_lr_prediction.png')
plt.close()
print("\n[已儲存] output/04_simple_lr_prediction.png")

# --- Plot 2: Multiple LR 預測圖 ---
X_tc_m = sm.add_constant(X_test)
pred_obj_m = model_multi.get_prediction(X_tc_m)
pred_summ_m = pred_obj_m.summary_frame(alpha=0.05)

sort_idx_m = y_test.values.argsort()
y_sorted_m = y_test.values[sort_idx_m]
pred_sorted_m = pred_summ_m['mean'].values[sort_idx_m]
ci_lo_m = pred_summ_m['mean_ci_lower'].values[sort_idx_m]
ci_hi_m = pred_summ_m['mean_ci_upper'].values[sort_idx_m]
pi_lo_m = pred_summ_m['obs_ci_lower'].values[sort_idx_m]
pi_hi_m = pred_summ_m['obs_ci_upper'].values[sort_idx_m]

x_axis = np.arange(len(y_sorted_m))
fig, ax = plt.subplots(figsize=(14, 7))
ax.scatter(x_axis, y_sorted_m, alpha=0.4, s=15, color='gray', label='Actual', zorder=3)
ax.plot(x_axis, pred_sorted_m, color='#2196F3', linewidth=1.2, label='Prediction', zorder=4)
ax.fill_between(x_axis, ci_lo_m, ci_hi_m, alpha=0.35, color='#2196F3', label='95% Confidence Interval')
ax.fill_between(x_axis, pi_lo_m, pi_hi_m, alpha=0.12, color='#F44336', label='95% Prediction Interval')
ax.set_xlabel('Sample Index (sorted by actual value)', fontsize=13)
ax.set_ylabel('area_mean', fontsize=13)
ax.set_title('Multiple Linear Regression: Prediction with Intervals', fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/05_multiple_lr_prediction.png')
plt.close()
print("[已儲存] output/05_multiple_lr_prediction.png")

# --- Plot 3: 殘差分析 (Multiple LR) ---
residuals = y_test.values - pred_summ_m['mean'].values

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

axes[0, 0].scatter(pred_summ_m['mean'].values, residuals, alpha=0.4, s=15, color='steelblue')
axes[0, 0].axhline(y=0, color='red', linestyle='--', linewidth=1.5)
axes[0, 0].set_xlabel('Predicted Values')
axes[0, 0].set_ylabel('Residuals')
axes[0, 0].set_title('Residuals vs Predicted')
axes[0, 0].grid(alpha=0.3)

axes[0, 1].hist(residuals, bins=30, edgecolor='black', alpha=0.7, color='steelblue')
axes[0, 1].set_xlabel('Residuals')
axes[0, 1].set_ylabel('Frequency')
axes[0, 1].set_title('Residual Distribution')
axes[0, 1].grid(alpha=0.3)

stats.probplot(residuals, dist="norm", plot=axes[1, 0])
axes[1, 0].set_title('Q-Q Plot of Residuals')
axes[1, 0].grid(alpha=0.3)

axes[1, 1].scatter(y_test, pred_summ_m['mean'].values, alpha=0.4, s=15, color='steelblue')
min_v, max_v = y_test.min(), y_test.max()
axes[1, 1].plot([min_v, max_v], [min_v, max_v], 'r--', linewidth=2)
axes[1, 1].set_xlabel('Actual Values')
axes[1, 1].set_ylabel('Predicted Values')
axes[1, 1].set_title('Actual vs Predicted')
axes[1, 1].grid(alpha=0.3)

plt.suptitle('Multiple Linear Regression - Residual Analysis', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('output/06_residual_analysis.png', bbox_inches='tight')
plt.close()
print("[已儲存] output/06_residual_analysis.png")

# --- Plot 4: Actual vs Predicted 對比圖 ---
np.random.seed(42)
n_sample = min(80, len(y_test))
idx = np.random.choice(len(y_test), n_sample, replace=False)
idx_sorted = np.argsort(y_test.values[idx])

fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(range(n_sample), y_test.values[idx][idx_sorted], 'o-',
        markersize=5, label='Actual', color='steelblue', linewidth=1.2)
ax.plot(range(n_sample), pred_summ_m['mean'].values[idx][idx_sorted],
        's-', markersize=5, label='Predicted', color='coral', linewidth=1.2)
ax.fill_between(range(n_sample),
                pred_summ_m['obs_ci_lower'].values[idx][idx_sorted],
                pred_summ_m['obs_ci_upper'].values[idx][idx_sorted],
                alpha=0.15, color='red', label='95% Prediction Interval')
ax.set_xlabel('Sample Index', fontsize=13)
ax.set_ylabel('area_mean', fontsize=13)
ax.set_title(f'Actual vs Predicted ({n_sample} Random Samples with Prediction Interval)',
             fontsize=14, fontweight='bold')
ax.legend(fontsize=11)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('output/07_actual_vs_predicted.png')
plt.close()
print("[已儲存] output/07_actual_vs_predicted.png")

# --- Plot 5: 特徵係數圖 ---
coefs = model_multi.params.drop('const')
fig, ax = plt.subplots(figsize=(10, 6))
colors = ['#F44336' if c < 0 else '#2196F3' for c in coefs.values]
coefs.plot(kind='barh', ax=ax, color=colors)
ax.set_title('Multiple LR - Feature Coefficients', fontsize=14, fontweight='bold')
ax.set_xlabel('Coefficient Value')
ax.axvline(x=0, color='black', linewidth=0.8)
ax.grid(alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig('output/08_feature_coefficients.png')
plt.close()
print("[已儲存] output/08_feature_coefficients.png")

print("\n" + "=" * 60)
print("所有分析完成！圖表已儲存至 output/ 目錄")
print("=" * 60)
