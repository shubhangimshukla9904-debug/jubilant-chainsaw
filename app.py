import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(layout="wide", page_title="Commodity Correlation Dashboard")

st.sidebar.title("📊 Correlation Analysis")

uploaded_files = st.sidebar.file_uploader(
    "Upload Commodity CSVs",
    type=["csv"],
    accept_multiple_files=True
)

window = st.sidebar.slider("Rolling Window (Days)", 5, 120, 30)
run = st.sidebar.button("Run Analysis")

def process_file(file):
    df = pd.read_csv(file)
    df.columns = [col.lower() for col in df.columns]

    if "date" not in df.columns or "close" not in df.columns:
        st.error(f"{file.name} must contain 'Date' and 'Close'")
        return None

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    name = file.name.replace(".csv", "")
    df = df[["date", "close"]].rename(columns={"close": name})
    return df

if uploaded_files and run:
    dfs = []
    for file in uploaded_files:
        df = process_file(file)
        if df is not None:
            dfs.append(df)

    if len(dfs) < 2:
        st.warning("Upload at least 2 commodities")
        st.stop()

    data = dfs[0]
    for df in dfs[1:]:
        data = pd.merge(data, df, on="date", how="inner")

    data.set_index("date", inplace=True)

    st.subheader("Aligned Data")
    st.dataframe(data.tail())

    st.subheader("Correlation Matrix")
    corr = data.corr()

    fig, ax = plt.subplots()
    sns.heatmap(corr, annot=True, cmap="RdYlGn", ax=ax)
    st.pyplot(fig)

    st.subheader("Rolling Correlation")
    cols = data.columns.tolist()

    col1 = st.selectbox("Commodity 1", cols)
    col2 = st.selectbox("Commodity 2", cols, index=1)

    rolling_corr = data[col1].rolling(window).corr(data[col2])

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=rolling_corr.index,
        y=rolling_corr,
        mode="lines",
        name=f"{col1} vs {col2}"
    ))

    fig.update_layout(
        template="plotly_dark",
        xaxis_title="Date",
        yaxis_title="Correlation",
        yaxis=dict(range=[-1, 1]),
        xaxis=dict(rangeslider=dict(visible=True))
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Upload CSV files and click Run Analysis")
