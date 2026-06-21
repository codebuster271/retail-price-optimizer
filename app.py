import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import numpy as np

conn = sqlite3.connect('cafe_project.db')
df = pd.read_sql_query("SELECT * FROM order_cafe", conn)
df['price_charged'] = pd.to_numeric(df['price_charged'], errors = 'coerce')
df['quantity_sold'] = pd.to_numeric(df['quantity_sold'], errors = 'coerce')
conn.close()

# Get a clean list of unique item names for the dropdown menu
item_list = df['item_name'].unique()

st.set_page_config(page_title="Retail Dashboard", layout="wide")
st.title("☕ Cafe Retail Analytics Dashboard")

# --- ROW 1 (Full Width) ---
# --- ROW 1 (Full Width) ---
st.header("1. Price vs. Quantity Sold Analysis")

# Create the Scatterplot using your exact column names
fig1 = px.scatter(
    df, 
    x='price_charged',   # Horizontal axis: Price
    y='quantity_sold',   # Vertical axis: Units Sold
    color='item_name',   # Colors the dots differently for Iced Latte, Espresso, etc.
    title="Historical Demand: How Price Changes Affect Total Units Sold"
)

# Display the chart on the frontend
st.plotly_chart(fig1, use_container_width=True, key="price_quantity_scatter")

st.markdown("---") # This draws a neat divider line across the page

st.markdown("---")
st.header("2. Revenue Optimization Curve (Quadratic Regression)")

# 1. Safely calculate Revenue (Price * Quantity)
df['revenue'] = df['price_charged'] * df['quantity_sold']

# 2. Draw the raw scatter points first
fig2 = px.scatter(
    df, 
    x='price_charged', 
    y='revenue', 
    color='item_name',
    title="Total Revenue vs Price (Peak indicates optimal pricing)"
)

# 3. Fit a custom quadratic curve for EACH unique item and calculate its optimal price
unique_items = df['item_name'].unique()

# Create responsive columns at the top of this section to hold our optimal price cards
metric_cols = st.columns(len(unique_items))

for index, item in enumerate(unique_items):
    item_df = df[df['item_name'] == item]
    
    # Ensure we have enough data points to fit a degree-2 polynomial
    if len(item_df) > 2:
        # np.polyfit calculates the formula: y = ax^2 + bx + c
        # It returns coefficients as a list: [a, b, c]
        a, b, c = np.polyfit(item_df['price_charged'], item_df['revenue'], 2)
        
        # Calculate vertex where slope is 0: Price = -b / (2*a)
        # We use abs() because 'a' will be negative for an downward-opening parabola
        optimal_price = abs(b / (2 * a))
        
        # Display the calculated peak inside a metric card
        with metric_cols[index]:
            st.metric(
                label=f"💡 Opt. {item} Price", 
                value=f"₹{optimal_price:.2f}",
                help="Calculated where the revenue derivative tangent inclines at slope = 0"
            )
        
        # Generate a smooth continuous line of prices to draw a clean curve
        smooth_prices = np.linspace(item_df['price_charged'].min(), item_df['price_charged'].max(), 100)
        calculated_revenues = np.polyval([a, b, c], smooth_prices)
        
        # Overlay the regression curve line onto our plot
        fig2.add_trace(
            go.Scatter(
                x=smooth_prices, 
                y=calculated_revenues, 
                mode='lines', 
                name=f'{item} Fit Curve',
                line=dict(dash='dash') # Distinguishes the regression line from raw data
            )
        )


# 5. Display the finalized chart directly below the stacked table with a unique key
st.plotly_chart(fig2, use_container_width=True, key="revenue_optimization_chart")

st.markdown("---")
st.header("2. Algorithmic Pricing Optimization (Per Product)")

# 1. Loop through each item to build its own dedicated section safely
unique_items = df['item_name'].unique()

for item in unique_items:
    # Filter for the specific item first
    item_df = df[df['item_name'] == item].copy()
    
    # CRITICAL FIX: Explicitly cast columns to numeric and coerce errors to NaN
    item_df['price_charged'] = pd.to_numeric(item_df['price_charged'], errors='coerce')
    item_df['quantity_sold'] = pd.to_numeric(item_df['quantity_sold'], errors='coerce')
    
    # Clean out any rows that failed the numeric conversion
    item_df = item_df.dropna(subset=['price_charged', 'quantity_sold'])
    
    # Calculate Revenue safely now that data types are guaranteed
    item_df['revenue'] = item_df['price_charged'] * item_df['quantity_sold']
    
    # Ensure we still have enough data points to fit a degree-2 polynomial
    if len(item_df) > 2:
        st.subheader(f"🎯 Optimization Analysis for {item}")
        
        # np.polyfit calculates the formula: y = ax^2 + bx + c
        a, b, c = np.polyfit(item_df['price_charged'], item_df['revenue'], 2)
        
        # Calculate vertex where slope is 0: Price = -b / (2*a)
        optimal_price = abs(b / (2 * a))
        
        # Calculate the maximum expected revenue at that exact peak price
        max_revenue = np.polyval([a, b, c], optimal_price)

        item_df['price_charged'] = pd.to_numeric(item_df['price_charged'], errors='coerce')
        item_df['quantity_sold'] = pd.to_numeric(item_df['quantity_sold'], errors='coerce')
        item_df = item_df.dropna(subset=['price_charged', 'quantity_sold'])
        
        # Create a clean, single-row summary matrix for this specific item
        item_summary = pd.DataFrame([{
            "Target Optimal Price": f"₹{optimal_price:.2f}",
            "Projected Peak Revenue": f"₹{max_revenue:.2f}",
            "Model Equation": f"y = ({a:.4f})x² + ({b:.4f})x + ({c:.4f})"
        }])
        
        # Display the data matrix for this item
        st.table(item_summary)
        
        # Generate the raw scatter points + custom regression curve for this item alone
        fig_item = px.scatter(
            item_df, 
            x='price_charged', 
            y='revenue',
            title=f"Revenue Curve: {item}"
        )
        
        # Generate a smooth continuous line of prices to draw the curve cleanly
        smooth_prices = np.linspace(item_df['price_charged'].min(), item_df['price_charged'].max(), 100)
        calculated_revenues = np.polyval([a, b, c], smooth_prices)
        
        # Overlay the regression line
        fig_item.add_trace(
            go.Scatter(
                x=smooth_prices, 
                y=calculated_revenues, 
                mode='lines', 
                name=f'{item} Fit Curve',
                line=dict(dash='dash', color='orange')
            )
        )
        
        # Display the chart with a dynamically generated UNIQUE key
        st.plotly_chart(fig_item, use_container_width=True, key=f"chart_{item.lower().replace(' ', '_')}")
        
        # Add a small visual spacer between products
        st.markdown("<br>", unsafe_allow_html=True)