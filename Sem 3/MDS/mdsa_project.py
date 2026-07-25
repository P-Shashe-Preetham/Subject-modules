"""
=============================================================================
 MDSA PROJECT: Insurance Claim Analysis
 Subject: Mathematics for Data Science and Analytics (MDSA)
 Objective: Analyze insurance charges & identify risk factors
 Dataset: Kaggle Insurance Dataset (insurance.csv)
=============================================================================
"""

# ─── IMPORTS ────────────────────────────────────────────────────────────────
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import norm, binom, bernoulli, ttest_ind, ttest_1samp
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

# =============================================================================
# CO1: DATA UNDERSTANDING AND PREPROCESSING
# =============================================================================
print("=" * 70)
print(" CO1: DATA UNDERSTANDING AND PREPROCESSING")
print("=" * 70)

# Load the dataset
df = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'insurance.csv'))
print("\n✅ Dataset loaded successfully!")
print(f"\n📐 Shape of dataset: {df.shape}")
print(f"   → {df.shape[0]} rows and {df.shape[1]} columns\n")

# First 5 rows
print("─── First 5 Rows ───")
print(df.head().to_string())

# Dataset info
print("\n─── Dataset Info ───")
print(df.dtypes.to_string())

# Data types summary
print("\n─── Data Types Summary ───")
print(df.dtypes.value_counts().to_string())

# Missing values
print("\n─── Missing Values ───")
missing = df.isnull().sum()
print(missing.to_string())
print(f"\nTotal missing values: {missing.sum()}")

# Duplicate records
duplicates = df.duplicated().sum()
print(f"\n─── Duplicate Records: {duplicates} ───")
if duplicates > 0:
    df = df.drop_duplicates()
    print(f"   → Removed duplicates. New shape: {df.shape}")

# Statistical summary
print("\n─── Statistical Summary ───")
print(df.describe().round(2).to_string())

# Outlier detection using IQR method
print("\n─── Outlier Detection (IQR Method) ───")
numeric_cols = df.select_dtypes(include=[np.number]).columns
for col in numeric_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    outliers = df[(df[col] < lower) | (df[col] > upper)].shape[0]
    print(f"  {col:>10s}: {outliers} outliers  (Range: [{lower:.2f}, {upper:.2f}])")

# Boxplot for outlier visualization
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
for i, col in enumerate(['age', 'bmi', 'charges']):
    sns.boxplot(y=df[col], ax=axes[i], color=['#3498db', '#2ecc71', '#e74c3c'][i])
    axes[i].set_title(f'Boxplot of {col.title()}', fontweight='bold')
plt.suptitle('CO1: Outlier Detection via Boxplots', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co1_boxplots.png')

# Encode categorical variables for later use
df_encoded = df.copy()
df_encoded['sex'] = df_encoded['sex'].map({'male': 1, 'female': 0})
df_encoded['smoker'] = df_encoded['smoker'].map({'yes': 1, 'no': 0})
df_encoded['region'] = df_encoded['region'].astype('category').cat.codes

# Dataset description table
print("\n─── Dataset Description Table ───")
desc_table = pd.DataFrame({
    'Column': df.columns,
    'Data Type': df.dtypes.values,
    'Non-Null': df.notnull().sum().values,
    'Unique': df.nunique().values,
    'Description': [
        'Age of primary beneficiary',
        'Gender (male/female)',
        'Body Mass Index',
        'Number of dependents',
        'Smoking status (yes/no)',
        'Residential area (4 regions)',
        'Medical insurance cost (USD)'
    ]
})
print(desc_table.to_string(index=False))

# =============================================================================
# CO2: DESCRIPTIVE STATISTICS
# =============================================================================
print("\n" + "=" * 70)
print(" CO2: DESCRIPTIVE STATISTICS")
print("=" * 70)

charges = df['charges']

mean_val = charges.mean()
median_val = charges.median()
mode_val = charges.mode()[0]
range_val = charges.max() - charges.min()
variance_val = charges.var()
std_val = charges.std()
q1 = charges.quantile(0.25)
q2 = charges.quantile(0.50)
q3 = charges.quantile(0.75)
iqr_val = q3 - q1
p10 = charges.quantile(0.10)
p90 = charges.quantile(0.90)
skew_val = charges.skew()
kurt_val = charges.kurtosis()

print(f"\n─── Descriptive Statistics for Insurance Charges ───")
print(f"  Mean               : ${mean_val:,.2f}")
print(f"  Median             : ${median_val:,.2f}")
print(f"  Mode               : ${mode_val:,.2f}")
print(f"  Range              : ${range_val:,.2f}")
print(f"  Variance           : ${variance_val:,.2f}")
print(f"  Standard Deviation : ${std_val:,.2f}")
print(f"  Q1 (25th %)        : ${q1:,.2f}")
print(f"  Q2 (50th %)        : ${q2:,.2f}")
print(f"  Q3 (75th %)        : ${q3:,.2f}")
print(f"  IQR                : ${iqr_val:,.2f}")
print(f"  10th Percentile    : ${p10:,.2f}")
print(f"  90th Percentile    : ${p90:,.2f}")
print(f"  Skewness           : {skew_val:.4f}")
print(f"  Kurtosis           : {kurt_val:.4f}")

print(f"\n─── Interpretation ───")
print(f"  • Mean (${mean_val:,.2f}) > Median (${median_val:,.2f}) → Right-skewed distribution")
print(f"  • Skewness = {skew_val:.2f} confirms positive skew (high-cost outliers)")
print(f"  • High Std Dev (${std_val:,.2f}) → large variability in charges")
print(f"  • IQR = ${iqr_val:,.2f} → middle 50% of data spans this range")

# Visualization: Histogram + KDE
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].hist(charges, bins=40, color='#3498db', edgecolor='white', alpha=0.8)
axes[0].axvline(mean_val, color='red', linestyle='--', label=f'Mean: ${mean_val:,.0f}')
axes[0].axvline(median_val, color='green', linestyle='--', label=f'Median: ${median_val:,.0f}')
axes[0].set_title('Distribution of Insurance Charges', fontweight='bold')
axes[0].set_xlabel('Charges ($)')
axes[0].set_ylabel('Frequency')
axes[0].legend()

sns.boxplot(x=charges, ax=axes[1], color='#2ecc71')
axes[1].set_title('Boxplot of Insurance Charges', fontweight='bold')
axes[1].set_xlabel('Charges ($)')
plt.suptitle('CO2: Descriptive Statistics Visualization', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co2_descriptive_stats.png')

# =============================================================================
# CO3: PROBABILITY AND DISTRIBUTIONS
# =============================================================================
print("\n" + "=" * 70)
print(" CO3: PROBABILITY AND DISTRIBUTIONS")
print("=" * 70)

n_total = len(df)
threshold = df['charges'].quantile(0.75)
high_charge = df[df['charges'] > threshold]
smokers = df[df['smoker'] == 'yes']
non_smokers = df[df['smoker'] == 'no']

# Basic probabilities
p_high = len(high_charge) / n_total
p_smoker = len(smokers) / n_total
p_non_smoker = len(non_smokers) / n_total

print(f"\n─── Event Definitions ───")
print(f"  High charge threshold (Q3): ${threshold:,.2f}")
print(f"  Total records: {n_total}")

print(f"\n─── Basic Probabilities ───")
print(f"  P(High Charge)  = {len(high_charge)}/{n_total} = {p_high:.4f}")
print(f"  P(Smoker)        = {len(smokers)}/{n_total} = {p_smoker:.4f}")
print(f"  P(Non-Smoker)    = {len(non_smokers)}/{n_total} = {p_non_smoker:.4f}")

# Conditional probability
high_and_smoker = df[(df['charges'] > threshold) & (df['smoker'] == 'yes')]
p_high_given_smoker = len(high_and_smoker) / len(smokers)
p_smoker_given_high = len(high_and_smoker) / len(high_charge)

print(f"\n─── Conditional Probabilities ───")
print(f"  P(High Charge | Smoker)     = {len(high_and_smoker)}/{len(smokers)} = {p_high_given_smoker:.4f}")
print(f"  P(Smoker | High Charge)     = {len(high_and_smoker)}/{len(high_charge)} = {p_smoker_given_high:.4f}")

# Bayes' Theorem verification
p_high_smoker = len(high_and_smoker) / n_total
p_smoker_bayes = (p_high_given_smoker * p_smoker) / p_high
print(f"\n─── Bayes' Theorem ───")
print(f"  P(Smoker | High) = P(High|Smoker) × P(Smoker) / P(High)")
print(f"                   = ({p_high_given_smoker:.4f} × {p_smoker:.4f}) / {p_high:.4f}")
print(f"                   = {p_smoker_bayes:.4f}")
print(f"  (Verification: direct calc = {p_smoker_given_high:.4f})")

# Bernoulli distribution (smoker as binary trial)
p_s = p_smoker
print(f"\n─── Bernoulli Distribution (Smoker = 1, Non-smoker = 0) ───")
print(f"  P(X=1) = {p_s:.4f}")
print(f"  P(X=0) = {1 - p_s:.4f}")
print(f"  Mean   = {p_s:.4f}")
print(f"  Var    = {p_s * (1 - p_s):.4f}")

# Binomial distribution
n_trials = 10
print(f"\n─── Binomial Distribution (n={n_trials}, p={p_s:.4f}) ───")
print(f"  Expected smokers in {n_trials} people: {n_trials * p_s:.2f}")
for k in range(0, n_trials + 1):
    prob = binom.pmf(k, n_trials, p_s)
    if prob > 0.01:
        print(f"  P(X={k:2d}) = {prob:.4f}  {'█' * int(prob * 50)}")

# Normal distribution analysis
mu, sigma = charges.mean(), charges.std()
print(f"\n─── Normal Distribution Analysis of Charges ───")
print(f"  μ = ${mu:,.2f},  σ = ${sigma:,.2f}")
print(f"  P(Charges < $10,000) = {norm.cdf(10000, mu, sigma):.4f}")
print(f"  P(Charges < $20,000) = {norm.cdf(20000, mu, sigma):.4f}")
print(f"  P(Charges > $30,000) = {1 - norm.cdf(30000, mu, sigma):.4f}")
print(f"  P($5,000 < Charges < $15,000) = {norm.cdf(15000, mu, sigma) - norm.cdf(5000, mu, sigma):.4f}")

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
x = np.linspace(mu - 4*sigma, mu + 4*sigma, 300)
axes[0].hist(charges, bins=40, density=True, alpha=0.6, color='#3498db', edgecolor='white')
axes[0].plot(x, norm.pdf(x, mu, sigma), 'r-', lw=2, label='Normal Curve')
axes[0].set_title('Charges Distribution vs Normal Curve', fontweight='bold')
axes[0].set_xlabel('Charges ($)')
axes[0].legend()

k_vals = range(0, n_trials + 1)
binom_probs = [binom.pmf(k, n_trials, p_s) for k in k_vals]
axes[1].bar(k_vals, binom_probs, color='#e74c3c', edgecolor='white', alpha=0.8)
axes[1].set_title(f'Binomial Distribution (n={n_trials}, p={p_s:.2f})', fontweight='bold')
axes[1].set_xlabel('Number of Smokers')
axes[1].set_ylabel('Probability')
plt.suptitle('CO3: Probability and Distributions', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co3_distributions.png')

# =============================================================================
# CO4: STATISTICAL INFERENCE
# =============================================================================
print("\n" + "=" * 70)
print(" CO4: STATISTICAL INFERENCE")
print("=" * 70)

# Sampling distribution
np.random.seed(42)
sample_means = [df['charges'].sample(50, replace=True).mean() for _ in range(1000)]
sample_means = np.array(sample_means)

print(f"\n─── Sampling Distribution (1000 samples, n=50 each) ───")
print(f"  Mean of sample means  : ${sample_means.mean():,.2f}")
print(f"  Std of sample means   : ${sample_means.std():,.2f}")
print(f"  Population mean       : ${mu:,.2f}")
print(f"  Std Error (σ/√n)      : ${sigma / np.sqrt(50):,.2f}")

# 95% Confidence Interval
n_sample = len(df)
se = sigma / np.sqrt(n_sample)
z_critical = 1.96
ci_lower = mu - z_critical * se
ci_upper = mu + z_critical * se

print(f"\n─── 95% Confidence Interval for Mean Charges ───")
print(f"  Sample size (n)    : {n_sample}")
print(f"  Standard Error     : ${se:,.2f}")
print(f"  Z-critical (95%)   : {z_critical}")
print(f"  CI: [${ci_lower:,.2f}, ${ci_upper:,.2f}]")
print(f"  → We are 95% confident the true mean charge lies in this interval")

# Hypothesis Testing: t-test (Smokers vs Non-Smokers)
smoker_charges = df[df['smoker'] == 'yes']['charges']
nonsmoker_charges = df[df['smoker'] == 'no']['charges']
t_stat, p_value = ttest_ind(smoker_charges, nonsmoker_charges)

print(f"\n─── Hypothesis Testing: Two-Sample t-Test ───")
print(f"  H₀: μ_smoker = μ_non-smoker (no difference)")
print(f"  H₁: μ_smoker ≠ μ_non-smoker (significant difference)")
print(f"  Smoker mean    : ${smoker_charges.mean():,.2f}")
print(f"  Non-smoker mean: ${nonsmoker_charges.mean():,.2f}")
print(f"  t-statistic    : {t_stat:.4f}")
print(f"  p-value        : {p_value:.2e}")
print(f"  Decision       : {'Reject H₀' if p_value < 0.05 else 'Fail to reject H₀'} (α=0.05)")
print(f"  → Smokers have significantly {'higher' if t_stat > 0 else 'lower'} charges")

# One-sample t-test
t_stat2, p_val2 = ttest_1samp(df['charges'], 12000)
print(f"\n─── One-Sample t-Test (μ₀ = $12,000) ───")
print(f"  t-statistic: {t_stat2:.4f}")
print(f"  p-value    : {p_val2:.4e}")
print(f"  Decision   : {'Reject H₀' if p_val2 < 0.05 else 'Fail to reject H₀'}")

# Error types
print(f"\n─── Type I Error, Type II Error, Power of Test ───")
print(f"  Type I Error (α)  : Rejecting H₀ when it is actually true")
print(f"    → Significance level α = 0.05 (5% chance of false positive)")
print(f"  Type II Error (β) : Failing to reject H₀ when it is actually false")
print(f"    → Depends on effect size and sample size")
print(f"  Power of Test     : 1 - β = probability of correctly rejecting false H₀")
print(f"    → With large sample (n={n_sample}) and large effect, power is high")

# Visualization
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].hist(sample_means, bins=30, density=True, alpha=0.7, color='#9b59b6', edgecolor='white')
axes[0].axvline(mu, color='red', linestyle='--', lw=2, label=f'Pop. Mean: ${mu:,.0f}')
axes[0].axvline(ci_lower, color='green', linestyle=':', lw=2, label=f'95% CI Lower')
axes[0].axvline(ci_upper, color='green', linestyle=':', lw=2, label=f'95% CI Upper')
axes[0].set_title('Sampling Distribution of Mean', fontweight='bold')
axes[0].legend(fontsize=9)

axes[1].hist(smoker_charges, bins=25, alpha=0.6, color='#e74c3c', label='Smokers', density=True)
axes[1].hist(nonsmoker_charges, bins=25, alpha=0.6, color='#2ecc71', label='Non-Smokers', density=True)
axes[1].set_title(f't-Test: Smokers vs Non-Smokers (p={p_value:.2e})', fontweight='bold')
axes[1].legend()
plt.suptitle('CO4: Statistical Inference', fontsize=14, fontweight='bold')
plt.tight_layout()
save_fig('co4_inference.png')
