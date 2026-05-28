import streamlit as st
import sqlite3
import pandas as pd

st.title("💳 Fraud Detection Dashboard")

conn = sqlite3.connect("fraud.db")
df = pd.read_sql("SELECT * FROM transactions", conn)

st.write("### Transactions")
st.dataframe(df)

if not df.empty:
    st.write("### Risk Score Trend")
    st.line_chart(df["risk_score"])

    st.write("### Fraud Count")
    st.bar_chart(df["fraud"].value_counts())
else:
    st.write("No data available. Run API first.")