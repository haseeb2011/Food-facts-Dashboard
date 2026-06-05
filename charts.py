import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# Set seaborn defaults to make styles cleaner
sns.set_theme(style="whitegrid", rc={"grid.color": "#334155", "grid.linestyle": "--"})

# Premium Theme Colors
BG_COLOR = "#1E293B"      # Dark Slate Lighter (Axes background)
FIG_BG_COLOR = "#0F172A"  # Dark Slate (Figure background)
TEXT_COLOR = "#F8FAFC"    # Soft White
ACCENT_COLOR = "#10B981"  # Emerald Green
SPINE_COLOR = "#475569"   # Muted Blue-Grey
GRID_COLOR = "#334155"

# Official NutriScore colors for authentic aesthetics
NUTRISCORE_PALETTE = {
    'A': '#038141',
    'B': '#85BB2F',
    'C': '#FECB02',
    'D': '#EE8100',
    'E': '#E63E11',
    'UNKNOWN': '#64748B',
    'Unknown': '#64748B'
}

# Official NOVA colors
NOVA_PALETTE = {
    1: '#00a651',  # Unprocessed
    2: '#fff200',  # Processed culinary ingredients
    3: '#f7941d',  # Processed
    4: '#ed1c24',  # Ultra-processed
    0: '#64748B'   # Unknown
}

# Custom palette for general plots
CUSTOM_PALETTE = ["#10B981", "#3B82F6", "#EC4899", "#8B5CF6", "#F59E0B", "#06B6D4", "#14B8A6"]

def style_axes(ax, title="", xlabel="", ylabel="", show_grid=True):
    """
    Applies custom dark theme styling to a matplotlib axis.
    """
    ax.set_facecolor(BG_COLOR)
    ax.set_title(title, fontsize=14, fontweight='bold', color=TEXT_COLOR, pad=15)
    ax.set_xlabel(xlabel, fontsize=11, fontweight='semibold', color=TEXT_COLOR, labelpad=10)
    ax.set_ylabel(ylabel, fontsize=11, fontweight='semibold', color=TEXT_COLOR, labelpad=10)
    
    # Configure grid
    ax.grid(show_grid, color=GRID_COLOR, linestyle='--', linewidth=0.5)
    
    # Configure spines
    for spine in ['top', 'right', 'left', 'bottom']:
        ax.spines[spine].set_color(SPINE_COLOR)
        ax.spines[spine].set_linewidth(1.0)
        
    # Configure ticks
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    
    # Legend text color (if legend exists)
    legend = ax.get_legend()
    if legend:
        legend.get_frame().set_facecolor(FIG_BG_COLOR)
        legend.get_frame().set_edgecolor(SPINE_COLOR)
        for text in legend.get_texts():
            text.set_color(TEXT_COLOR)

def create_figure(figsize=(10, 6)):
    """
    Helper to create a figure with dark background.
    """
    fig, ax = plt.subplots(figsize=figsize, facecolor=FIG_BG_COLOR)
    return fig, ax

# 1. Pie Chart - NutriScore Distribution
def plot_nutriscore_pie(df):
    fig, ax = create_figure(figsize=(8, 8))
    counts = df['nutriscore_grade'].value_counts()
    
    # Align counts with the colors we want
    colors = [NUTRISCORE_PALETTE.get(grade, '#64748B') for grade in counts.index]
    
    wedges, texts, autotexts = ax.pie(
        counts.values, 
        labels=counts.index, 
        autopct='%1.1f%%', 
        startangle=140,
        colors=colors,
        textprops=dict(color=TEXT_COLOR, fontweight='bold'),
        wedgeprops=dict(width=0.4, edgecolor=FIG_BG_COLOR, linewidth=2)  # Donut style
    )
    
    # Style percentages inside wedges
    for autotext in autotexts:
        autotext.set_color(TEXT_COLOR)
        autotext.set_fontsize(10)
        
    ax.set_title("Proportional Distribution of NutriScore Grades", fontsize=14, fontweight='bold', color=TEXT_COLOR, pad=20)
    return fig

# 2. Histogram - Frequency Distribution of Calories
def plot_calories_histogram(df):
    fig, ax = create_figure()
    
    # Filter out 0 calories for a cleaner look if desired, or plot all
    data = df[df['energy-kcal_100g'] > 0]['energy-kcal_100g']
    if data.empty:
        data = df['energy-kcal_100g']
        
    sns.histplot(
        data, 
        bins=30, 
        kde=True, 
        color=ACCENT_COLOR, 
        ax=ax,
        edgecolor=FIG_BG_COLOR,
        linewidth=1.2
    )
    
    style_axes(ax, 
               title="Frequency Distribution of Calories (energy-kcal_100g)", 
               xlabel="Energy (kcal per 100g)", 
               ylabel="Frequency Count")
    
    # Color the KDE line
    if ax.lines:
        ax.lines[0].set_color("#60A5FA")
        ax.lines[0].set_linewidth(2.5)
        
    return fig

# 3. Line Chart - Trends of Nutrients Over Years
def plot_nutrients_trend(df):
    fig, ax = create_figure()
    
    # Group by created_year and calculate mean of sugars, fat, and proteins
    trend_df = df.groupby('created_year')[['sugars_100g', 'fat_100g', 'proteins_100g']].mean().reset_index()
    
    # Filter years (e.g. last 10 years or years with substantial data)
    trend_df = trend_df[trend_df['created_year'] >= 2012]
    
    # Plotting line charts
    ax.plot(trend_df['created_year'], trend_df['sugars_100g'], label='Sugars', color='#F59E0B', marker='o', linewidth=2.5)
    ax.plot(trend_df['created_year'], trend_df['fat_100g'], label='Fat', color='#EF4444', marker='s', linewidth=2.5)
    ax.plot(trend_df['created_year'], trend_df['proteins_100g'], label='Proteins', color='#10B981', marker='^', linewidth=2.5)
    
    style_axes(ax, 
               title="Average Nutrient Trends of Added Products Over Time", 
               xlabel="Registration Year", 
               ylabel="Average per 100g (grams)")
    
    ax.legend(facecolor=FIG_BG_COLOR, edgecolor=SPINE_COLOR)
    return fig

# 4. Bar Chart - Top 10 Brands by Product Count
def plot_top_brands(df):
    fig, ax = create_figure()
    
    # Exclude Unknown Brand
    brand_counts = df[df['brand_first'] != 'Unknown Brand']['brand_first'].value_counts().head(10)
    
    if brand_counts.empty:
        brand_counts = df['brand_first'].value_counts().head(10)
        
    sns.barplot(
        x=brand_counts.values, 
        y=brand_counts.index, 
        palette="viridis", 
        ax=ax,
        edgecolor=FIG_BG_COLOR,
        hue=brand_counts.index,
        legend=False
    )
    
    style_axes(ax, 
               title="Top 10 Brands by Product Registration Volume", 
               xlabel="Number of Products", 
               ylabel="Brand")
    return fig

# 5. Scatter Plot - Sugars vs. Calories
def plot_sugar_vs_calories_scatter(df):
    fig, ax = create_figure()
    
    # Filter valid data and sample for scatter plot performance if large
    plot_df = df[(df['sugars_100g'] > 0) | (df['energy-kcal_100g'] > 0)].copy()
    plot_df['nutriscore_grade'] = plot_df['nutriscore_grade'].astype(str)
    if len(plot_df) > 2000:
        plot_df = plot_df.sample(2000, random_state=42)
        
    sns.scatterplot(
        data=plot_df, 
        x='sugars_100g', 
        y='energy-kcal_100g', 
        hue='nutriscore_grade', 
        palette=NUTRISCORE_PALETTE,
        alpha=0.7, 
        edgecolor=FIG_BG_COLOR, 
        linewidth=0.5,
        ax=ax
    )
    
    style_axes(ax, 
               title="Relationship Between Sugar and Caloric Content", 
               xlabel="Sugars per 100g (grams)", 
               ylabel="Energy (kcal per 100g)")
    return fig

# 6. Box Plot - Distribution of Salt by NutriScore Grade
def plot_salt_boxplot(df):
    fig, ax = create_figure()
    
    # Exclude unknown grades for boxplot clarity
    plot_df = df[df['nutriscore_grade'].isin(['A', 'B', 'C', 'D', 'E'])].copy()
    plot_df['nutriscore_grade'] = plot_df['nutriscore_grade'].astype(str)
    
    # Exclude outliers above 5g of salt for better visual range if salt values are high
    max_salt = plot_df['salt_100g'].quantile(0.99)
    if max_salt > 0:
        plot_df = plot_df[plot_df['salt_100g'] <= min(max_salt, 5.0)]
        
    sns.boxplot(
        data=plot_df, 
        x='nutriscore_grade', 
        y='salt_100g', 
        palette=NUTRISCORE_PALETTE,
        order=['A', 'B', 'C', 'D', 'E'],
        linewidth=1.5,
        linecolor=TEXT_COLOR,
        ax=ax,
        hue='nutriscore_grade',
        legend=False
    )
    
    style_axes(ax, 
               title="Salt Content Distribution by NutriScore Grade", 
               xlabel="NutriScore Grade", 
               ylabel="Salt per 100g (grams)")
    return fig

# 7. Heatmap - Correlation Matrix of Numerical Features
def plot_nutrients_heatmap(df):
    fig, ax = create_figure()
    
    # Select nutrition columns
    cols = ['energy-kcal_100g', 'fat_100g', 'carbohydrates_100g', 'sugars_100g', 'proteins_100g', 'salt_100g', 'additives_n']
    clean_names = ['Energy (kcal)', 'Fat', 'Carbohydrates', 'Sugars', 'Proteins', 'Salt', 'Additives']
    
    corr_df = df[cols].corr()
    corr_df.columns = clean_names
    corr_df.index = clean_names
    
    # Mask the upper triangle for elegance
    mask = np.triu(np.ones_like(corr_df, dtype=bool))
    
    sns.heatmap(
        corr_df, 
        mask=mask,
        annot=True, 
        cmap="coolwarm", 
        fmt=".2f", 
        linewidths=0.5, 
        ax=ax,
        cbar_kws={"shrink": .8},
        vmin=-1, vmax=1
    )
    
    # Configure title and clean labels
    ax.set_title("Correlation Matrix of Nutritional Variables", fontsize=14, fontweight='bold', color=TEXT_COLOR, pad=15)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    
    # Make colorbar text white
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.set_tick_params(color=TEXT_COLOR)
    plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color=TEXT_COLOR)
    
    return fig

# 8. Area Chart - Cumulative Trend of Products Registered by Country
def plot_cumulative_products(df):
    fig, ax = create_figure()
    
    # Exclude Unknown Country and get top 5 countries
    top_countries = df[df['country_first'] != 'Unknown Country']['country_first'].value_counts().head(5).index.tolist()
    
    if not top_countries:
        top_countries = df['country_first'].value_counts().head(5).index.tolist()
        
    # Filter data and group by year and country
    group_df = df[(df['country_first'].isin(top_countries)) & (df['created_year'] >= 2012)]
    pivot_df = group_df.groupby(['created_year', 'country_first']).size().unstack(fill_value=0)
    
    # Calculate cumulative sum
    cum_df = pivot_df.cumsum()
    
    # Plot area chart
    cum_df.plot(kind='area', stacked=True, color=CUSTOM_PALETTE[:len(top_countries)], alpha=0.6, ax=ax)
    
    style_axes(ax, 
               title="Cumulative Growth of Products by Registration Country", 
               xlabel="Registration Year", 
               ylabel="Cumulative Product Count")
    
    ax.legend(loc='upper left', facecolor=FIG_BG_COLOR, edgecolor=SPINE_COLOR)
    return fig

# 9. Count Plot - Product Count across NOVA processing groups
def plot_nova_groups_countplot(df):
    fig, ax = create_figure()
    
    # Count NOVA group frequencies
    nova_counts = df['nova_group'].value_counts().sort_index()
    # Map 0 to "Unknown" and 1-4 as standard string labels
    labels = {0: 'Unknown (0)', 1: 'Unprocessed (1)', 2: 'Culinary Ingredients (2)', 3: 'Processed (3)', 4: 'Ultra-Processed (4)'}
    
    x_labels = [labels.get(group, f"Group {group}") for group in nova_counts.index]
    colors = [NOVA_PALETTE.get(group, '#64748B') for group in nova_counts.index]
    
    sns.barplot(
        x=x_labels, 
        y=nova_counts.values, 
        palette=colors,
        ax=ax,
        edgecolor=FIG_BG_COLOR,
        hue=x_labels,
        legend=False
    )
    
    style_axes(ax, 
               title="Product Distribution across NOVA Processing Groups", 
               xlabel="NOVA Processing Group", 
               ylabel="Product Count")
    
    # Rotate labels if they overlap
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    return fig

# 10. Violin Plot - Protein distribution across NutriScore grades
def plot_protein_violin(df):
    fig, ax = create_figure()
    
    # Filter valid data
    plot_df = df[df['nutriscore_grade'].isin(['A', 'B', 'C', 'D', 'E'])].copy()
    plot_df['nutriscore_grade'] = plot_df['nutriscore_grade'].astype(str)
    
    # Exclude extreme outliers for better resolution (proteins > 40g/100g)
    plot_df = plot_df[plot_df['proteins_100g'] <= 40.0]
    
    sns.violinplot(
        data=plot_df, 
        x='nutriscore_grade', 
        y='proteins_100g', 
        palette=NUTRISCORE_PALETTE,
        order=['A', 'B', 'C', 'D', 'E'],
        linewidth=1.5,
        ax=ax,
        hue='nutriscore_grade',
        legend=False
    )
    
    style_axes(ax, 
               title="Protein Density Distribution by NutriScore Grade", 
               xlabel="NutriScore Grade", 
               ylabel="Proteins per 100g (grams)")
    return fig
