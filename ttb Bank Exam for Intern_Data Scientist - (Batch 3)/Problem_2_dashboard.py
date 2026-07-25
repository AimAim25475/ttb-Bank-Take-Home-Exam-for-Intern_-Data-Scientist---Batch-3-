import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Marketing Campaign Dashboard", layout="wide")

# cache ไว้ไม่ต้องโหลดไฟล์ใหม่ทุกครั้งที่ขยับ filter
@st.cache_data
def load_data():
    # dataset เดียวกับที่ใช้ใน Problem_1_Analysis.ipynb
    df = pd.read_csv("data/datascience-full.csv", sep=";")
    df.columns = df.columns.str.strip()
    df["conversion"] = df["y"].apply(lambda x: 1 if x == "yes" else 0)

    # แบ่งช่วงอายุไว้ใช้ filter/เปรียบเทียบ segment
    bins = [18, 25, 35, 45, 55, 65, 100]
    age_labels = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    df["age_group"] = pd.cut(df["age"], bins=bins, labels=age_labels, right=False)
    return df

df = load_data()

st.sidebar.header("Filter Customer Segments")

job_options = sorted(df["job"].unique().tolist())
selected_jobs = st.sidebar.multiselect("Job Type", job_options, default=job_options)

education_options = sorted(df["education"].unique().tolist())
selected_education = st.sidebar.multiselect("Education", education_options, default=education_options)

month_order = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
month_options = [m for m in month_order if m in df["month"].unique()]
selected_months = st.sidebar.multiselect("Month Contacted", month_options, default=month_options)

poutcome_options = sorted(df["poutcome"].unique().tolist())
selected_poutcome = st.sidebar.multiselect("Previous Campaign Outcome", poutcome_options, default=poutcome_options)

min_age, max_age = int(df["age"].min()), int(df["age"].max())
selected_age = st.sidebar.slider("Age Range", min_age, max_age, (min_age, max_age))

filtered_df = df[
    (df["job"].isin(selected_jobs))
    & (df["education"].isin(selected_education))
    & (df["month"].isin(selected_months))
    & (df["poutcome"].isin(selected_poutcome))
    & (df["age"] >= selected_age[0])
    & (df["age"] <= selected_age[1])
]

st.title("Marketing Campaign Conversion Dashboard")
st.markdown("สำรวจข้อมูลลูกค้าตาม segment เพื่อวางแผนแคมเปญ (อ้างอิงจาก Problem 1)")

# KPI แถวบน
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
total_contacts = len(filtered_df)
conversions = filtered_df["conversion"].sum()
conversion_rate = (conversions / total_contacts * 100) if total_contacts > 0 else 0
avg_duration = filtered_df["duration"].mean() if total_contacts > 0 else 0

kpi1.metric("Total Customers Reached", f"{total_contacts:,}")
kpi2.metric("Total Conversions (Subscribed)", f"{conversions:,}")
kpi3.metric("Conversion Rate", f"{conversion_rate:.2f}%")
kpi4.metric("Avg. Call Duration (sec)", f"{avg_duration:.0f}")

st.divider()

# กราฟ
col1, col2 = st.columns(2)

with col1:
    st.subheader("Conversion Rate by Job Type")
    job_conv = filtered_df.groupby("job", as_index=False)["conversion"].mean()
    job_conv["conversion"] = job_conv["conversion"] * 100
    job_conv = job_conv.sort_values("conversion", ascending=False)

    fig_job = px.bar(job_conv, x="job", y="conversion",
                     labels={"conversion": "Conversion Rate (%)", "job": "Job Type"},
                     color="conversion", color_continuous_scale="Blues")
    st.plotly_chart(fig_job, use_container_width=True)

with col2:
    st.subheader("Conversion Rate by Month")
    month_conv = filtered_df.groupby("month", as_index=False)["conversion"].mean()
    month_conv["conversion"] = month_conv["conversion"] * 100
    month_conv["month"] = pd.Categorical(month_conv["month"], categories=month_order, ordered=True)
    month_conv = month_conv.sort_values("month")

    fig_month = px.bar(month_conv, x="month", y="conversion",
                       labels={"conversion": "Conversion Rate (%)", "month": "Month"},
                       color="conversion", color_continuous_scale="Oranges")
    st.plotly_chart(fig_month, use_container_width=True)

col3, col4 = st.columns(2)

with col3:
    st.subheader("Conversion Rate by Education")
    edu_conv = filtered_df.groupby("education", as_index=False)["conversion"].mean()
    edu_conv["conversion"] = edu_conv["conversion"] * 100
    fig_edu = px.bar(edu_conv, x="education", y="conversion",
                     labels={"conversion": "Conversion Rate (%)", "education": "Education"},
                     color="conversion", color_continuous_scale="Greens")
    st.plotly_chart(fig_edu, use_container_width=True)

with col4:
    st.subheader("Call Duration vs. Balance (by Outcome)")
    fig_scatter = px.scatter(filtered_df, x="duration", y="balance", color="y",
                             labels={"duration": "Call Duration (seconds)", "balance": "Bank Balance", "y": "Subscribed"},
                             color_discrete_map={"yes": "green", "no": "red"})
    st.plotly_chart(fig_scatter, use_container_width=True)

st.divider()

# ให้เลือก 2 segment มาเทียบ conversion rate กัน
st.subheader("Compare Two Segments")
st.caption("เลือก column แล้วเลือก 2 ค่าเพื่อเทียบ conversion rate (ใช้ข้อมูลหลัง filter ด้านบน)")

compare_col = st.selectbox("Compare by", ["job", "education", "marital", "age_group", "poutcome", "month"])
compare_options = sorted(filtered_df[compare_col].dropna().unique().tolist(), key=str)

seg_col1, seg_col2 = st.columns(2)
with seg_col1:
    segment_a = st.selectbox("Segment A", compare_options, index=0 if compare_options else None)
with seg_col2:
    default_b_index = 1 if len(compare_options) > 1 else 0
    segment_b = st.selectbox("Segment B", compare_options, index=default_b_index)

def segment_summary(data, col, value):
    subset = data[data[col] == value]
    n = len(subset)
    conv = subset["conversion"].sum()
    rate = (conv / n * 100) if n > 0 else 0
    return n, conv, rate

n_a, conv_a, rate_a = segment_summary(filtered_df, compare_col, segment_a)
n_b, conv_b, rate_b = segment_summary(filtered_df, compare_col, segment_b)

comp_col1, comp_col2 = st.columns(2)
with comp_col1:
    st.markdown(f"**{segment_a}**")
    st.metric("Customers", f"{n_a:,}")
    st.metric("Conversion Rate", f"{rate_a:.2f}%")
with comp_col2:
    st.markdown(f"**{segment_b}**")
    st.metric("Customers", f"{n_b:,}")
    st.metric("Conversion Rate", f"{rate_b:.2f}%", delta=f"{rate_b - rate_a:.2f} pp vs {segment_a}")

st.divider()

# สรุป insight จากโมเดลใน Problem 1 มาโชว์เฉยๆ ไม่ได้รันโมเดลจริงในนี้
st.subheader("Insight from Problem 1 Model")
st.info(
    "จากโมเดลใน Problem 1 กลุ่ม top 25% ที่ model ให้คะแนนสูงสุด conversion rate ~41.6% "
    "เทียบกับค่าเฉลี่ยรวม ~11.7% ส่วนใหญ่เป็นกลุ่มที่เคยติดต่อสำเร็จมาก่อน (poutcome = success) "
    "อายุอยู่ในกลุ่ม retiree/student และคุยโทรศัพท์นานกว่า 2 นาที"
)

st.subheader("Raw Data for Deep Drill-down")
st.dataframe(filtered_df.drop(columns=["conversion", "age_group"]), use_container_width=True)

st.download_button(
    "Download filtered data as CSV",
    filtered_df.drop(columns=["conversion", "age_group"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_customers.csv",
    mime="text/csv",
)
