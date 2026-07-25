"""
=============================================================================
 MDSA PROJECT - PowerPoint Presentation Generator
 Creates a 20-slide professional presentation
=============================================================================
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs')
PPTX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MDSA_Insurance_Analysis.pptx')

# Colors
DARK_BG = RGBColor(0x1a, 0x1a, 0x2e)
ACCENT_BLUE = RGBColor(0x00, 0x7b, 0xff)
ACCENT_GREEN = RGBColor(0x00, 0xc9, 0x7b)
WHITE = RGBColor(0xff, 0xff, 0xff)
LIGHT_GRAY = RGBColor(0xcc, 0xcc, 0xcc)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

def add_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_shape_bg(slide, color=DARK_BG):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_text_box(slide, left, top, width, height, text, font_size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.alignment = align
    return tf

def add_para(tf, text, font_size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT, space_before=Pt(6)):
    p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.alignment = align
    p.space_before = space_before
    return p

def add_accent_bar(slide, top=1.4):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(top), Inches(2), Inches(0.06))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()

def title_slide(title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_shape_bg(slide)
    # Accent bar
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(3.2), Inches(13.333), Inches(0.08))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    add_text_box(slide, 1, 1.5, 11, 1.5, title, font_size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, 1, 3.8, 11, 1, subtitle, font_size=18, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

def section_slide(co_num, title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_shape_bg(slide)
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_BLUE
    shape.line.fill.background()
    add_text_box(slide, 1, 2.5, 11, 1, co_num, font_size=44, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.CENTER)
    add_text_box(slide, 1, 3.5, 11, 1, title, font_size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

def content_slide(title, bullets, image_path=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_shape_bg(slide)
    # Title bar
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x16, 0x21, 0x3e)
    shape.line.fill.background()
    add_text_box(slide, 0.8, 0.2, 11, 0.7, title, font_size=26, bold=True, color=ACCENT_BLUE)

    if image_path and os.path.exists(image_path):
        # Text on left, image on right
        tf = add_text_box(slide, 0.8, 1.3, 5.5, 5.5, "", font_size=15, color=WHITE)
        tf.paragraphs[0].text = ""
        for b in bullets:
            add_para(tf, f"  {b}", font_size=14, color=WHITE)
        slide.shapes.add_picture(image_path, Inches(6.8), Inches(1.3), Inches(5.8), Inches(5.5))
    else:
        tf = add_text_box(slide, 0.8, 1.3, 11.5, 5.5, "", font_size=16, color=WHITE)
        tf.paragraphs[0].text = ""
        for b in bullets:
            add_para(tf, f"  {b}", font_size=15, color=WHITE)
    return slide


# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 1: Title Slide
# ─────────────────────────────────────────────────────────────────────────────
title_slide(
    "Insurance Claim Analysis",
    "MDSA Project  |  Mathematics for Data Science and Analytics\nUsing Insurance Dataset from Kaggle  |  CO1 - CO6 Coverage"
)

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 2: Introduction
# ─────────────────────────────────────────────────────────────────────────────
content_slide("Introduction", [
    "Objective: Analyze insurance charges and identify risk factors",
    "Dataset: Kaggle Insurance Dataset (1338 records, 7 features)",
    "Features: age, sex, bmi, children, smoker, region, charges",
    "",
    "Problem Statement:",
    "  Insurance companies need to understand which factors drive",
    "  higher medical costs to set fair premiums and manage risk.",
    "",
    "Approach: Apply statistical and ML techniques across 6 COs:",
    "  CO1: Data Preprocessing   |  CO2: Descriptive Statistics",
    "  CO3: Probability           |  CO4: Statistical Inference",
    "  CO5: Regression Analysis  |  CO6: Evaluation & Insights",
    "",
    "Tools: Python, Pandas, NumPy, SciPy, Scikit-learn, Matplotlib"
])

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 3: Dataset Description
# ─────────────────────────────────────────────────────────────────────────────
content_slide("Dataset Description", [
    "Column      |  Type     |  Description",
    "------------|-----------|----------------------------------",
    "age           int64       Age of primary beneficiary (18-64)",
    "sex           object      Gender (male / female)",
    "bmi           float64     Body Mass Index (15.96 - 53.13)",
    "children      int64       Number of dependents (0-5)",
    "smoker        object      Smoking status (yes / no)",
    "region        object      Residential area (4 US regions)",
    "charges       float64     Medical insurance cost in USD",
    "",
    "Dataset has 1338 rows, 7 columns",
    "No missing values detected",
    "1 duplicate record found and removed",
    "Source: kaggle.com/datasets/mirichoi0218/insurance"
])

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 4: CO Mapping
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO Mapping Table", [
    "CO    |  Module                              |  Technique Applied",
    "------|--------------------------------------|----------------------------------",
    "CO1   |  Data Understanding & Preprocessing  |  Pandas, Missing Values, Outliers",
    "CO2   |  Descriptive Statistics               |  Mean, Median, IQR, Std Dev",
    "CO3   |  Probability & Distributions         |  Bayes, Binomial, Normal Dist.",
    "CO4   |  Statistical Inference               |  CI, t-Test, Hypothesis Testing",
    "CO5   |  Correlation & Regression            |  Pearson r, Linear Regression",
    "CO6   |  Evaluation & Visualization          |  R2, RMSE, Scatter, Histograms",
    "",
    "Each CO is implemented with Python code, output, and interpretation.",
    "All plots saved as high-resolution PNG images."
])

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 5: CO1 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO1", "Data Understanding and Preprocessing")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 6: CO1 Content
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO1: Data Understanding & Preprocessing", [
    "Dataset loaded with pandas.read_csv()",
    "Shape: 1338 rows x 7 columns",
    "",
    "Data Quality Assessment:",
    "  - Missing Values: 0 (all columns complete)",
    "  - Duplicate Records: 1 (removed)",
    "  - Data Types: 2 int, 2 float, 3 object",
    "",
    "Outlier Detection (IQR Method):",
    "  - age: 0 outliers",
    "  - bmi: 9 outliers",
    "  - charges: 139 outliers (right-skewed)",
    "",
    "Categorical encoding applied for modeling",
], os.path.join(OUTPUT_DIR, 'co1_boxplots.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 7: CO2 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO2", "Descriptive Statistics")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 8: CO2 Content
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO2: Descriptive Statistics for Charges", [
    "Mean:     $13,279.12",
    "Median:   $9,386.16",
    "Mode:     $1,121.87",
    "Range:    $62,648.55",
    "Std Dev:  $12,110.36",
    "Variance: $146,660,811",
    "",
    "Q1: $4,746  |  Q2: $9,386  |  Q3: $16,658",
    "IQR: $11,911",
    "Skewness: 1.52 (right-skewed)",
    "Kurtosis: 1.60 (leptokurtic)",
    "",
    "Interpretation:",
    "Mean > Median confirms right-skewed",
    "distribution with high-cost outliers"
], os.path.join(OUTPUT_DIR, 'co2_descriptive_stats.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 9: CO3 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO3", "Probability and Distributions")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 10: CO3 Content
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO3: Probability Analysis", [
    "Event Definitions:",
    "  High Charge = charges > Q3 ($16,658)",
    "",
    "Basic Probabilities:",
    "  P(High Charge) = 0.2498",
    "  P(Smoker) = 0.2049",
    "",
    "Conditional Probabilities:",
    "  P(High | Smoker) = 0.9270",
    "  P(Smoker | High) = 0.7605",
    "",
    "Bayes' Theorem Verification:",
    "  P(Smoker|High) = P(High|Smoker)*P(Smoker)/P(High)",
    "  = (0.927 x 0.205) / 0.250 = 0.7605 (verified)"
], os.path.join(OUTPUT_DIR, 'co3_distributions.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 11: CO3 Distributions
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO3: Bernoulli, Binomial & Normal Distribution", [
    "Bernoulli Distribution (Smoker):",
    "  P(X=1) = 0.2049,  P(X=0) = 0.7951",
    "",
    "Binomial Distribution (n=10, p=0.205):",
    "  Expected smokers in 10 people: 2.05",
    "  Most likely: 2 smokers (P=0.302)",
    "",
    "Normal Distribution of Charges:",
    "  mu = $13,279,  sigma = $12,110",
    "  P(Charges < $10,000) = 0.393",
    "  P(Charges < $20,000) = 0.711",
    "  P(Charges > $30,000) = 0.084",
    "",
    "Distribution is right-skewed, not perfectly normal"
])

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 12: CO4 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO4", "Statistical Inference")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 13: CO4 Content
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO4: Confidence Intervals & Hypothesis Testing", [
    "Sampling Distribution (1000 samples, n=50):",
    "  Mean of sample means: $13,275",
    "  Std Error: $331.20",
    "",
    "95% Confidence Interval:",
    "  CI: [$12,630, $13,928]",
    "",
    "Two-Sample t-Test (Smokers vs Non-Smokers):",
    "  H0: No difference in mean charges",
    "  Smoker mean: $32,050 vs Non-smoker: $8,441",
    "  t-statistic: 46.64, p-value: 1.41e-282",
    "  Decision: REJECT H0 (significant difference)",
    "",
    "Type I Error: False positive (alpha=0.05)",
    "Type II Error: False negative (beta)",
    "Power = 1 - beta (very high for this test)"
], os.path.join(OUTPUT_DIR, 'co4_inference.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 14: CO5 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO5", "Correlation and Regression Analysis")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 15: CO5 Correlation
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO5: Correlation Analysis", [
    "Correlation with Charges:",
    "  smoker:   r = +0.787 (Strong positive)",
    "  age:      r = +0.299 (Weak positive)",
    "  bmi:      r = +0.198 (Weak positive)",
    "  children: r = +0.068 (Weak positive)",
    "",
    "Key Findings:",
    "  Smoking is the dominant predictor",
    "  Age is the second strongest factor",
    "  BMI has moderate influence",
    "  Number of children has minimal effect",
    "",
    "Covariance matrix confirms positive",
    "relationships between key variables"
], os.path.join(OUTPUT_DIR, 'co5_correlation_heatmap.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 16: CO5 Regression
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO5: Linear Regression & Residuals", [
    "Simple Linear Regression (Age vs Charges):",
    "  Equation: Charges = 257.72 x Age + 3165.89",
    "  R2 = 0.089 (age alone explains 8.9%)",
    "",
    "Interpretation:",
    "  Each year of age adds ~$258 to charges",
    "  Low R2 suggests other factors are important",
    "",
    "Residual Analysis:",
    "  Mean of residuals: ~0 (correct)",
    "  Shapiro-Wilk: p < 0.05",
    "  Residuals are NOT normally distributed",
    "  Pattern in residuals suggests non-linearity",
    "",
    "Need multiple regression for better fit"
], os.path.join(OUTPUT_DIR, 'co5_regression.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 17: CO6 Section Header
# ─────────────────────────────────────────────────────────────────────────────
section_slide("CO6", "Evaluation, Visualization & Decision Making")

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 18: CO6 Model Evaluation
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO6: Multiple Regression Model Evaluation", [
    "Train/Test Split: 80/20 (1070 / 268 samples)",
    "",
    "Model Performance:",
    "  MSE:  33,635,210",
    "  RMSE: $5,800",
    "  MAE:  $4,187",
    "  R2:   0.783 (78.3% variance explained)",
    "",
    "Feature Coefficients:",
    "  smoker:   +$23,648 (dominant factor)",
    "  children: +$425 per dependent",
    "  bmi:      +$336 per BMI unit",
    "  age:      +$257 per year",
    "",
    "Equation: Charges = -11947 + 257*age",
    "  + 336*bmi + 425*children + 23648*smoker"
], os.path.join(OUTPUT_DIR, 'co6_actual_vs_predicted.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 19: CO6 Visualizations
# ─────────────────────────────────────────────────────────────────────────────
content_slide("CO6: Key Visualizations", [
    "BMI vs Charges (colored by smoker):",
    "  Three distinct clusters visible:",
    "  1. Non-smokers (low charges)",
    "  2. Smokers with low BMI",
    "  3. Smokers with high BMI (highest risk)",
    "",
    "Age vs Charges:",
    "  Three bands of charges by age",
    "  Smoking amplifies age effect",
    "",
    "Smokers vs Non-Smokers Boxplot:",
    "  Smokers: median ~$34,000",
    "  Non-smokers: median ~$7,500",
    "  4.5x difference in median charges"
], os.path.join(OUTPUT_DIR, 'co6_bmi_vs_charges.png'))

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 20: Conclusion & Future Scope
# ─────────────────────────────────────────────────────────────────────────────
content_slide("Conclusion & Future Scope", [
    "Key Conclusions:",
    "  1. Smoking is the #1 risk factor (3.8x higher charges)",
    "  2. Age and BMI are secondary risk factors",
    "  3. Linear regression achieves R2 = 0.783",
    "  4. Statistical tests confirm significant differences",
    "",
    "Recommendations for Insurance Companies:",
    "  - Tiered pricing based on smoking status",
    "  - Age-adjusted premiums with escalation",
    "  - Wellness incentives for BMI reduction",
    "  - Personalized premium pricing using ML models",
    "",
    "Future Scope:",
    "  - Advanced ML models (Random Forest, XGBoost)",
    "  - Feature engineering & interaction terms",
    "  - Real-time premium prediction web app",
    "  - Cluster analysis for customer segmentation"
])

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 21: Thank You
# ─────────────────────────────────────────────────────────────────────────────
title_slide("Thank You!", "MDSA Project  |  Insurance Claim Analysis\nAll code, outputs, and visualizations are included in the project folder")

# Save
prs.save(PPTX_PATH)
print(f"Presentation saved to: {PPTX_PATH}")
print(f"Total slides: {len(prs.slides)}")
