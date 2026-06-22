import streamlit as st
import pandas as pd
import plotly.express as px

# ตั้งค่าหน้าจอเป็นแบบ Wide
st.set_page_config(page_title="Healthcare Dashboard", layout="wide", page_icon="🏥")

st.title("🏥 Healthcare Admission & Financial Dashboard")
st.markdown("---")

# ส่วนอัปโหลดไฟล์
uploaded_file = st.file_uploader(
    "อัปโหลดไฟล์ข้อมูลผู้ป่วย (Excel)",
    type=["xls", "xlsx"]
)

if uploaded_file is not None:
    try:
        # อ่านไฟล์ Excel
        df = pd.read_excel(uploaded_file)
        st.success(f"นำเข้าข้อมูลสำเร็จ! พบข้อมูลทั้งหมด {len(df)} รายการ")
        
        # --- PREPROCESSING (ปรับประเภทข้อมูลให้คำนวณได้สะดวก) ---
        # แปลงคอลัมน์การเงินให้เป็นตัวเลข (ลบ comma ออกถ้ามี)
        financial_cols = ['Deposit', 'Amount', 'Discount', 'Net Balance']
        for col in financial_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)
        
        if 'Age' in df.columns:
            df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

        # --- SECTION 1: KEY METRICS ---
        st.subheader("📊 ตัวชี้วัดสำคัญ (Key Metrics)")
        m1, m2, m3, m4 = st.columns(4)
        
        with m1:
            total_patients = len(df)
            st.metric("จำนวนผู้ป่วยทั้งหมด", f"{total_patients:,} ราย")
        with m2:
            total_amount = df['Amount'].sum() if 'Amount' in df.columns else 0
            st.metric("ยอดค่ารักษาทั้งหมด (Amount)", f"฿{total_amount:,.2f}")
        with m3:
            total_net = df['Net Balance'].sum() if 'Net Balance' in df.columns else 0
            st.metric("ยอดคงเหลือสุทธิ (Net Balance)", f"฿{total_net:,.2f}")
        with m4:
            avg_age = df['Age'].mean() if 'Age' in df.columns else 0
            st.metric("อายุเฉลี่ยผู้ป่วย", f"{avg_age:.1f} ปี")
            
        st.markdown("---")

        # --- SECTION 2: FILTERS & CHARTS ---
        st.subheader("📈 การวิเคราะห์ข้อมูล (Visualizations)")
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            # 1. กราฟแยกตาม Ward (เช่น CCU vs ICU)
            if 'Ward' in df.columns:
                st.markdown("**จำนวนผู้ป่วยแยกตาม Ward**")
                ward_counts = df['Ward'].value_counts().reset_index()
                ward_counts.columns = ['Ward', 'Count']
                fig_ward = px.pie(ward_counts, values='Count', names='Ward', hole=0.4,
                                  color_discrete_sequence=px.colors.qualitative.Pastel)
                st.plotly_chart(fig_ward, use_container_width=True)
                
            # 2. กราฟช่วงอายุผู้ป่วย
            if 'Age' in df.columns:
                st.markdown("**การกระจายตัวของอายุผู้ป่วย (Age Distribution)**")
                fig_age = px.histogram(df, x='Age', nbins=10, 
                                       labels={'Age': 'อายุ (ปี)', 'count': 'จำนวนคน'},
                                       color_discrete_sequence=['#4A90E2'])
                st.plotly_chart(fig_age, use_container_width=True)

        with col_right:
            # 3. ยอดค่าใช้จ่ายแยกตาม Ward
            if 'Ward' in df.columns and 'Amount' in df.columns:
                st.markdown("**ยอดค่ารักษาพยาบาลแยกตาม Ward**")
                ward_amount = df.groupby('Ward')['Amount'].sum().reset_index()
                fig_amount = px.bar(ward_amount, x='Ward', y='Amount', 
                                    text_auto=',.2f', title="Total Amount by Ward",
                                    color='Ward', color_discrete_sequence=px.colors.qualitative.Set2)
                st.plotly_chart(fig_amount, use_container_width=True)
                
            # 4. สัญชาติของผู้ป่วย
            if 'Nationality' in df.columns:
                st.markdown("**สัดส่วนสัญชาติของผู้ป่วย**")
                nat_counts = df['Nationality'].value_counts().reset_index()
                nat_counts.columns = ['Nationality', 'Count']
                fig_nat = px.bar(nat_counts, x='Count', y='Nationality', orientation='h',
                                 color='Nationality', color_discrete_sequence=px.colors.qualitative.Safe)
                st.plotly_chart(fig_nat, use_container_width=True)

        st.markdown("---")

        # --- SECTION 3: DATA TABLE & SEARCH ---
        st.subheader("📋 ตารางข้อมูลผู้ป่วยทั้งหมด")
        
        # ตัวกรองข้อมูลด่วน (Filter)
        if 'Ward' in df.columns:
            wards = ['All'] + df['Ward'].unique().tolist()
            selected_ward = st.selectbox("เลือกดูเฉพาะ Ward:", wards)
            if selected_ward != 'All':
                filtered_df = df[df['Ward'] == selected_ward]
            else:
                filtered_df = df
        else:
            filtered_df = df
            
        # แสดงตารางข้อมูลแบบ Interactive
        st.dataframe(filtered_df, use_container_width=True)

    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการประมวลผลไฟล์: {e}")
        st.info("กรุณาตรวจสอบว่าหัวคอลัมน์ใน Excel ตรงกับมาตรฐาน เช่น Ward, DOB, Age, Amount, Net Balance")