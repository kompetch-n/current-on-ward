import streamlit as st
import pandas as pd

st.set_page_config(page_title="Excel Reader", layout="wide")

st.title("📄 Excel Reader")

uploaded_file = st.file_uploader(
    "เลือกไฟล์ Excel",
    type=["xls", "xlsx"]
)

if uploaded_file is not None:
    # อ่านไฟล์ Excel
    df = pd.read_excel(uploaded_file)

    st.success(f"อ่านข้อมูลสำเร็จ จำนวน {len(df)} แถว")

    # แสดงข้อมูล
    st.dataframe(df, use_container_width=True)

    # แสดงข้อมูลเบื้องต้น
    st.subheader("ข้อมูลเบื้องต้น")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Rows", df.shape[0])

    with col2:
        st.metric("Columns", df.shape[1])

    with col3:
        st.metric("Missing Values", df.isna().sum().sum())

    # รายชื่อคอลัมน์
    st.subheader("Columns")
    st.write(df.columns.tolist())