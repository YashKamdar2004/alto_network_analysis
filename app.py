import streamlit as st
import pandas as pd
import plotly.express as px

# Page Title
st.set_page_config(
    page_title="Workforce Attrition Dashboard",
    layout="wide"
)

st.title("Workforce Attrition Patterns and Risk Hotspot Analysis")

# Load Data
df = pd.read_csv("palo_alto.csv")

# Age Group
df["AgeGroup"] = pd.cut(
    df["Age"],
    bins=[18, 25, 35, 45, 60],
    labels=[
        "18-25",
        "26-35",
        "36-45",
        "46-60"
    ]
)

# Tenure Group
df["TenureGroup"] = pd.cut(
    df["YearsAtCompany"],
    bins=[-1, 2, 5, 10, 40],
    labels=[
        "0-2 Years",
        "3-5 Years",
        "6-10 Years",
        "10+ Years"
    ]
)

st.sidebar.header("Dashboard Filters")

department_filter = st.sidebar.multiselect(
    "Department",
    options=sorted(df["Department"].unique()),
    default=sorted(df["Department"].unique())
)

jobrole_filter = st.sidebar.multiselect(
    "Job Role",
    options=sorted(df["JobRole"].unique()),
    default=sorted(df["JobRole"].unique())
)

tenure_range = st.sidebar.slider(
    "Years at Company",
    min_value=int(df["YearsAtCompany"].min()),
    max_value=int(df["YearsAtCompany"].max()),
    value=(
        int(df["YearsAtCompany"].min()),
        int(df["YearsAtCompany"].max())
    )
)

overtime_filter = st.sidebar.multiselect(
    "Overtime",
    options=sorted(df["OverTime"].unique()),
    default=sorted(df["OverTime"].unique())
)

travel_filter = st.sidebar.multiselect(
    "Business Travel",
    options=sorted(df["BusinessTravel"].unique()),
    default=sorted(df["BusinessTravel"].unique())
)

filtered_df = df[
    (df["Department"].isin(department_filter)) &
    (df["JobRole"].isin(jobrole_filter)) &
    (df["YearsAtCompany"] >= tenure_range[0]) &
    (df["YearsAtCompany"] <= tenure_range[1]) &
    (df["OverTime"].isin(overtime_filter)) &
    (df["BusinessTravel"].isin(travel_filter))
]

st.sidebar.markdown("---")

st.sidebar.metric(
    "Filtered Employees",
    len(filtered_df)
)

# KPI Calculations

total_employees = len(filtered_df)

employees_left = filtered_df["Attrition"].sum()

employees_retained = total_employees - employees_left

attrition_rate = (
    employees_left / total_employees
) * 100

st.subheader("Attrition Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Attrition Rate",
        f"{attrition_rate:.2f}%"
    )

with col2:
    st.metric(
        "Employees Left",
        employees_left
    )

with col3:
    st.metric(
        "Employees Retained",
        employees_retained
    )

distribution_df = pd.DataFrame({
    "Status": [
        "Retained",
        "Exited"
    ],
    "Count": [
        employees_retained,
        employees_left
    ]
})

import plotly.express as px

fig = px.pie(
    distribution_df,
    names="Status",
    values="Count",
    title="Retained vs Exited Employee Distribution",
    hole=0.4
)

st.plotly_chart(
    fig,
    use_container_width=True
)   


# Department-Role Attrition Heatmap

heatmap_data = (
    filtered_df.groupby(
        ["Department", "JobRole"]
    )["Attrition"]  
    .mean()
    .mul(100)
    .round(2)
    .reset_index()
)

heatmap_pivot = heatmap_data.pivot(
    index="Department",
    columns="JobRole",
    values="Attrition"
)

fig_heatmap = px.imshow(
    heatmap_pivot,
    text_auto=True,
    aspect="auto",
    title="Department & Role Attrition Heatmap",
    labels=dict(
        color="Attrition Rate (%)"
    )
)

st.plotly_chart(
    fig_heatmap,
    use_container_width=True
)

department_risk = (
    filtered_df.groupby("Department")
      ["Attrition"]
      .mean()
      .mul(100)
      .round(2)
      .reset_index(name="Attrition Rate (%)")
      .sort_values(
          by="Attrition Rate (%)",
          ascending=False
      )
)

st.subheader(
    "High-Risk Departments"
)

st.dataframe(
    department_risk,
    use_container_width=True
)

highest_risk = department_risk.iloc[0]

st.warning(
    f"""
    Highest Risk Department:
    {highest_risk['Department']}
    
    Attrition Rate:
    {highest_risk['Attrition Rate (%)']:.2f}%
    """
)

st.header("Demographic Attrition Explorer")

st.sidebar.subheader("Demographic Filters")

min_age = int(df["Age"].min())
max_age = int(df["Age"].max())

age_range = st.sidebar.slider(
    "Select Age Range",
    min_value=min_age,
    max_value=max_age,
    value=(min_age, max_age)
)

gender_filter = st.sidebar.multiselect(
    "Select Gender",
    options=df["Gender"].unique(),
    default=df["Gender"].unique()
)

education_map = {
    1: "Below College",
    2: "College",
    3: "Bachelor",
    4: "Master",
    5: "Doctor"
}

df["Education_Level"] = (
    df["Education"]
    .map(education_map)
)

education_filter = st.sidebar.multiselect(
    "Select Education Level",
    options=df["Education_Level"].unique(),
    default=df["Education_Level"].unique()
)

filtered_df = df[
    (df["Department"].isin(department_filter)) &
    (df["JobRole"].isin(jobrole_filter)) &
    (df["YearsAtCompany"] >= tenure_range[0]) &
    (df["YearsAtCompany"] <= tenure_range[1]) &
    (df["OverTime"].isin(overtime_filter)) &
    (df["BusinessTravel"].isin(travel_filter)) &
    (df["Age"] >= age_range[0]) &
    (df["Age"] <= age_range[1]) &
    (df["Gender"].isin(gender_filter)) &
    (df["Education_Level"].isin(education_filter))
].copy()

st.info(
    f"Filtered Employees: {len(filtered_df)}"
)

age_attrition = (
    filtered_df.groupby("AgeGroup")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_age = px.line(
    age_attrition,
    x="AgeGroup",
    y="Attrition",
    markers=True,
    title="Attrition Rate by Age Group"
)

st.plotly_chart(
    fig_age,
    use_container_width=True
)

gender_attrition = (
    filtered_df.groupby("Gender")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_gender = px.pie(
    gender_attrition,
    names="Gender",
    values="Attrition",
    hole=0.5,
    title="Attrition Distribution by Gender"
)

st.plotly_chart(
    fig_gender,
    use_container_width=True
)

education_attrition = (
    filtered_df.groupby("Education_Level")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_edu = px.treemap(
    education_attrition,
    path=["Education_Level"],
    values="Attrition",
    color="Attrition",
    title="Education Level Attrition Analysis"
)

st.plotly_chart(
    fig_edu,
    use_container_width=True
)

tenure_attrition = (
    filtered_df.groupby("TenureGroup")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_tenure = px.bar(
    tenure_attrition,
    x="TenureGroup",
    y="Attrition",
    title="Attrition Rate by Tenure Group",
    labels={
        "Attrition": "Attrition Rate (%)",
        "TenureGroup": "Years at Company"
    }
)

st.plotly_chart(
    fig_tenure,
    use_container_width=True
)

overtime_attrition = (
    filtered_df.groupby("OverTime")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_overtime = px.pie(
    overtime_attrition,
    names="OverTime",
    values="Attrition",
    hole=0.5,
    title="Overtime Impact on Attrition"
)

st.plotly_chart(
    fig_overtime,
    use_container_width=True
)

travel_attrition = (
    filtered_df.groupby("BusinessTravel")
               ["Attrition"]
               .mean()
               .mul(100)
               .reset_index()
)

fig_travel = px.bar(
    travel_attrition,
    y="BusinessTravel",
    x="Attrition",
    orientation="h",
    title="Business Travel Impact on Attrition"
)

st.plotly_chart(
    fig_travel,
    use_container_width=True
)

baseline_attrition = (
    filtered_df["Attrition"].mean()
    * 100
)

st.info(
    f"Current Attrition Baseline: {baseline_attrition:.2f}%"
)

st.header("Tenure & Workload Analysis")

st.subheader("Attrition by Tenure Buckets")

st.subheader("Overtime Impact")

st.subheader("Business Travel Impact") 