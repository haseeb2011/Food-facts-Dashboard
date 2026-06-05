import pandas as pd
import numpy as np
import os

COLS_TO_USE = [
    'code', 
    'created_datetime', 
    'product_name', 
    'brands', 
    'categories_en', 
    'countries_en', 
    'additives_n', 
    'nutriscore_score', 
    'nutriscore_grade', 
    'nova_group',
    'energy-kcal_100g', 
    'fat_100g', 
    'carbohydrates_100g', 
    'sugars_100g', 
    'proteins_100g', 
    'salt_100g'
]

def load_and_clean_data(file_path="data/en.openfoodfacts.org.products.csv.gz", nrows=50000):
    """
    Loads and cleans a subset of the OpenFoodFacts dataset to ensure dashboard responsiveness.
    Falls back to the official online dataset if local file is not found (e.g. on Streamlit Cloud).
    """
    if os.path.exists(file_path):
        source = file_path
    else:
        # Fallback to the official URL to support cloud deployment
        source = "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz"
    
    # Load dataset using pandas with restricted columns
    df = pd.read_csv(
        source, 
        sep='\t', 
        usecols=COLS_TO_USE, 
        nrows=nrows, 
        low_memory=False
    )
    
    # 1. Clean product_name
    df['product_name'] = df['product_name'].fillna("Unknown Product").str.strip()
    
    # 2. Clean brands
    df['brands'] = df['brands'].fillna("Unknown Brand")
    # For filtering, extract the first brand name if multiple are listed (separated by comma)
    df['brand_first'] = df['brands'].apply(lambda x: str(x).split(',')[0].strip() if pd.notna(x) else "Unknown Brand")
    
    # 3. Clean categories
    df['categories_en'] = df['categories_en'].fillna("Unknown Category")
    df['category_first'] = df['categories_en'].apply(lambda x: str(x).split(',')[0].strip() if pd.notna(x) else "Unknown Category")
    
    # 4. Clean countries
    df['countries_en'] = df['countries_en'].fillna("Unknown Country")
    df['country_first'] = df['countries_en'].apply(lambda x: str(x).split(',')[0].strip() if pd.notna(x) else "Unknown Country")
    # Clean up common country variations
    country_mapping = {
        'en:fr': 'France', 'en:us': 'United States', 'en:de': 'Germany', 
        'en:gb': 'United Kingdom', 'en:es': 'Spain', 'en:it': 'Italy', 
        'en:ca': 'Canada', 'en:ie': 'Ireland', 'en:in': 'India',
        'US': 'United States', 'FR': 'France', 'DE': 'Germany',
        'GB': 'United Kingdom', 'ES': 'Spain', 'IT': 'Italy'
    }
    df['country_first'] = df['country_first'].replace(country_mapping)
    
    # 5. Clean nutriscore_grade
    df['nutriscore_grade'] = df['nutriscore_grade'].fillna("Unknown").str.upper().str.strip()
    # Map any strange values
    valid_grades = {'A', 'B', 'C', 'D', 'E'}
    df['nutriscore_grade'] = df['nutriscore_grade'].apply(lambda x: x if x in valid_grades else "UNKNOWN").astype(object)
    
    # 6. Clean nova_group
    # Fill missing with 0 (representing unclassified/unknown)
    df['nova_group'] = pd.to_numeric(df['nova_group'], errors='coerce').fillna(0).astype(int)
    # Ensure it's in 0 to 4 range
    df.loc[~df['nova_group'].isin([1, 2, 3, 4]), 'nova_group'] = 0
    
    # 7. Clean created_datetime
    df['created_datetime'] = pd.to_datetime(df['created_datetime'], errors='coerce')
    # If there are missing dates, fill them with a sensible default or backward fill
    default_date = pd.Timestamp('2020-01-01')
    df['created_datetime'] = df['created_datetime'].fillna(default_date)
    # Make timezone naive for streamlit date selectors compatibility
    df['created_datetime'] = df['created_datetime'].dt.tz_localize(None)
    df['created_year'] = df['created_datetime'].dt.year
    df['created_date'] = df['created_datetime'].dt.date
    
    # 8. Clean numerical nutrition features (should be between 0 and 100 per 100g, except energy/additives)
    nutri_cols = ['fat_100g', 'carbohydrates_100g', 'sugars_100g', 'proteins_100g', 'salt_100g']
    for col in nutri_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
        # Cap between 0 and 100
        df[col] = df[col].clip(lower=0.0, upper=100.0)
        
    df['energy-kcal_100g'] = pd.to_numeric(df['energy-kcal_100g'], errors='coerce').fillna(0.0)
    # Cap energy between 0 and 900 kcal/100g (max possible fat calorie concentration)
    df['energy-kcal_100g'] = df['energy-kcal_100g'].clip(lower=0.0, upper=900.0)
    
    df['additives_n'] = pd.to_numeric(df['additives_n'], errors='coerce').fillna(0.0)
    df['additives_n'] = df['additives_n'].clip(lower=0.0).astype(int)
    
    # Clean nutriscore_score (can be negative or positive, typically -15 to 40)
    df['nutriscore_score'] = pd.to_numeric(df['nutriscore_score'], errors='coerce').fillna(0.0)
    
    return df

def apply_filters(df, filters):
    """
    Applies the dictionary of active filters to the dataframe.
    """
    filtered_df = df.copy()
    
    # 1. Search / Text Filter (keyword search in product_name or brands)
    search_keyword = filters.get('search_keyword', '').strip()
    if search_keyword:
        filtered_df = filtered_df[
            filtered_df['product_name'].str.contains(search_keyword, case=False, na=False) |
            filtered_df['brands'].str.contains(search_keyword, case=False, na=False)
        ]
        
    # 2. Category Filter (single select)
    category_val = filters.get('category', 'All')
    if category_val != 'All':
        filtered_df = filtered_df[filtered_df['category_first'] == category_val]
        
    # 3. Date / Time Range Filter
    date_range = filters.get('date_range', None)
    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        if start_date and end_date:
            filtered_df = filtered_df[
                (filtered_df['created_date'] >= start_date) & 
                (filtered_df['created_date'] <= end_date)
            ]
            
    # 4. Multi-Select Brand Filter
    selected_brands = filters.get('brands', [])
    if selected_brands:
        filtered_df = filtered_df[filtered_df['brand_first'].isin(selected_brands)]
        
    # 5. Multi-Select Country Filter
    selected_countries = filters.get('countries', [])
    if selected_countries:
        filtered_df = filtered_df[filtered_df['country_first'].isin(selected_countries)]
        
    # 6. Numerical Range Sliders
    # Calories Range Slider
    calories_range = filters.get('calories_range', None)
    if calories_range:
        min_cal, max_cal = calories_range
        filtered_df = filtered_df[
            (filtered_df['energy-kcal_100g'] >= min_cal) & 
            (filtered_df['energy-kcal_100g'] <= max_cal)
        ]
        
    # Additives Range Slider
    additives_range = filters.get('additives_range', None)
    if additives_range:
        min_add, max_add = additives_range
        filtered_df = filtered_df[
            (filtered_df['additives_n'] >= min_add) & 
            (filtered_df['additives_n'] <= max_add)
        ]
        
    return filtered_df
