import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pickle
import os
import css_renderer

st.set_page_config(page_title="Maize Distribution Analytics", layout="wide")

df = pd.read_csv('partial_csv.csv')

df['sale_date'] = pd.to_datetime(df['sale_date'])
df['year'] = df['sale_date'].dt.year
df['month'] = df['sale_date'].dt.month

df_filtered = df.copy()

latest_date = df['sale_date'].max()

all_year_options = sorted(df['year'].unique())[-1:]

st.sidebar.title("Filters")

# Clear All Filters button
if st.sidebar.button("Clear All Filters"):

    if st.session_state.year_filter != all_year_options:  # Default to the latest year
        st.session_state.year_filter = all_year_options

    if st.session_state.month_filter != 'All':
        st.session_state.month_filter = 'All' # Reset to 'All' for month filter
    
    if st.session_state.customer_filter != []:
        st.session_state.customer_filter = [] # Reset to empty list for customer filter

    if st.session_state.category_filter != 'All': #
        st.session_state.category_filter = 'All' #  Reset to 'All' for category filter
    
    if st.session_state.region_filter != 'All':
        st.session_state.region_filter = 'All'  # Reset to 'All' for region filter
    
    if st.session_state.product_filter != 'All':
        st.session_state.product_filter = 'All' # Reset to 'All' for product filter     

    if st.session_state['search_input'] != '':
        st.session_state['search_input'] = ''  # Reset search input

    st.rerun()
 
# Date filters with two columns
filter_col1, filter_col2 = st.sidebar.columns(2)

with filter_col1:
    year_options = sorted(df['year'].unique())
    selected_years = st.multiselect('Select Years', year_options, default=year_options[-1:], key='year_filter')
    
# print((selected_years))
with filter_col2:
    month_options = list(range(1, 13))
    month_names = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun', 
                  7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
    month_options_named = [month_names[m] for m in month_options]
    selected_month = st.selectbox('Select Month', ['All'] + month_options_named, key='month_filter')

# Other filters
customer_options = sorted(df['customer_name'].unique())
selected_customers = st.sidebar.multiselect('Select Customers', customer_options, default=[], key='customer_filter')

category_options = sorted(df['customer_category'].unique())
selected_categories = st.sidebar.selectbox('Select Customer Category', ['All'] + list(category_options), key='category_filter')

region_options = sorted(df['warehouse_region'].unique())
selected_region = st.sidebar.selectbox('Select Region', ['All'] + list(region_options), key='region_filter')

product_options = sorted(df['product_name'].unique())
selected_product = st.sidebar.selectbox('Select Product', ['All'] + list(product_options), key='product_filter')


search_value = st.text_input(f"Enter Customer Name:", key='search_input')
