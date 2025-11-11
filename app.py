# app.py
import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px

# -----------------------------
# 1. Page Setup and Title
# -----------------------------
st.set_page_config(page_title="Hajj & Umrah Dashboard", layout="wide")
st.title("Hajj & Umrah Pilgrims Dashboard")
st.markdown("""
This dashboard shows insights from Hajj & Umrah data, including pilgrim activities, crowd density, incidents, and satisfaction ratings.
""")

# -----------------------------
# 2. Load Dataset
# -----------------------------
df = pd.read_csv("hajj_umrah_crowd_management_dataset.csv")

# Convert Timestamp to datetime and extract year
df['Timestamp'] = pd.to_datetime(df['Timestamp'])
df['Year'] = df['Timestamp'].dt.year

# Map activity types to Hajj/Umrah
df['Pilgrimage_Type'] = df['Activity_Type'].apply(
    lambda x: "Hajj" if "Hajj" in x else ("Umrah" if "Umrah" in x else "Other")
)

# -----------------------------
# 3. Sidebar Filters
# -----------------------------
st.sidebar.header("Filters")
years = st.sidebar.multiselect(
    "Select Year(s)", 
    options=df['Year'].unique(), 
    default=df['Year'].unique()
)
activities = st.sidebar.multiselect(
    "Select Activity Type(s)", 
    options=df['Activity_Type'].unique(), 
    default=df['Activity_Type'].unique()
)
nationalities = st.sidebar.multiselect(
    "Select Nationality(s)", 
    options=df['Nationality'].unique(), 
    default=df['Nationality'].unique()
)

# Apply filters
df_filtered = df[
    (df['Year'].isin(years)) &
    (df['Activity_Type'].isin(activities)) &
    (df['Nationality'].isin(nationalities))
]

st.subheader("Filtered Data (first 20 rows)")
st.dataframe(df_filtered.head(20))

# -----------------------------
# 4. Countplot: Activities
# -----------------------------
st.subheader("Pilgrims Activity Count")
fig1, ax1 = plt.subplots(figsize=(10,5))
sns.countplot(
    x="Activity_Type", 
    data=df_filtered, 
    palette="Set2",
    order=df_filtered['Activity_Type'].value_counts().index
)
plt.xticks(rotation=45)
st.pyplot(fig1)

# -----------------------------
# 5. Countplot by Weather
# -----------------------------
st.subheader("Activities by Weather Condition")
fig2, ax2 = plt.subplots(figsize=(10,5))
sns.countplot(
    x="Activity_Type", 
    hue="Weather_Conditions", 
    data=df_filtered, 
    palette="Set1"
)
plt.xticks(rotation=45)
st.pyplot(fig2)

# -----------------------------
# 6. Bar Chart: Hajj & Umrah Numbers by Nationality
# -----------------------------
st.subheader("Hajj and Umrah Numbers by Nationality")
df_counts = df_filtered.groupby(['Nationality','Pilgrimage_Type']).size().reset_index(name="Number_of_Pilgrims")
fig3 = px.bar(
    df_counts, 
    x="Nationality", 
    y="Number_of_Pilgrims", 
    color="Pilgrimage_Type", 
    barmode="group",
    title="Number of Hajj vs Umrah Pilgrims by Nationality"
)
st.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# 7. Line Chart: Pilgrims Over Years
# -----------------------------
st.subheader("Pilgrims Over Years")
df_year = df_filtered.groupby(['Year','Pilgrimage_Type']).size().reset_index(name="Number_of_Pilgrims")
fig4 = px.line(
    df_year, 
    x="Year", 
    y="Number_of_Pilgrims", 
    color="Pilgrimage_Type", 
    markers=True, 
    title="Hajj & Umrah Trends Over Years"
)
st.plotly_chart(fig4, use_container_width=True)

# -----------------------------
# 8. Map: Crowd Locations
# -----------------------------
st.subheader("Pilgrim Locations Map")
fig5 = px.scatter_mapbox(
    df_filtered, 
    lat="Location_Lat", 
    lon="Location_Long",
    color="Activity_Type", 
    size_max=15,
    hover_name="Activity_Type",
    mapbox_style="open-street-map", 
    zoom=10
)
st.plotly_chart(fig5, use_container_width=True)

# -----------------------------
# 9. Heatmap: Correlation of Numeric Features
# -----------------------------
st.subheader("Correlation Heatmap of Numeric Features")
numeric_cols = [
    'Movement_Speed', 
    'Temperature', 
    'Sound_Level_dB', 
    'Interaction_Frequency',
    'Distance_Between_People_m', 
    'Time_Spent_at_Location_minutes',
    'Satisfaction_Rating', 
    'Perceived_Safety_Rating'
]
fig6, ax6 = plt.subplots(figsize=(10,6))
sns.heatmap(df_filtered[numeric_cols].corr(), annot=True, cmap="coolwarm")
st.pyplot(fig6)

# -----------------------------
# 10. Key Metrics
# -----------------------------
st.subheader("Key Metrics")
st.metric("Total Pilgrims", len(df_filtered))
st.metric("Unique Activities", df_filtered['Activity_Type'].nunique())
st.metric("Unique Nationalities", df_filtered['Nationality'].nunique())
