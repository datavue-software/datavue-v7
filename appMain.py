import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pickle
import os
import css_renderer
import historical_dummy_data_generator

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

# Page configuration
st.set_page_config(page_title="Maize Distribution Analytics", layout="wide")

css_file = "css_app.txt"

css_script = css_renderer.CSSRenderer.return_css_as_text(css_file)

st.markdown(css_script, unsafe_allow_html=True)


df = pd.read_csv('partial_csv.csv')
df['sale_date'] = pd.to_datetime(df['sale_date'])
df['year'] = df['sale_date'].dt.year
df['month'] = df['sale_date'].dt.month

# Dashboard header
st.title("🌽 Maize Distribution Analytics")
st.subheader("Basic Insights Dashboard")
st.markdown("---")

# Sidebar filters
st.sidebar.title("Filters")

all_year_options = sorted(df['year'].unique())[-1:]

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
selected_categories = st.sidebar.selectbox('Select Customer Category', 
                                         ['All'] + list(category_options), key='category_filter')

region_options = sorted(df['warehouse_region'].unique())
selected_region = st.sidebar.selectbox('Select Region', ['All'] + list(region_options), key='region_filter')

product_options = sorted(df['product_name'].unique())
selected_product = st.sidebar.selectbox('Select Product', ['All'] + list(product_options), key='product_filter')


# Filter logic
mask = df['year'].isin(selected_years)

if selected_month != 'All':
    selected_month_num = list(month_names.keys())[list(month_names.values()).index(selected_month)]
    mask = mask & (df['month'] == selected_month_num)

if selected_customers:
    mask = mask & df['customer_name'].isin(selected_customers)
if selected_categories != 'All':
    mask = mask & (df['customer_category'] == selected_categories)
if selected_region != 'All':
    mask = mask & (df['warehouse_region'] == selected_region)
if selected_product != 'All':
    mask = mask & (df['product_name'] == selected_product)

df_filtered = df[mask]

col1, col2, col3, col4 = st.columns(4)

total_revenue = df_filtered['sale_amount'].sum()
avg_order_size = df_filtered['final_tons_sold'].mean()
total_volume = df_filtered['final_tons_sold'].sum()
total_customers = df_filtered['customer_name'].nunique()

with col1:
    st.metric("Total Revenue", f"${total_revenue:,.0f}")
with col2:
    st.metric("Total Volume (Tons)", f"{total_volume:,.0f}")
with col3:
    st.metric("Avg Order Size (Tons)", f"{avg_order_size:.1f}")
with col4:
    st.metric("total_customers", total_customers)

# Add spacing after metrics
st.markdown("---")


# Revenue Trend - Direct styling approach
st.subheader("📈 Revenue Trend")

monthly_revenue = df_filtered.groupby(df_filtered['sale_date'].dt.strftime('%Y-%m'))[['sale_amount']].sum().reset_index()

# Create enhanced chart with gradient and better styling
fig_revenue = go.Figure()

# Add area fill under the line for visual impact
fig_revenue.add_trace(go.Scatter(
    x=monthly_revenue['sale_date'],
    y=monthly_revenue['sale_amount'],
    mode='lines+markers',
    name='Revenue',
    line=dict(
        color='#FF6B35',  # Vibrant orange-red for contrast
        width=4,
        shape='spline'  # Smooth curves
    ),
    marker=dict(
        size=12, 
        color='#FF6B35',
        line=dict(color='white', width=2),
        symbol='circle'
    ),
    fill='tonexty',
    fillcolor='rgba(255, 107, 53, 0.1)',  # Light fill under line
    hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
))

# Add invisible trace at y=0 for area fill
fig_revenue.add_trace(go.Scatter(
    x=monthly_revenue['sale_date'],
    y=[0] * len(monthly_revenue),
    mode='lines',
    line=dict(color='rgba(0,0,0,0)'),
    showlegend=False,
    hoverinfo='skip'
))

# Add value annotations on peaks
max_revenue_idx = monthly_revenue['sale_amount'].idxmax()
max_revenue_point = monthly_revenue.iloc[max_revenue_idx]

fig_revenue.add_annotation(
    x=max_revenue_point['sale_date'],
    y=max_revenue_point['sale_amount'],
    text=f"Peak: ${max_revenue_point['sale_amount']:,.0f}",
    showarrow=True,
    arrowhead=2,
    arrowcolor='#1F2B3A',
    arrowwidth=2,
    bgcolor='#1F2B3A',
    bordercolor='#FF6B35',
    borderwidth=2,
    font=dict(color='white', size=12, family='Segoe UI')
)

fig_revenue.update_layout(
    title=dict(
        text='Monthly Revenue Performance',
        font=dict(size=20, color='#1F2B3A', family='Segoe UI'),
        x=0.02
    ),
    xaxis=dict(
        title=dict(text='Period', font=dict(size=14, color='#1F2B3A')),
        tickfont=dict(size=12, color='#1F2B3A'),
        gridcolor='rgba(31, 43, 58, 0.1)',
        linecolor='#1F2B3A',
        showgrid=True
    ),
    yaxis=dict(
        title=dict(text='Revenue ($)', font=dict(size=14, color='#1F2B3A')),
        tickfont=dict(size=12, color='#1F2B3A'),
        tickformat='$,.0f',
        gridcolor='rgba(31, 43, 58, 0.1)',
        linecolor='#1F2B3A',
        showgrid=True
    ),
    plot_bgcolor='rgba(65, 143, 222, 0.05)',
    paper_bgcolor='rgba(244, 246, 251, 0.9)',
    height=500,
    margin=dict(t=60, r=20, l=60, b=40),
    font=dict(family="Segoe UI", size=12, color="#1F2B3A"),
    hoverlabel=dict(
        bgcolor="#1F2B3A",
        font_size=14,
        font_family="Segoe UI",
        font_color="white",
        bordercolor='#FF6B35'
    ),
    showlegend=False
)

# Add CSS that directly targets the chart after it's rendered
st.markdown("""
<style>
/* Target all Plotly charts directly */
.js-plotly-plot, .plot-container {
    border-radius: 20px !important;
    box-shadow: 0 8px 25px rgba(31, 43, 58, 0.12) !important;
    overflow: hidden !important;
    background: rgba(244, 246, 251, 0.9) !important;
    border: 1px solid rgba(65, 143, 222, 0.15) !important;
    margin: 10px 0 !important;
}

/* Target the SVG inside the chart */
.main-svg {
    border-radius: 20px !important;
}

/* Add some spacing around charts */
div[data-testid="metric-container"] {
    margin-bottom: 20px;
}

/* Ensure the chart background is properly styled */
.plotly {
    border-radius: 20px !important;
    overflow: hidden !important;
}
</style>
""", unsafe_allow_html=True)

# Display the chart without any wrapper
st.plotly_chart(fig_revenue, use_container_width=True)

# Add a small delay to ensure the chart is rendered before applying JavaScript
st.markdown("""
<script>
setTimeout(function() {
    // Find all plotly charts and apply styling
    const charts = document.querySelectorAll('.js-plotly-plot');
    charts.forEach(chart => {
        chart.style.borderRadius = '20px';
        chart.style.overflow = 'hidden';
        chart.style.boxShadow = '0 8px 25px rgba(31, 43, 58, 0.12)';
        chart.style.border = '1px solid rgba(65, 143, 222, 0.15)';
        chart.style.background = 'rgba(244, 246, 251, 0.9)';
        chart.style.margin = '10px 0';
    });
}, 500);
</script>
""", unsafe_allow_html=True)

st.markdown("---")
# st.subheader("📊 Chart Section")

# Enhanced styling for pie charts
st.markdown("""
<style>
/* Style pie charts to match theme */
.pie-chart-container .js-plotly-plot,
.pie-chart-container .plot-container {
    background: rgba(244, 246, 251, 0.9) !important;
    box-shadow: 0 6px 20px rgba(31, 43, 58, 0.1) !important;
    border: 1px solid rgba(65, 143, 222, 0.15) !important;
    margin: 10px 0 !important;
}

.pie-chart-container .main-svg {
    background: rgba(244, 246, 251, 0.9) !important;
}
</style>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("🥧 Product Mix")
    product_mix = df_filtered.groupby('product_name')['final_tons_sold'].sum().reset_index()
    
    fig_product = px.pie(
        product_mix, 
        values='final_tons_sold', 
        names='product_name',
        title='Sales Volume by Product Type',
        height=450,
        color_discrete_sequence=['#FF6B35', '#418FDE', '#1F2B3A', '#F4F6FB', '#E0E7F1', '#8BB8E8']
    )
    
    fig_product.update_layout(
        title=dict(
            text='Sales Volume by Product Type',
            font=dict(size=18, color='#1F2B3A', family='Segoe UI'),
            x=0.5
        ),
        plot_bgcolor='rgba(244, 246, 251, 0.9)',
        paper_bgcolor='rgba(244, 246, 251, 0.9)',
        font=dict(family="Segoe UI", size=12, color="#1F2B3A"),
        margin=dict(t=60, r=40, l=40, b=40),
        hoverlabel=dict(
            bgcolor="#1F2B3A",
            font_size=13,
            font_family="Segoe UI",
            font_color="white"
        ),
        legend=dict(
            font=dict(color='#1F2B3A', size=11),
            bgcolor='rgba(244, 246, 251, 0.8)',
            bordercolor='rgba(65, 143, 222, 0.2)',
            borderwidth=1
        )
    )
    
    fig_product.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont_size=11,
        textfont_color='white',
        marker=dict(line=dict(color='white', width=2))
    )
    
    # Add container class for styling
    st.markdown('<div class="pie-chart-container">', unsafe_allow_html=True)
    st.plotly_chart(fig_product, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.subheader("👥 Customer Category Distribution")
    category_dist = df_filtered.groupby('customer_category')['sale_amount'].sum().reset_index()
    
    fig_category = px.pie(
        category_dist, 
        values='sale_amount', 
        names='customer_category',
        title='Revenue by Customer Category',
        height=450,
        color_discrete_sequence=['#418FDE', '#FF6B35', '#1F2B3A', '#8BB8E8', '#F4F6FB', '#E0E7F1']
    )
    
    fig_category.update_layout(
        title=dict(
            text='Revenue by Customer Category',
            font=dict(size=18, color='#1F2B3A', family='Segoe UI'),
            x=0.5
        ),
        plot_bgcolor='rgba(244, 246, 251, 0.9)',
        paper_bgcolor='rgba(244, 246, 251, 0.9)',
        font=dict(family="Segoe UI", size=12, color="#1F2B3A"),
        margin=dict(t=60, r=40, l=40, b=40),
        hoverlabel=dict(
            bgcolor="#1F2B3A",
            font_size=13,
            font_family="Segoe UI",
            font_color="white"
        ),
        legend=dict(
            font=dict(color='#1F2B3A', size=11),
            bgcolor='rgba(244, 246, 251, 0.8)',
            bordercolor='rgba(65, 143, 222, 0.2)',
            borderwidth=1
        )
    )
    
    fig_category.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont_size=11,
        textfont_color='white',
        marker=dict(line=dict(color='white', width=2)),
        hovertemplate='<b>%{label}</b><br>Revenue: $%{value:,.0f}<br>Percentage: %{percent}<extra></extra>'
    )
    
    # Add container class for styling
    st.markdown('<div class="pie-chart-container">', unsafe_allow_html=True)
    st.plotly_chart(fig_category, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)


# # Search feature
# st.markdown("---")
# st.subheader("🔍 Search by Customer Name")

# search_value = st.text_input(f"Enter Customer Name:", key='search_input')

# if search_value:
#     df_filtered = df_filtered[df_filtered['customer_name'].str.contains(search_value, case=False)]

# # Customer table with filtered data
# st.markdown("---")
# st.subheader("Full Data Table")

# # Create filtered customer table using the same filtered dataset
# customer_table = df_filtered.groupby(['customer_name', 'customer_category', 'warehouse_region']).\
#     agg({
#         'sale_amount': 'sum',
#         'final_tons_sold': 'sum'
#     }).reset_index()

# customer_table = customer_table.sort_values('sale_amount', ascending=False)
# customer_table['sale_amount'] = customer_table['sale_amount'].round(2)
# customer_table['final_tons_sold'] = customer_table['final_tons_sold'].round(2)

# # Format revenue as currency
# customer_table['sale_amount'] = customer_table['sale_amount'].apply(lambda x: f"${x:,.2f}")

# # Rename columns for better presentation
# customer_table.columns = ['Customer Name', 'Category', 'Region', 'Revenue', 'Volume (Tons)']

# st.dataframe(
#     customer_table.style\
#     .apply(lambda x: ['background-color: #ffffff' if i % 2 == 0 else 'background-color: #dbe7f3' for i in range(len(x))], axis=1)\
#     .set_table_styles([
#         {'selector': 'th', 'props': [('background-color', '#418FDE'), ('color', 'white'), ('font-weight', 'bold')]},
#         {'selector': 'thead th:first-child', 'props': [('background-color', '#418FDE'), ('color', 'white')]},
#         {'selector': 'td:first-child', 'props': [('font-weight', 'bold')]}
#     ]),
#     use_container_width=True # e6eef8
# )

# # Add a note about the data
# st.sidebar.markdown("---")
# st.sidebar.markdown("ℹ️ **Note:** This dashboard uses dummy data for demonstration purposes.")