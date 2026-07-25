"""
=============================================================================
 MDSA PROJECT - Part 2: CO5 & CO6
 Run after mdsa_project.py
=============================================================================
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings, os

warnings.filterwarnings('ignore')
sns.set_style("whitegrid")
plt.rcParams.update({'figure.figsize': (10, 6), 'font.size': 12})

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_fig(name):
    plt.savefig(os.path.join(OUTPUT_DIR, name), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  [Saved] {name}")

# Load and encode data
df = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'insurance.csv'))
df_encoded = df.copy()
df_encoded['sex'] = df_encoded['sex'].map({'male': 1, 'female': 0})
df_encoded['smoker'] = df_encoded['smoker'].map({'yes': 1, 'no': 0})
df_encoded['region'] = df_encoded['region'].astype('category').cat.codes

# =============================================================================
# CO5: CORRELATION AND REGRESSION ANALYSIS
# =============================================================================
print("=" * 70)
print(" CO5: CORRELATION AND REGRESSION ANALYSIS")
print("=" * 70)

# Covariance matrix
num_cols = ['age', 'bmi', 'children', 'smoker', 'charges']
cov_matrix = df_encoded[num_cols].cov()
print("\n─── Covariance Matrix ───")
print(cov_matrix.round(2).to_string())

# Correlation matrix
corr_matrix = df_encoded[num_cols].corr()
print("\n─── Correlation Matrix ───")
print(corr_matrix.round(4).to_string())

# Interpretation
print("\n─── Correlation Interpretation ───")
for col in ['age', 'bmi', 'children', 'smoker']:
    r = corr_matrix.loc[col, 'charges']
    strength = 'Strong' if abs(r) > 0.5 else 'Moderate' if abs(r) > 0.3 else 'Weak'
    direction = 'positive' if r > 0 else 'negative'
    print(f"  {col:>10s} vs charges: r = {r:+.4f} → {strength} {direction} correlation")

# Correlation heatmap
plt.figure(figsize=(8, 6))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdBu_r', center=0,
            square=True, linewidths=1, cbar_kws={'shrink': 0.8})
plt.title('CO5: Correlation Heatmap', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co5_correlation_heatmap.png')

# Simple Linear Regression: Age vs Charges
X_simple = df_encoded[['age']].values
y = df_encoded['charges'].values

lr_simple = LinearRegression()
lr_simple.fit(X_simple, y)
y_pred_simple = lr_simple.predict(X_simple)

slope = lr_simple.coef_[0]
intercept = lr_simple.intercept_
r_squared = r2_score(y, y_pred_simple)

print(f"\n─── Simple Linear Regression: Age vs Charges ───")
print(f"  Regression Equation: Charges = {slope:.2f} × Age + {intercept:.2f}")
print(f"  Slope (β₁)    : {slope:.4f}")
print(f"  Intercept (β₀): {intercept:.4f}")
print(f"  R² Score       : {r_squared:.4f}")
print(f"  → For every 1-year increase in age, charges increase by ${slope:.2f}")

# Residual analysis
residuals = y - y_pred_simple
print(f"\n─── Residual Analysis ───")
print(f"  Mean of residuals   : {residuals.mean():.4f} (should be ≈ 0)")
print(f"  Std of residuals    : {residuals.std():.2f}")
print(f"  Min residual        : {residuals.min():.2f}")
print(f"  Max residual        : {residuals.max():.2f}")

# Shapiro-Wilk test on residuals (sample)
sample_resid = np.random.choice(residuals, size=min(500, len(residuals)), replace=False)
sw_stat, sw_p = stats.shapiro(sample_resid)
print(f"  Shapiro-Wilk test   : W={sw_stat:.4f}, p={sw_p:.4e}")
print(f"  → Residuals are {'normally distributed' if sw_p > 0.05 else 'NOT normally distributed'}")

# Regression & Residual plots
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].scatter(df_encoded['age'], y, alpha=0.4, color='#3498db', s=20)
axes[0].plot(df_encoded['age'].sort_values(), lr_simple.predict(df_encoded[['age']].sort_values(by='age')), 
             color='red', lw=2, label=f'y = {slope:.1f}x + {intercept:.1f}')
axes[0].set_title('Simple Linear Regression: Age vs Charges', fontweight='bold')
axes[0].set_xlabel('Age')
axes[0].set_ylabel('Charges ($)')
axes[0].legend()

axes[1].scatter(y_pred_simple, residuals, alpha=0.4, color='#e74c3c', s=20)
axes[1].axhline(0, color='black', linestyle='--', lw=1)
axes[1].set_title('Residual Plot', fontweight='bold')
axes[1].set_xlabel('Predicted Charges ($)')
axes[1].set_ylabel('Residuals ($)')
plt.suptitle('CO5: Regression Analysis', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co5_regression.png')

# =============================================================================
# CO6: EVALUATION, VISUALIZATION, AND DECISION MAKING
# =============================================================================
print("\n" + "=" * 70)
print(" CO6: EVALUATION, VISUALIZATION, AND DECISION MAKING")
print("=" * 70)

# Prepare features for multiple regression
features = ['age', 'sex', 'bmi', 'children', 'smoker', 'region']
X = df_encoded[features].values
y = df_encoded['charges'].values

# Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\n─── Train-Test Split ───")
print(f"  Training set : {X_train.shape[0]} samples ({X_train.shape[0]/len(X)*100:.0f}%)")
print(f"  Testing set  : {X_test.shape[0]} samples ({X_test.shape[0]/len(X)*100:.0f}%)")

# Train Linear Regression model
model = LinearRegression()
model.fit(X_train, y_train)
y_train_pred = model.predict(X_train)
y_test_pred = model.predict(X_test)

# Evaluation metrics
mse_train = mean_squared_error(y_train, y_train_pred)
mse_test = mean_squared_error(y_test, y_test_pred)
rmse_test = np.sqrt(mse_test)
mae_test = mean_absolute_error(y_test, y_test_pred)
r2_train = r2_score(y_train, y_train_pred)
r2_test = r2_score(y_test, y_test_pred)

print(f"\n─── Model Evaluation Metrics ───")
print(f"  {'Metric':<25s} {'Training':>12s} {'Testing':>12s}")
print(f"  {'─'*25} {'─'*12} {'─'*12}")
print(f"  {'MSE':<25s} {mse_train:>12,.2f} {mse_test:>12,.2f}")
print(f"  {'RMSE':<25s} {np.sqrt(mse_train):>12,.2f} {rmse_test:>12,.2f}")
print(f"  {'MAE':<25s} {mean_absolute_error(y_train, y_train_pred):>12,.2f} {mae_test:>12,.2f}")
print(f"  {'R² Score':<25s} {r2_train:>12.4f} {r2_test:>12.4f}")

# Feature importance
print(f"\n─── Regression Coefficients (Feature Importance) ───")
coef_df = pd.DataFrame({'Feature': features, 'Coefficient': model.coef_})
coef_df = coef_df.sort_values('Coefficient', key=abs, ascending=False)
for _, row in coef_df.iterrows():
    print(f"  {row['Feature']:>10s}: {row['Coefficient']:>12,.2f}")
print(f"  {'Intercept':>10s}: {model.intercept_:>12,.2f}")

# Multiple regression equation
eq_parts = [f"{model.intercept_:.2f}"]
for feat, coef in zip(features, model.coef_):
    sign = '+' if coef >= 0 else '-'
    eq_parts.append(f" {sign} {abs(coef):.2f}×{feat}")
print(f"\n  Equation: Charges = {''.join(eq_parts)}")

# ─── VISUALIZATIONS ─────────────────────────────────────────────────────────

# 1. Histogram of charges
fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(df['charges'], bins=40, color='#3498db', edgecolor='white', alpha=0.85)
ax.axvline(df['charges'].mean(), color='red', linestyle='--', lw=2, label=f'Mean: ${df["charges"].mean():,.0f}')
ax.axvline(df['charges'].median(), color='green', linestyle='--', lw=2, label=f'Median: ${df["charges"].median():,.0f}')
ax.set_title('Distribution of Insurance Charges', fontsize=14, fontweight='bold')
ax.set_xlabel('Charges ($)')
ax.set_ylabel('Frequency')
ax.legend()
plt.tight_layout()
save_fig('co6_histogram_charges.png')

# 2. Scatter plot: BMI vs Charges (colored by smoker)
fig, ax = plt.subplots(figsize=(10, 6))
colors = df['smoker'].map({'yes': '#e74c3c', 'no': '#2ecc71'})
ax.scatter(df['bmi'], df['charges'], c=colors, alpha=0.5, s=30, edgecolors='white', linewidths=0.5)
ax.set_title('BMI vs Insurance Charges', fontsize=14, fontweight='bold')
ax.set_xlabel('BMI')
ax.set_ylabel('Charges ($)')
import matplotlib.patches as mpatches
legend_elements = [mpatches.Patch(color='#e74c3c', label='Smoker'),
                   mpatches.Patch(color='#2ecc71', label='Non-Smoker')]
ax.legend(handles=legend_elements)
plt.tight_layout()
save_fig('co6_bmi_vs_charges.png')

# 3. Age vs Charges
fig, ax = plt.subplots(figsize=(10, 6))
ax.scatter(df['age'], df['charges'], c=colors, alpha=0.5, s=30, edgecolors='white', linewidths=0.5)
ax.set_title('Age vs Insurance Charges', fontsize=14, fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Charges ($)')
ax.legend(handles=legend_elements)
plt.tight_layout()
save_fig('co6_age_vs_charges.png')

# 4. Actual vs Predicted
fig, ax = plt.subplots(figsize=(8, 8))
ax.scatter(y_test, y_test_pred, alpha=0.5, color='#9b59b6', s=30, edgecolors='white')
lims = [0, max(y_test.max(), y_test_pred.max()) + 5000]
ax.plot(lims, lims, 'r--', lw=2, label='Perfect Prediction')
ax.set_title(f'Actual vs Predicted Charges (R²={r2_test:.4f})', fontsize=14, fontweight='bold')
ax.set_xlabel('Actual Charges ($)')
ax.set_ylabel('Predicted Charges ($)')
ax.legend()
ax.set_xlim(lims)
ax.set_ylim(lims)
plt.tight_layout()
save_fig('co6_actual_vs_predicted.png')

# 5. Smoker vs Non-Smoker comparison
fig, ax = plt.subplots(figsize=(8, 6))
sns.boxplot(x='smoker', y='charges', data=df, palette=['#2ecc71', '#e74c3c'], ax=ax)
ax.set_title('Insurance Charges: Smokers vs Non-Smokers', fontsize=14, fontweight='bold')
ax.set_xlabel('Smoker Status')
ax.set_ylabel('Charges ($)')
plt.tight_layout()
save_fig('co6_smoker_comparison.png')

# ─── BUSINESS INSIGHTS ──────────────────────────────────────────────────────
smoker_charges = df[df['smoker'] == 'yes']['charges']
nonsmoker_charges = df[df['smoker'] == 'no']['charges']
slope = model.coef_[features.index('age')]

print(f"\n─── Business Insights and Recommendations ───")
print(f"""
  1. SMOKING is the strongest predictor of insurance charges.
     Smokers pay an average of ${smoker_charges.mean():,.2f} vs ${nonsmoker_charges.mean():,.2f}
     for non-smokers — a {smoker_charges.mean()/nonsmoker_charges.mean():.1f}x difference.

  2. AGE has a strong positive correlation with charges.
     Each additional year of age increases charges by ~${slope:.2f}.

  3. BMI shows moderate correlation; higher BMI → higher charges,
     especially for smokers (interaction effect visible in scatter plots).

  4. The linear regression model achieves R² = {r2_test:.4f}, explaining
     {r2_test*100:.1f}% of variance in charges.

  RECOMMENDATIONS FOR INSURANCE COMPANIES:
  ─────────────────────────────────────────
  • Implement tiered pricing based on smoking status (primary risk factor)
  • Age-adjusted premiums with annual escalation factor
  • Offer wellness programs and BMI reduction incentives for discounts
  • Consider interaction effects (e.g., smoker + high BMI = extreme risk)
  • Use predictive models to set personalized premiums
""")

# Future Scope
print(f"─── Future Scope ───")
print(f"""
  1. Apply advanced models (Random Forest, XGBoost, Neural Networks)
  2. Feature engineering (BMI categories, age groups, interaction terms)
  3. Explore non-linear relationships using polynomial regression
  4. Incorporate additional features (medical history, exercise habits)
  5. Perform cluster analysis to identify customer segments
  6. Build a real-time premium prediction web application
""")


print("\n" + "=" * 70)
print(" ✅ ALL CO MODULES (CO1-CO6) COMPLETED SUCCESSFULLY!")
print(f" 📊 All plots saved to: {OUTPUT_DIR}")
print("=" * 70)
