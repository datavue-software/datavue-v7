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

def load_css(f):
    with open(f, 'r') as file:
        st.html(f"<style>{file.read()}</style>") # , unsafe_allow_html=True)

load_css('css_test.css')

# Page configuration

# Custom CSS for styled metrics
st.html("""
    <style>
        div[data-testid="stMetric"] {
        /* Your existing styles */
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: 2px solid #5a67d8;
        border-radius: 16px;
        padding: 2rem 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);        
        /* Layout */
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.5rem;
        min-height: 150px;        

        /* Smooth transition for the expansion */          
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);        
        /* Prevent layout shift by reserving space for delta */
        overflow: hidden;           }

        /* Hide delta by default - make it invisible but keep space */
        div[data-testid="stMetricDelta"] {
            opacity: 0;
            transform: translateY(10px) scale(0.8);
            transition: all 0.3s ease;
            height: 0;
            margin: 0;
        }

        /* On HOVER: expand card and reveal delta */
        div[data-testid="stMetric"]:hover {
            transform: scale(1.02); /* 5% bigger */
            min-height: 180px; /* Slightly taller */
            padding: 2.5rem 1.5rem; /* More padding */
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
        }

        div.stColumn:nth-child(-n+4) div[data-testid="stMetric"] * {
            color: white !important;
        }

        div[data-testid="stMetric"]:hover div[data-testid="stMetricDelta"] {
            opacity: 1;
            transform: translateY(0) scale(1);
            height: auto;
            margin: 0.25rem 0;
        }
    </style>        
""")
# transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
df = pd.read_csv('partial_csv.csv')

col1, col2, col3, col4 = st.columns(4)

total_revenue = df['sale_amount'].sum()
avg_order_size = df['final_tons_sold'].mean()
total_volume = df['final_tons_sold'].sum()
total_customers = df['customer_name'].nunique()

with col1:
    st.metric("Total Revenue", value=f"${total_revenue:,.0f}", delta=-5)
with col2:
    st.metric("Total Volume (Tons)", f"{total_volume:,.0f}")
with col3:
    st.metric("Avg Order Size (Tons)", f"{avg_order_size:.1f}")
with col4:
    st.metric("Total Customers", total_customers)