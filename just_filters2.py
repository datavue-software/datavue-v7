import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# Assuming df is already loaded and processed
df = pd.read_csv('partial_csv.csv')
df['sale_date'] = pd.to_datetime(df['sale_date'])
df['year'] = df['sale_date'].dt.year
df['month'] = df['sale_date'].dt.month

# Get date range from data
min_date = df['sale_date'].min().date()
max_date = df['sale_date'].max().date()

st.sidebar.title("Filters")

# Date filtering section
st.sidebar.subheader("📅 Date Range")

# Quick preset buttons in columns
preset_col1, preset_col2 = st.sidebar.columns(2)

with preset_col1:
    if st.button("Last 30 Days", key="last_30", use_container_width=True):
        st.session_state.date_start = max_date - timedelta(days=30)
        st.session_state.date_end = max_date
        st.rerun()
    
    if st.button("Last 6 Months", key="last_6m", use_container_width=True):
        st.session_state.date_start = max_date - timedelta(days=180)
        st.session_state.date_end = max_date
        st.rerun()

with preset_col2:
    if st.button("Last 90 Days", key="last_90", use_container_width=True):
        st.session_state.date_start = max_date - timedelta(days=90)
        st.session_state.date_end = max_date
        st.rerun()
    
    if st.button("All Time", key="all_time", use_container_width=True):
        st.session_state.date_start = min_date
        st.session_state.date_end = max_date
        st.rerun()

# Initialize session state for dates if not exists
if 'date_start' not in st.session_state:
    st.session_state.date_start = max_date - timedelta(days=90)  # Default to last 90 days
if 'date_end' not in st.session_state:
    st.session_state.date_end = max_date

# Date range selector
date_col1, date_col2 = st.sidebar.columns(2)

with date_col1:
    start_date = st.date_input(
        "From",
        value=st.session_state.date_start,
        min_value=min_date,
        max_value=max_date,
        key="date_start_input"
    )

with date_col2:
    end_date = st.date_input(
        "To", 
        value=st.session_state.date_end,
        min_value=min_date,
        max_value=max_date,
        key="date_end_input"
    )

# Update session state when dates change
if start_date != st.session_state.date_start:
    st.session_state.date_start = start_date
if end_date != st.session_state.date_end:
    st.session_state.date_end = end_date

# Alternative: Date Range Slider (uncomment to use instead)
# st.sidebar.markdown("**Or use slider:**")
# date_range = st.sidebar.slider(
#     "Select Date Range",
#     min_value=min_date,
#     max_value=max_date,
#     value=(st.session_state.date_start, st.session_state.date_end),
#     format="YYYY-MM-DD",
#     key="date_range_slider"
# )
# start_date, end_date = date_range

# Apply date filtering
df_filtered = df[
    (df['sale_date'].dt.date >= start_date) & 
    (df['sale_date'].dt.date <= end_date)
].copy()

# Display current selection
st.sidebar.info(f"📊 **Selected Period:**\n{start_date} to {end_date}\n\n**Records:** {len(df_filtered):,}")

# Clear All Filters button (updated)
if st.sidebar.button("Clear All Filters"):
    # Reset dates to default
    if st.session_state.date_start != (max_date - timedelta(days=90)):
        st.session_state.date_start = max_date - timedelta(days=90)
    if st.session_state.date_end != max_date:
        st.session_state.date_end = max_date
    
    # Reset other filters
    if 'customer_filter' in st.session_state and st.session_state.customer_filter != []:
        st.session_state.customer_filter = []
    if 'category_filter' in st.session_state and st.session_state.category_filter != 'All':
        st.session_state.category_filter = 'All'
    if 'region_filter' in st.session_state and st.session_state.region_filter != 'All':
        st.session_state.region_filter = 'All'
    if 'product_filter' in st.session_state and st.session_state.product_filter != 'All':
        st.session_state.product_filter = 'All'
    if 'search_input' in st.session_state and st.session_state.search_input != '':
        st.session_state.search_input = ''
    
    st.rerun()

# Rest of your filters (unchanged)
customer_options = sorted(df_filtered['customer_name'].unique())
selected_customers = st.sidebar.multiselect('Select Customers', customer_options, default=[], key='customer_filter')

category_options = sorted(df_filtered['customer_category'].unique())
selected_categories = st.sidebar.selectbox('Select Customer Category', ['All'] + list(category_options), key='category_filter')

region_options = sorted(df_filtered['warehouse_region'].unique())
selected_region = st.sidebar.selectbox('Select Region', ['All'] + list(region_options), key='region_filter')

product_options = sorted(df_filtered['product_name'].unique())
selected_product = st.sidebar.selectbox('Select Product', ['All'] + list(product_options), key='product_filter')

# Apply additional filters
if selected_customers:
    df_filtered = df_filtered[df_filtered['customer_name'].isin(selected_customers)]

if selected_categories != 'All':
    df_filtered = df_filtered[df_filtered['customer_category'] == selected_categories]

if selected_region != 'All':
    df_filtered = df_filtered[df_filtered['warehouse_region'] == selected_region]

if selected_product != 'All':
    df_filtered = df_filtered[df_filtered['product_name'] == selected_product]

# Search functionality
search_value = st.text_input("🔍 Enter Customer Name:", key='search_input')
if search_value:
    df_filtered = df_filtered[df_filtered['customer_name'].str.contains(search_value, case=False)]

# Display final filtering results
st.sidebar.markdown("---")
st.sidebar.metric("Filtered Records", len(df_filtered))
st.sidebar.metric("Total Revenue", f"${df_filtered['sale_amount'].sum():,.0f}")