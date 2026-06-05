# NutriLens: OpenFoodFacts Interactive Dashboard

An interactive, professional-grade data visualization dashboard built to analyze global food product compositions, additives count, food processing levels (NOVA), and nutritional grading (NutriScore).

---

## 1. Project Directory Structure
The project folder structure is organized as follows:
```text
/dashboard_project/
├── .streamlit/
│   └── config.toml          # Custom visual emerald dark theme configuration
├── data/
│   └── en.openfoodfacts.org.products.csv.gz  # Raw product dataset (do NOT rename)
├── notebooks/
│   └── analysis.ipynb       # Jupyter Notebook for Exploratory Data Analysis (EDA)
├── app.py                   # Main Streamlit dashboard application entry point
├── charts.py                # Specialized plotting functions for 10 required charts
├── filters.py               # Data loading, cleaning, and filtering logic
├── requirements.txt         # All required Python packages
└── README.md                # Documentation (this file)
```

---

## 2. Installation & Setup Instructions

### Prerequisites
- Python 3.x (tested on Python 3.14.2)
- Pip (Python Package Installer)

### Step 1: Clone or open the project directory
Make sure your terminal is in the project root directory.

### Step 2: Set up a Virtual Environment (Recommended)
Create and activate a virtual environment to manage project packages:
- **Windows (Command Prompt / PowerShell)**:
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  python -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Dependencies
Run the following command to install the required libraries:
```bash
pip install -r requirements.txt
```

---

## 3. Running the Dashboard
To start the interactive frontend dashboard, run:
```bash
streamlit run app.py
```
This will open the dashboard in your default web browser (typically at `http://localhost:8501`).

---

## 4. Running the EDA Notebook
To explore the analysis and coding rationale:
```bash
jupyter notebook notebooks/analysis.ipynb
```
Or open the notebook in Visual Studio Code (ensure the Jupyter extension is installed).

---

## 5. Dashboard Core Features

### 5.1. Dashboard Filter Requirements
All filters are connected to the main data frame dynamically. Adjusting any filter updates all 10 charts and top KPI cards instantly and simultaneously:
1. **Search / Text Filter**: Locates records matching keywords in product names or brands (case-insensitive).
2. **Date / Time Range Filter**: Allows filtering records by registration date (`created_datetime`).
3. **Category Filter**: Dropdown menu filtering by primary food group (e.g. Beverages, Snacks).
4. **Multi-Select Filter**: Interactive multi-select fields for filtering by specific **Brands** and **Countries**.
5. **Numerical Range Slider**: Sliders controlling minimum/maximum **Calories** and **Additives Count**.
6. **Reset / Clear Filters**: Clickable button at the top of the sidebar panel that immediately resets all parameters to their original states.

### 5.2. Required Visualizations (10 Charts)
All plots are built using standard **Matplotlib** and **Seaborn** and are dynamically themed to match the emerald dark UI:
1. **Pie Chart**: Donut-style representation showing the percentage distribution of products across NutriScore grades (A to E).
2. **Histogram**: Frequency distribution of energy (kcal) per 100g.
3. **Line Chart**: Trend of average sugars, fat, and proteins in registered products over time (2012-2026).
4. **Bar Chart**: Horizontal comparison showing the Top 10 food brands by product registration volume.
5. **Scatter Plot**: Correlation plot of Sugars vs. Calories colored by NutriScore grade.
6. **Box Plot**: Distribution (median, quartiles) of salt per 100g grouped by NutriScore grade.
7. **Heatmap**: Half-masked correlation matrix mapping interactions between all numerical nutrition variables.
8. **Area Chart**: Stacked cumulative product registration volumes for the top 5 countries over time.
9. **Count Plot**: Categorical distribution of products across NOVA processing groups (1: Unprocessed to 4: Ultra-Processed).
10. **Violin Plot**: Probability density and distribution of protein content grouped by NutriScore grade.

### 5.3. KPI Summary Cards
Located at the top of the dashboard main page:
- **Products Selected**: Dynamic counter showing active records vs. total dataset size.
- **Average Energy (kcal)**: Mean caloric value of selected products.
- **Average Sugars (g)**: Mean sugar concentration per 100g.
- **Average Additives**: Mean count of artificial additives.
- **Notable Highlights & Lows**: Dynamic callout cards highlighting the highest calorie product, highest sugar product, and the product with the lowest (non-zero) sodium/salt.

---

## 6. Preprocessing & Data Cleaning (Pandas)
To ensure the dashboard is extremely responsive and does not cause out-of-memory errors (as the raw dataset exceeds 1.2 GB compressed), the data loader in `filters.py` implements:
- **Column Pruning**: Using `usecols` in `pd.read_csv` to only load the 16 fields required for visualization.
- **Sample Selection**: Loading a robust representative subset of the first 50,000 records.
- **DateTime Standardization**: Cleaning parsing anomalies and converting `created_datetime` into naive timezone formats.
- **Nutrient Capping**: Restricting nutrient metrics (fats, proteins, sugars, salt) strictly between `[0, 100]` grams per 100g, and capping calories at `900` kcal/100g (theoretical maximum for fat energy).
- **Text & Categorical Cleaning**: Parsing primary sub-brands, cleaning country nomenclature (e.g. merging variations like `en:us`, `US`, and `United States`), and filling missing string fields with appropriate indicators.
- **Caching**: Using Streamlit's `@st.cache_data` to ensure the preprocessed dataset is loaded only once and stored in memory.

---

## 7. Project Metadata
- **Course Name**: Exploratory Data Analysis  
- **Instructor Name**: Ali Hassan Sherazi  
- **Submission Date**: 05-June-2026  
- **Author**: Haseeb Zahid  
