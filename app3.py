import streamlit as st
import pandas as pd

st.set_page_config(page_title="Excel Dashboard", layout="wide")

st.title("📊 Excel Dashboard")

uploaded_file = st.file_uploader(
    "เลือกไฟล์ Excel",
    type=["xls", "xlsx"]
)

if uploaded_file is not None:

    # อ่านไฟล์
    df = pd.read_excel(uploaded_file)

    st.success(f"อ่านข้อมูลสำเร็จ จำนวน {len(df):,} แถว")

    # ======================
    # Dashboard Summary
    # ======================
    st.subheader("📌 Dashboard")

    total_rows = len(df)
    total_cols = len(df.columns)
    missing_values = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Rows", f"{total_rows:,}")
    col2.metric("Columns", total_cols)
    col3.metric("Missing", f"{missing_values:,}")
    col4.metric("Duplicates", f"{duplicate_rows:,}")

    # ======================
    # Data Preview
    # ======================
    st.subheader("📄 Data Preview")
    st.dataframe(df, use_container_width=True)

    # ======================
    # Column Information
    # ======================
    st.subheader("📋 Column Information")

    column_info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str),
        "Missing": df.isna().sum().values,
        "Unique Values": [df[col].nunique() for col in df.columns]
    })

    st.dataframe(column_info, use_container_width=True)

    # ======================
    # Missing Values Chart
    # ======================
    st.subheader("📉 Missing Values by Column")

    missing_df = (
        df.isna()
        .sum()
        .reset_index()
    )

    missing_df.columns = ["Column", "Missing"]

    missing_df = missing_df[
        missing_df["Missing"] > 0
    ].sort_values(
        "Missing",
        ascending=False
    )

    if len(missing_df) > 0:
        st.bar_chart(
            missing_df.set_index("Column")
        )
    else:
        st.success("ไม่มี Missing Value")

    # ======================
    # Numeric Analysis
    # ======================
    numeric_cols = df.select_dtypes(
        include=["number"]
    ).columns

    if len(numeric_cols) > 0:

        st.subheader("📈 Numeric Statistics")

        st.dataframe(
            df[numeric_cols].describe().T,
            use_container_width=True
        )

        selected_col = st.selectbox(
            "เลือกคอลัมน์ตัวเลข",
            numeric_cols
        )

        st.write(f"Distribution: {selected_col}")

        st.bar_chart(
            df[selected_col]
            .value_counts()
            .sort_index()
        )

    # ======================
    # Category Analysis
    # ======================
    object_cols = df.select_dtypes(
        include=["object"]
    ).columns

    if len(object_cols) > 0:

        st.subheader("📊 Category Analysis")

        selected_cat = st.selectbox(
            "เลือกคอลัมน์ข้อความ",
            object_cols
        )

        top_values = (
            df[selected_cat]
            .astype(str)
            .value_counts()
            .head(20)
        )

        st.bar_chart(top_values)

    # ======================
    # Dataset Summary
    # ======================
    st.subheader("📝 Dataset Summary")

    st.write(f"จำนวนแถว: {total_rows:,}")
    st.write(f"จำนวนคอลัมน์: {total_cols}")
    st.write(f"Missing Values: {missing_values:,}")
    st.write(f"Duplicate Rows: {duplicate_rows:,}")

    st.subheader("Columns")
    st.write(df.columns.tolist())