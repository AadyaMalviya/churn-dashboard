import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Bank Customer Churn - Live Analytics", layout="wide")
st.title("Bank Customer Churn - Live Analytics")
st.markdown("Upload your Excel file to see live churn analytics")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx", "xls", "csv"])

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file, sheet_name="Clean Data")

    st.success(f"File uploaded: {uploaded_file.name} | Rows: {len(df)}")

    st.sidebar.header("Live Filters")
    if "Geography" in df.columns:
        geo = st.sidebar.multiselect("Geography", df["Geography"].unique(), default=list(df["Geography"].unique()))
        df = df[df["Geography"].isin(geo)]
    if "Gender" in df.columns:
        gender = st.sidebar.multiselect("Gender", df["Gender"].unique(), default=list(df["Gender"].unique()))
        df = df[df["Gender"].isin(gender)]
    if "CreditScore" in df.columns:
        score = st.sidebar.slider("Credit Score", int(df["CreditScore"].min()), int(df["CreditScore"].max()), (int(df["CreditScore"].min()), int(df["CreditScore"].max())))
        df = df[(df["CreditScore"] >= score[0]) & (df["CreditScore"] <= score[1])]

    total = len(df)
    churned = int(df["Exited"].sum()) if "Exited" in df.columns else 0
    churn_rate = round(churned/total*100, 2) if total>0 else 0
    active = total - churned
    high_risk = 0
    if "CreditScore" in df.columns and "IsActiveMember" in df.columns:
        high_risk = int(((df["CreditScore"] < 600) | (df["IsActiveMember"]==0)).sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Customers", f"{total:,}")
    c2.metric("Churned Customers", f"{churned:,}")
    c3.metric("Churn Rate", f"{churn_rate}%")
    c4.metric("High Risk Customers", f"{high_risk:,}")

    col1, col2 = st.columns(2)
    if "Geography" in df.columns and "Exited" in df.columns:
        with col1:
            st.subheader("Churn by Geography")
            g = df.groupby("Geography")["Exited"].sum().reset_index()
            st.plotly_chart(px.bar(g, x="Geography", y="Exited", color="Geography"), use_container_width=True)
    if "Gender" in df.columns and "Exited" in df.columns:
        with col2:
            st.subheader("Churn by Gender")
            g2 = df.groupby("Gender")["Exited"].sum().reset_index()
            st.plotly_chart(px.pie(g2, names="Gender", values="Exited"), use_container_width=True)

    if "Age" in df.columns:
        st.subheader("Age Distribution")
        st.plotly_chart(px.histogram(df, x="Age", color="Exited" if "Exited" in df.columns else None), use_container_width=True)

    st.subheader("Full Data Preview")
    st.dataframe(df, use_container_width=True)

else:
    st.info("Please upload Bank_Retention_Project.xlsx to start")
