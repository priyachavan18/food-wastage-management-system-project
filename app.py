import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
st.set_page_config(
    page_title="Local Food Wastage Management System",
    layout="wide"
)
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "food_wastage.db")

conn = sqlite3.connect(db_path)
food_df = pd.read_sql_query(
    "SELECT * FROM Food_Listings",
    conn
)

# Sidebar Navigation
page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📂 Dataset Preview",
        "📊 KPI Dashboard",
        "📈 EDA Analysis",
        "🗄 SQL Analysis",
        "🔍 Provider Search",
        "💡 Business Insights",
        "📋 Recommendations"
    ]
)

# Home Page
if page == "🏠 Home":

    st.title("🍽️ Local Food Wastage Management System")

    st.info("""
    This dashboard analyzes food donation activities, provider participation,
    food availability, expiry timelines, and food redistribution patterns.

    The objective is to identify opportunities for reducing food wastage,
    improving food recovery, and supporting efficient food distribution
    through data-driven insights.
    """)

    st.markdown("""
    ### Project Overview

    The Local Food Wastage Management System helps connect food providers
    with receivers through a centralized platform.

    ### Business Objectives

    - Reduce food wastage
    - Improve food redistribution
    - Connect providers and receivers
    - Track food claim activities
    - Generate business insights through data analysis
    """)

# Dataset Preview
elif page == "📂 Dataset Preview":

    st.title("📂 Dataset Preview")

    dataset = st.selectbox(
        "Select Dataset",
        [
            "Providers",
            "Receivers",
            "Food_Listings",
            "Claims"
        ]
    )

    df = pd.read_sql_query(
        f"SELECT * FROM {dataset}",
        conn
    )

    st.subheader(f"{dataset} Dataset")

    st.dataframe(
        df,
        use_container_width=True
    )

    st.write(f"Total Rows: {df.shape[0]}")
    st.write(f"Total Columns: {df.shape[1]}")

    st.subheader("Column Information")

    info_df = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str)
    })

    st.dataframe(
        info_df,
        use_container_width=True
    )

# KPI Dashboard
elif page == "📊 KPI Dashboard":

    st.title("📊 KPI Dashboard")

    total_providers = pd.read_sql_query(
        "SELECT COUNT(*) FROM Providers",
        conn
    ).iloc[0,0]

    total_receivers = pd.read_sql_query(
        "SELECT COUNT(*) FROM Receivers",
        conn
    ).iloc[0,0]

    total_food_listings = pd.read_sql_query(
        "SELECT COUNT(*) FROM Food_Listings",
        conn
    ).iloc[0,0]

    total_claims = pd.read_sql_query(
        "SELECT COUNT(*) FROM Claims",
        conn
    ).iloc[0,0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("👨‍🍳 Providers", total_providers)

    with col2:
        st.metric("🏢 Receivers", total_receivers)

    with col3:
        st.metric("🍱 Food Listings", total_food_listings)

    with col4:
        st.metric("📋 Claims", total_claims)

    total_quantity = pd.read_sql_query(
        """
        SELECT SUM(Quantity)
        FROM Food_Listings
        """,
        conn
    ).iloc[0,0]

    top_city = pd.read_sql_query(
        """
        SELECT Location,
               COUNT(*) AS Total_Listings
        FROM Food_Listings
        GROUP BY Location
        ORDER BY Total_Listings DESC
        LIMIT 1
        """,
        conn
    )

    top_provider_type = pd.read_sql_query(
        """
        SELECT Provider_Type,
               COUNT(*) AS Total
        FROM Food_Listings
        GROUP BY Provider_Type
        ORDER BY Total DESC
        LIMIT 1
        """,
        conn
    )

    col5, col6, col7 = st.columns(3)

    with col5:
        st.metric(
            "🥗 Total Food Quantity",
            int(total_quantity)
        )

    with col6:
        st.metric(
            "📍 Top City",
            top_city.iloc[0,0]
        )

    with col7:
        st.metric(
            "🏆 Top Provider Type",
            top_provider_type.iloc[0,0]
        )

    st.markdown("---")

    st.subheader("Food Quantity by Provider Type")

    provider_chart = pd.read_sql_query(
        """
        SELECT Provider_Type,
               SUM(Quantity) AS Total_Quantity
        FROM Food_Listings
        GROUP BY Provider_Type
        ORDER BY Total_Quantity DESC
        """,
        conn
    )

    st.bar_chart(
        provider_chart.set_index("Provider_Type")
    )

    st.subheader("Top 10 Locations by Food Listings")

    location_chart = pd.read_sql_query(
        """
        SELECT Location,
               COUNT(*) AS Listings
        FROM Food_Listings
        GROUP BY Location
        ORDER BY Listings DESC
        LIMIT 10
        """,
        conn
    )

    st.bar_chart(
        location_chart.set_index("Location")
    )

    st.markdown("---")

    st.subheader("Business Insights")

    insight1, insight2 = st.columns(2)

    with insight1:
        st.success(
            f"🏆 Top Provider Category: {top_provider_type.iloc[0,0]}"
        )

    with insight2:
        st.info(
            f"📍 Highest Contributing City: {top_city.iloc[0,0]}"
        )

    st.warning(
        "Food redistribution efficiency can be improved by prioritizing high-volume locations and near-expiry food listings."
    )

# EDA Analysis
elif page == "📈 EDA Analysis":

    st.title("📈 Exploratory Data Analysis")

    food_df = pd.read_sql_query(
        "SELECT * FROM Food_Listings",
        conn
    )

    st.markdown("---")

    # ==========================================
    # Top 10 Cities
    # ==========================================

    st.subheader("📍 Top 10 Cities by Food Listings")

    city_data = food_df["Location"].value_counts().head(10)

    fig, ax = plt.subplots(figsize=(10,5))

    sns.barplot(
        x=city_data.values,
        y=city_data.index,
        hue=city_data.index,
        legend=False,
        palette="Blues_r",
        ax=ax
    )

    ax.set_xlabel("Total Listings")
    ax.set_ylabel("Location")

    st.pyplot(fig)

    st.info(
        "Cities generating the highest food donation activity."
    )

    st.markdown("---")

    # ==========================================
    # Provider Contribution
    # ==========================================

    st.subheader("🏢 Provider Type Contribution")

    provider_data = (
        food_df.groupby("Provider_Type")["Quantity"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(8,5))

    sns.barplot(
        x=provider_data.index,
        y=provider_data.values,
        hue=provider_data.index,
        legend=False,
        palette="Greens",
        ax=ax
    )

    plt.xticks(rotation=30)

    st.pyplot(fig)

    st.success(
        "Provider categories contributing the highest food quantities."
    )

    st.markdown("---")

    # ==========================================
    # Food Type Contribution
    # ==========================================

    st.subheader("🍱 Food Type Distribution")

    food_type = (
        food_df.groupby("Food_Type")["Quantity"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(8,8))

    ax.pie(
        food_type,
        labels=food_type.index,
        autopct="%1.1f%%"
    )

    st.pyplot(fig)

    st.info(
        "Share of total food quantity contributed by each food category."
    )

    st.markdown("---")

    # ==========================================
    # Quantity Distribution
    # ==========================================

    st.subheader("📦 Food Quantity Distribution")

    fig, ax = plt.subplots(figsize=(8,5))

    sns.histplot(
        food_df["Quantity"],
        bins=20,
        kde=True,
        color="orange",
        ax=ax
    )

    st.pyplot(fig)

    st.warning(
        "Distribution of food quantities across all listings."
    )

    st.markdown("---")

    # ==========================================
    # Expiry Analysis
    # ==========================================

    st.subheader("⏳ Days Remaining Until Expiry")

    fig, ax = plt.subplots(figsize=(8,5))

    sns.histplot(
        food_df["Days_To_Expiry"],
        bins=15,
        color="red",
        ax=ax
    )

    st.pyplot(fig)

    st.error(
        "Food items nearing expiry require immediate redistribution."
    )

    st.markdown("---")

    # ==========================================
    # Outlier Analysis
    # ==========================================

    st.subheader("📈 Quantity Outlier Analysis")

    fig, ax = plt.subplots(figsize=(8,3))

    sns.boxplot(
        x=food_df["Quantity"],
        color="violet",
        ax=ax
    )

    st.pyplot(fig)

    st.info(
        "Identifies unusual food quantity values and potential outliers."
    )

    st.markdown("---")

    # ==========================================
    # Provider vs Expiry
    # ==========================================

    st.subheader("📊 Average Days to Expiry by Provider Type")

    expiry_provider = (
        food_df.groupby("Provider_Type")["Days_To_Expiry"]
        .mean()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(8,5))

    sns.barplot(
        x=expiry_provider.index,
        y=expiry_provider.values,
        hue=expiry_provider.index,
        legend=False,
        palette="coolwarm",
        ax=ax
    )

    plt.xticks(rotation=30)

    st.pyplot(fig)

    st.info(
        "Comparison of average shelf life across provider categories."
    )

    st.markdown("---")

    # ==========================================
    # Key Findings
    # ==========================================

    st.subheader("🔍 Key Findings")

    st.success("""
    ✅ Food donations are concentrated in a limited number of cities.

    ✅ Restaurants, supermarkets and catering services contribute the highest food volumes.

    ✅ Certain food categories dominate overall food availability.

    ✅ Several listings have limited remaining shelf life.

    ✅ Significant variation exists in donation quantities.

    ✅ High-volume cities should be prioritized for redistribution planning.
    """)


# SQL Analysis
elif page == "🗄 SQL Analysis":

    st.title("🗄 SQL Analysis")

    query_options = {

        "Total Food Quantity by Provider Type":
        """
        SELECT Provider_Type,
               SUM(Quantity) AS Total_Quantity
        FROM Food_Listings
        GROUP BY Provider_Type
        ORDER BY Total_Quantity DESC
        """,

        "Top 10 Cities by Food Listings":
        """
        SELECT Location,
               COUNT(*) AS Total_Listings
        FROM Food_Listings
        GROUP BY Location
        ORDER BY Total_Listings DESC
        LIMIT 10
        """,

        "Food Quantity by Food Type":
        """
        SELECT Food_Type,
               SUM(Quantity) AS Total_Quantity
        FROM Food_Listings
        GROUP BY Food_Type
        ORDER BY Total_Quantity DESC
        """,

        "Top Provider Types":
        """
        SELECT Provider_Type,
               COUNT(*) AS Total_Providers
        FROM Providers
        GROUP BY Provider_Type
        ORDER BY Total_Providers DESC
        """,

        "Average Days to Expiry by Provider Type":
        """
        SELECT Provider_Type,
               ROUND(AVG(Days_To_Expiry),2) AS Avg_Expiry_Days
        FROM Food_Listings
        GROUP BY Provider_Type
        ORDER BY Avg_Expiry_Days DESC
        """,

        "Claim Status Summary":
        """
        SELECT Status,
               COUNT(*) AS Total_Claims
        FROM Claims
        GROUP BY Status
        ORDER BY Total_Claims DESC
        """,

        "Most Active Receivers":
        """
        SELECT Receiver_ID,
               COUNT(*) AS Total_Claims
        FROM Claims
        GROUP BY Receiver_ID
        ORDER BY Total_Claims DESC
        LIMIT 10
        """,

        "Providers by City":
        """
        SELECT City,
               COUNT(*) AS Total_Providers
        FROM Providers
        GROUP BY City
        ORDER BY Total_Providers DESC
        LIMIT 10
        """
    }

    selected_query = st.selectbox(
        "Select SQL Query",
        list(query_options.keys())
    )

    result = pd.read_sql_query(
        query_options[selected_query],
        conn
    )

    st.subheader("Query Result")

    st.dataframe(
        result,
        use_container_width=True
    )

    st.success(
        f"Showing results for: {selected_query}"
    )
# Provider Search
elif page == "🔍 Provider Search":

    st.title("🔍 Provider Search")

    city_list = pd.read_sql_query(
        """
        SELECT DISTINCT City
        FROM Providers
        ORDER BY City
        """,
        conn
    )

    selected_city = st.selectbox(
        "Select City",
        city_list["City"]
    )

    provider_data = pd.read_sql_query(
        f"""
        SELECT *
        FROM Providers
        WHERE City = '{selected_city}'
        """,
        conn
    )

    st.subheader("Provider Details")

    st.dataframe(
        provider_data,
        use_container_width=True
    )

    st.success(
        f"Total Providers Found: {len(provider_data)}"
    )

# Business Insights
elif page == "💡 Business Insights":

    st.title("💡 Business Insights")

    total_quantity = pd.read_sql_query(
        """
        SELECT SUM(Quantity) AS Total_Quantity
        FROM Food_Listings
        """,
        conn
    ).iloc[0,0]

    avg_quantity = pd.read_sql_query(
        """
        SELECT ROUND(AVG(Quantity),2) AS Avg_Quantity
        FROM Food_Listings
        """,
        conn
    ).iloc[0,0]

    top_city = pd.read_sql_query(
        """
        SELECT Location,
               COUNT(*) AS Total_Listings
        FROM Food_Listings
        GROUP BY Location
        ORDER BY Total_Listings DESC
        LIMIT 1
        """,
        conn
    )

    top_provider = pd.read_sql_query(
        """
        SELECT Provider_Type,
               SUM(Quantity) AS Total_Quantity
        FROM Food_Listings
        GROUP BY Provider_Type
        ORDER BY Total_Quantity DESC
        LIMIT 1
        """,
        conn
    )

    total_claims = pd.read_sql_query(
        """
        SELECT COUNT(*) AS Total_Claims
        FROM Claims
        """,
        conn
    ).iloc[0,0]

    st.subheader("Executive Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🥗 Total Food Quantity",
            int(total_quantity)
        )

    with col2:
        st.metric(
            "📦 Average Quantity per Listing",
            avg_quantity
        )

    with col3:
        st.metric(
            "📋 Total Claims",
            total_claims
        )

    st.markdown("---")

    insight1, insight2 = st.columns(2)

    with insight1:
        st.success(
            f"""
Top Contributing Location

📍 {top_city.iloc[0,0]}
            """
        )

    with insight2:
        st.success(
            f"""
Highest Contributing Provider Type

🏆 {top_provider.iloc[0,0]}
            """
        )

    st.markdown("---")

    st.subheader("Key Business Findings")

    st.info("""
• Food donations are concentrated in a limited number of locations.

• A small number of provider categories contribute the majority of available food quantity.

• Food redistribution efficiency can be improved by focusing on high-volume locations.

• Near-expiry food items should be prioritized to reduce potential wastage.

• Continuous monitoring of claims and food availability helps improve operational planning.
""")

    st.subheader("Business Recommendations")

    st.warning("""
1. Prioritize redistribution of food items with shorter shelf life.

2. Strengthen partnerships with high-contributing provider categories.

3. Expand food collection efforts in top-performing locations.

4. Improve receiver engagement in areas with high food availability.

5. Use data-driven monitoring to track redistribution performance and reduce food wastage.
""")

# Recommendations
elif page == "📋 Recommendations":

    st.title("📋 Recommendations")

    st.subheader("Strategic Recommendations")

    st.success("""
1️⃣ Improve Food Redistribution Speed

Prioritize food listings with fewer remaining days to expiry.
This helps reduce spoilage and increases successful food recovery.
""")

    st.success("""
2️⃣ Strengthen High-Contributing Provider Partnerships

Focus engagement efforts on provider categories contributing the
highest food quantities to maximize redistribution impact.
""")

    st.success("""
3️⃣ Expand Operations in High-Activity Locations

Allocate additional resources and receiver networks in locations
with the highest food listing volumes.
""")

    st.success("""
4️⃣ Implement Automated Matching

Match providers and receivers based on food type, quantity,
location, and availability to improve operational efficiency.
""")

    st.success("""
5️⃣ Increase Receiver Participation

Encourage NGOs, shelters, community kitchens, and food banks
to actively claim available food resources.
""")

    st.success("""
6️⃣ Introduce Real-Time Notifications

Notify receivers immediately when new food listings become
available within their selected location.
""")

    st.success("""
7️⃣ Monitor Key Performance Indicators

Regularly track food quantity, claim activity, provider
participation, and expiry trends to support data-driven decisions.
""")

    st.markdown("---")

    st.subheader("Expected Benefits")

    st.info("""
✅ Reduction in overall food wastage

✅ Faster food redistribution process

✅ Improved food recovery rates

✅ Better utilization of surplus food resources

✅ Increased provider and receiver engagement

✅ Stronger community support network

✅ More efficient operational planning
""")

    st.markdown("---")

    st.subheader("Project Conclusion")

    st.warning("""
The analysis indicates that food redistribution can be significantly
improved through better provider participation, location-based
planning, and timely allocation of near-expiry food items.

A data-driven food management system enables efficient food recovery,
reduces wastage, and supports sustainable community food distribution.
""")







 