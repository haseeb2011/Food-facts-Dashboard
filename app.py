import streamlit as st
import pandas as pd
import datetime
from filters import load_and_clean_data, apply_filters
import charts

# Set Page Config
st.set_page_config(
    page_title="NutriLens - FoodFacts Insights Dashboard",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Design & Responsive Typography
st.markdown("""
<style>
    /* Card Styles */
    .metric-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
    }
    .metric-value {
        font-size: 24px;
        font-weight: 700;
        color: #10B981;
    }
    .metric-label {
        font-size: 13px;
        color: #94A3B8;
        margin-bottom: 5px;
        font-weight: 500;
    }
    /* Highlight Cards */
    .highlight-card {
        background-color: #111827;
        border-left: 4px solid #10B981;
        border-radius: 4px;
        padding: 10px 15px;
        margin-bottom: 10px;
    }
    .highlight-title {
        font-size: 11px;
        text-transform: uppercase;
        color: #94A3B8;
        font-weight: bold;
    }
    .highlight-val {
        font-size: 14px;
        font-weight: 600;
        color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# 1. Load Data
@st.cache_data
def get_cached_data():
    return load_and_clean_data(file_path="data/en.openfoodfacts.org.products.csv.gz", nrows=50000)

try:
    df_raw = get_cached_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# Get date ranges and unique categories for filter initialization
min_date = df_raw['created_date'].min()
max_date = df_raw['created_date'].max()

# Get top 30 categories for select list to avoid cluttering select box
top_categories = ['All'] + df_raw['category_first'].value_counts().head(30).index.tolist()
# Get top 50 brands
top_brands = df_raw['brand_first'].value_counts().head(50).index.tolist()
if 'Unknown Brand' in top_brands:
    top_brands.remove('Unknown Brand')
# Get top 30 countries
top_countries = df_raw['country_first'].value_counts().head(30).index.tolist()
if 'Unknown Country' in top_countries:
    top_countries.remove('Unknown Country')

# Initialize session state for filters if they don't exist
if 'filter_search' not in st.session_state:
    st.session_state.filter_search = ""
if 'filter_category' not in st.session_state:
    st.session_state.filter_category = "All"
if 'filter_date_range' not in st.session_state:
    st.session_state.filter_date_range = (min_date, max_date)
if 'filter_brands' not in st.session_state:
    st.session_state.filter_brands = []
if 'filter_countries' not in st.session_state:
    st.session_state.filter_countries = []
if 'filter_calories' not in st.session_state:
    st.session_state.filter_calories = (0, 900)
if 'filter_additives' not in st.session_state:
    st.session_state.filter_additives = (0, 30)

# Sidebar Reset Logic
def reset_all_filters():
    st.session_state.filter_search = ""
    st.session_state.filter_category = "All"
    st.session_state.filter_date_range = (min_date, max_date)
    st.session_state.filter_brands = []
    st.session_state.filter_countries = []
    st.session_state.filter_calories = (0, 900)
    st.session_state.filter_additives = (0, 30)

# 2. Sidebar Filters
with st.sidebar:
    st.image("https://img.icons8.com/color/96/salad.png", width=80)
    st.title("Filters Panel")
    st.markdown("Customize your analysis parameters below:")
    
    # Reset Filters Button
    st.button("🔄 Reset All Filters", on_click=reset_all_filters, use_container_width=True)
    st.write("---")
    
    # Text Search Filter
    search_input = st.text_input("🔍 Search Product/Brand", key="filter_search")
    
    # Date Range Filter
    date_range_input = st.date_input(
        "📅 Date Added Range",
        value=st.session_state.filter_date_range,
        min_value=min_date,
        max_value=max_date,
        key="filter_date_range"
    )
    
    # Category Filter
    category_input = st.selectbox(
        "🏷️ Food Category",
        options=top_categories,
        key="filter_category"
    )
    
    # Brands Multi-Select
    brands_input = st.multiselect(
        "🏢 Select Brands",
        options=top_brands,
        key="filter_brands"
    )
    
    # Countries Multi-Select
    countries_input = st.multiselect(
        "🌍 Country of Sale",
        options=top_countries,
        key="filter_countries"
    )
    
    # Calories Slider
    calories_input = st.slider(
        "🔥 Calories (kcal/100g)",
        min_value=0,
        max_value=900,
        key="filter_calories"
    )
    
    # Additives Slider
    additives_input = st.slider(
        "🧪 Additives Count",
        min_value=0,
        max_value=30,
        key="filter_additives"
    )

# 3. Apply Filters
active_filters = {
    'search_keyword': search_input,
    'category': category_input,
    'date_range': date_range_input,
    'brands': brands_input,
    'countries': countries_input,
    'calories_range': calories_input,
    'additives_n_range': additives_input
}

df_filtered = apply_filters(df_raw, active_filters)

# 4. Header Section
st.title("🥗 NutriLens Dashboard")
st.markdown("""
Welcome to **NutriLens**, a professional-grade analytics tool for food transparency. 
This dashboard analyzes food product configurations, processing levels (NOVA), nutritional quality (NutriScore), 
and ingredient trends based on global OpenFoodFacts records.
""")

# 5. KPI Metrics Card Section (Top of Dashboard)
total_records = len(df_filtered)
total_raw = len(df_raw)

# Calculate averages
avg_calories = df_filtered['energy-kcal_100g'].mean() if total_records > 0 else 0
avg_sugars = df_filtered['sugars_100g'].mean() if total_records > 0 else 0
avg_additives = df_filtered['additives_n'].mean() if total_records > 0 else 0

# Notable Highs / Lows (Dynamic Calculations)
high_cal_idx = df_filtered['energy-kcal_100g'].idxmax() if total_records > 0 else None
high_cal_prod = df_filtered.loc[high_cal_idx, 'product_name'] if high_cal_idx else "N/A"
high_cal_val = df_filtered.loc[high_cal_idx, 'energy-kcal_100g'] if high_cal_idx else 0

high_sug_idx = df_filtered['sugars_100g'].idxmax() if total_records > 0 else None
high_sug_prod = df_filtered.loc[high_sug_idx, 'product_name'] if high_sug_idx else "N/A"
high_sug_val = df_filtered.loc[high_sug_idx, 'sugars_100g'] if high_sug_idx else 0

low_sodium_idx = df_filtered[df_filtered['salt_100g'] > 0]['salt_100g'].idxmin() if total_records > 0 else None
low_sodium_prod = df_filtered.loc[low_sodium_idx, 'product_name'] if low_sodium_idx else "N/A"
low_sodium_val = df_filtered.loc[low_sodium_idx, 'salt_100g'] if low_sodium_idx else 0

# Render KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">📊 Products Selected</div>
        <div class="metric-value">{total_records:,} / {total_raw:,}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">🔥 Average Energy</div>
        <div class="metric-value">{avg_calories:.1f} kcal</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">🍭 Average Sugar</div>
        <div class="metric-value">{avg_sugars:.1f}g</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">🧪 Average Additives</div>
        <div class="metric-value">{avg_additives:.1f}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# Render Notable Highs / Lows (Row 2)
st.subheader("💡 Notable Product Insights (Filtered Data)")
hl_col1, hl_col2, hl_col3 = st.columns(3)

with hl_col1:
    st.markdown(f"""
    <div class="highlight-card">
        <div class="highlight-title">🔥 Highest Calorie Content</div>
        <div class="highlight-val">{high_cal_prod[:30]}... ({high_cal_val:.0f} kcal/100g)</div>
    </div>
    """, unsafe_allow_html=True)
    
with hl_col2:
    st.markdown(f"""
    <div class="highlight-card">
        <div class="highlight-title">🍭 Highest Sugar Content</div>
        <div class="highlight-val">{high_sug_prod[:30]}... ({high_sug_val:.1f}g/100g)</div>
    </div>
    """, unsafe_allow_html=True)
    
with hl_col3:
    st.markdown(f"""
    <div class="highlight-card">
        <div class="highlight-title">🧂 Lowest Sodium (Non-Zero)</div>
        <div class="highlight-val">{low_sodium_prod[:30]}... ({low_sodium_val:.4f}g/100g)</div>
    </div>
    """, unsafe_allow_html=True)

st.write("---")

# 6. Render Charts (Tab Layout)
if total_records == 0:
    st.warning("⚠️ No records match the active filter criteria. Please adjust your filters in the sidebar.")
else:
    tab1, tab2, tab3 = st.tabs([
        "🥗 Nutrition Profiles", 
        "🧪 Ingredients & Processing", 
        "📈 Trends & Market Share"
    ])
    
    with tab1:
        st.markdown("### Nutritional Density & Grading Distributions")
        col_t1_left, col_t1_right = st.columns(2)
        
        with col_t1_left:
            # 1. Pie Chart
            st.pyplot(charts.plot_nutriscore_pie(df_filtered))
            st.caption("NutriScore distributes products from A (healthiest) to E (least healthy).")
            
            # 2. Box Plot
            st.pyplot(charts.plot_salt_boxplot(df_filtered))
            st.caption("Distribution of salt content (excluding extreme outliers) across NutriScore grades.")
            
        with col_t1_right:
            # 3. Histogram
            st.pyplot(charts.plot_calories_histogram(df_filtered))
            st.caption("Distribution of calories (kcal per 100g) across the active product selection.")
            
            # 4. Violin Plot
            st.pyplot(charts.plot_protein_violin(df_filtered))
            st.caption("Density and spread of protein content (grams per 100g) across NutriScore grades.")
            
    with tab2:
        st.markdown("### Ingredient Interactions & Processing Levels")
        col_t2_left, col_t2_right = st.columns(2)
        
        with col_t2_left:
            # 5. Scatter Plot
            st.pyplot(charts.plot_sugar_vs_calories_scatter(df_filtered))
            st.caption("Comparing Sugar content against Energy density, colored by NutriScore grade.")
            
            # 6. Count Plot
            st.pyplot(charts.plot_nova_groups_countplot(df_filtered))
            st.caption("NOVA levels describe processing degree: 1 (unprocessed) to 4 (ultra-processed).")
            
        with col_t2_right:
            # 7. Heatmap
            st.pyplot(charts.plot_nutrients_heatmap(df_filtered))
            st.caption("Correlation matrix illustrating the relationships between various nutritional components.")
            
    with tab3:
        st.markdown("### Temporal Registration and Brand Volume Analysis")
        col_t3_left, col_t3_right = st.columns(2)
        
        with col_t3_left:
            # 8. Line Chart
            st.pyplot(charts.plot_nutrients_trend(df_filtered))
            st.caption("Trend showing average nutritional components of registered products by year.")
            
            # 9. Bar Chart
            st.pyplot(charts.plot_top_brands(df_filtered))
            st.caption("Top 10 brands with the highest volume of registered products.")
            
        with col_t3_right:
            # 10. Area Chart
            st.pyplot(charts.plot_cumulative_products(df_filtered))
            st.caption("Cumulative registration volumes for the top 5 countries from 2012 onwards.")
