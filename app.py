import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
from reportlab.platypus import (SimpleDocTemplate,
Paragraph,
Spacer,
Image as RLImage
)
# Page Configuration
st.set_page_config(
    page_title="Automated Report Generator",
    page_icon="📊",
    layout="wide"
)

# Dashboard Title
st.title("📊 Automated Report Generator")

st.write(
    "Upload any CSV or Excel dataset "
    "to generate an automated analysis report."
)

# File Upload
uploaded_file = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is not None:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    else:
        df = pd.read_excel(uploaded_file)

    st.success("Dataset uploaded successfully!")

    st.subheader("Dataset Preview")

    st.dataframe(df,use_container_width=True)

    # Dataset Overview
    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Rows", df.shape[0])

    with col2:
        st.metric("Total Columns", df.shape[1])

    with col3:
        st.metric("Missing Values",int(df.isnull().sum().sum()))
    st.subheader("Data Quality Analysis")
    quality_report = pd.DataFrame({
        "Data Type": df.dtypes.astype(str),
        "Missing Values": df.isnull().sum(),
        "Missing Percentage": (
            df.isnull().mean() * 100
        ).round(2),
        "Unique Values": df.nunique(),
    })

    st.dataframe(quality_report)

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Duplicate Rows",
            int(df.duplicated().sum())
        )

    with col2:
        st.metric(
            "Complete Rows",
            int(df.dropna().shape[0])
        )
        st.subheader("Automated Data Cleaning")

    # Create a copy of original dataset
    df_clean = df.copy()

    # Remove duplicate rows
    original_rows = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    duplicates_removed = original_rows - len(df_clean)

    # Fill missing numerical values with median
    numeric_columns = df_clean.select_dtypes(
        include=np.number
    ).columns

    for column in numeric_columns:
        if df_clean[column].isnull().any():
            median_value = df_clean[column].median()
            df_clean[column] = df_clean[column].fillna(median_value)

    # Fill missing categorical values with mode
    categorical_columns = df_clean.select_dtypes(
        include=["object", "category", "string"]
    ).columns

    for column in categorical_columns:
        if df_clean[column].isnull().any():
            mode_value = df_clean[column].mode()

            if not mode_value.empty:
                df_clean[column] = df_clean[column].fillna(
                    mode_value[0]
                )

    # Cleaning Results
    st.success("Automated data cleaning completed!")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Duplicate Rows Removed", duplicates_removed)

    with col2:
        st.metric(
            "Remaining Missing Values",
            int(df_clean.isnull().sum().sum())
        )

    st.subheader("Cleaned Dataset Preview")
    st.dataframe(df_clean,use_container_width=True)
    # STAGE 5: AUTOMATED NUMERICAL ANALYSIS

    st.subheader("Automated Numerical Analysis")

    # Identify numerical columns
    numerical_df = df_clean.select_dtypes(
        include=np.number
    )

    if not numerical_df.empty:

        # Calculate statistical summary
        numerical_report = numerical_df.describe().T

        # Calculate median
        numerical_report["Median"] = numerical_df.median()

        # Calculate mode
        numerical_report["Mode"] = numerical_df.mode().iloc[0]

        # Arrange columns
        numerical_report = numerical_report[
            [
                "count",
                "mean",
                "Median",
                "Mode",
                "std",
                "min",
                "25%",
                "50%",
                "75%",
                "max"
            ]
        ]

        # Rename columns
        numerical_report.columns = [
            "Count",
            "Mean",
            "Median",
            "Mode",
            "Standard Deviation",
            "Minimum",
            "25% Quartile",
            "50% Quartile",
            "75% Quartile",
            "Maximum"
        ]

        # Display results
        st.dataframe(
            numerical_report.round(2),
            use_container_width=True
        )

    else:
        st.info("No numerical columns found in this dataset.")

        # STAGE 6: AUTOMATED CATEGORICAL ANALYSIS

    st.subheader("Automated Categorical Analysis")

    # Identify categorical columns
    categorical_df = df_clean.select_dtypes(
        include=["object", "category", "string"]
    )

    if not categorical_df.empty:

        for column in categorical_df.columns:

            st.write(f"### Analysis of {column}")

            # Calculate category frequency
            frequency = categorical_df[column].value_counts(
                dropna=False
            )

            # Calculate percentage
            percentage = (
                frequency / len(df_clean) * 100
            ).round(2)

            # Create analysis report
            category_report = pd.DataFrame({
                "Category": frequency.index.astype(str),
                "Frequency": frequency.values,
                "Percentage": percentage.values
            })

            # Display unique category count
            st.metric(
                "Unique Categories",
                categorical_df[column].nunique()
            )

            # Display most frequent category
            if not frequency.empty:
                st.write(
                    f"Most Frequent Category: *{frequency.index[0]}*"
                )

            # Display frequency table
            st.dataframe(
                category_report,
                use_container_width=True
            )

    else:
        st.info("No categorical columns found in this dataset.")

        # STAGE 7: AUTOMATED OUTLIER DETECTION

    st.subheader("Automated Outlier Detection")

    numerical_df = df_clean.select_dtypes(
        include=np.number
    )

    if not numerical_df.empty:

        outlier_results = []

        for column in numerical_df.columns:

            Q1 = numerical_df[column].quantile(0.25)
            Q3 = numerical_df[column].quantile(0.75)

            IQR = Q3 - Q1

            lower_limit = Q1 - (1.5 * IQR)
            upper_limit = Q3 + (1.5 * IQR)

            outliers = numerical_df[
                (numerical_df[column] < lower_limit) |
                (numerical_df[column] > upper_limit)
            ][column]

            outlier_results.append({
                "Column": column,
                "Q1": round(Q1, 2),
                "Q3": round(Q3, 2),
                "IQR": round(IQR, 2),
                "Lower Limit": round(lower_limit, 2),
                "Upper Limit": round(upper_limit, 2),
                "Outlier Count": len(outliers)
            })

        outlier_report = pd.DataFrame(outlier_results)

        st.dataframe(
            outlier_report,
            use_container_width=True
        )

        total_outliers = int(
            outlier_report["Outlier Count"].sum()
        )

        st.metric("Total Outliers Detected", total_outliers)

        st.info(
            "Outliers are identified using the IQR method. "
            "They are flagged for review, not automatically removed."
        )

    else:
        st.info("No numerical columns available for outlier detection.")

        # STAGE 8: AUTOMATED CORRELATION ANALYSIS

    st.subheader("Automated Correlation Analysis")

    numerical_df = df_clean.select_dtypes(
        include=np.number
    )

    if numerical_df.shape[1] >= 2:

        # Calculate correlation matrix
        correlation_matrix = numerical_df.corr(
            method="pearson"
        )

        st.write("### Correlation Matrix")

        st.dataframe(
            correlation_matrix.round(2),
            use_container_width=True
        )

        # Display correlation heatmap
        import matplotlib.pyplot as plt
        import seaborn as sns

        fig, ax = plt.subplots(figsize=(10, 6))

        sns.heatmap(
            correlation_matrix,
            annot=True,
            cmap="coolwarm",
            fmt=".2f",
            linewidths=0.5,
            ax=ax
        )

        ax.set_title("Correlation Heatmap")

        st.pyplot(fig)

        plt.close(fig)

        # Identify strong relationships
        st.write("### Strong Correlations")

        strong_correlations = correlation_matrix.where(
            np.triu(
                np.ones(correlation_matrix.shape),
                k=1
            ).astype(bool)
        ).stack().reset_index()

        strong_correlations.columns = [
            "Column 1",
            "Column 2",
            "Correlation"
        ]

        strong_correlations["Correlation"] = (
            strong_correlations["Correlation"].round(2)
        )

        strong_correlations = strong_correlations[
            strong_correlations["Correlation"].abs() >= 0.70
        ]

        if not strong_correlations.empty:

            st.dataframe(
                strong_correlations,
                use_container_width=True
            )

        else:
            st.info("No strong correlations found.")

    else:
        st.info(
            "At least two numerical columns are required "
            "for correlation analysis."
        )

        # STAGE 9: INTERACTIVE DATA VISUALIZATIONS

    st.subheader("Interactive Data Visualizations")

    import plotly.express as px

    # Identify numerical and categorical columns
    numerical_columns = df_clean.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_columns = df_clean.select_dtypes(
        include=["object", "category", "string"]
    ).columns.tolist()

    chart_type = st.selectbox(
        "Select Visualization Type",
        [
            "Numerical Distribution",
            "Categorical Frequency",
            "Scatter Plot"
        ]
    )

    # Numerical Distribution
    if chart_type == "Numerical Distribution":

        if numerical_columns:

            selected_column = st.selectbox(
                "Select Numerical Column",
                numerical_columns
            )

            fig = px.histogram(
                df_clean,
                x=selected_column,
                title=f"Distribution of {selected_column}",
                marginal="box"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No numerical columns available.")

    # Categorical Frequency
    elif chart_type == "Categorical Frequency":

        if categorical_columns:

            selected_column = st.selectbox(
                "Select Categorical Column",
                categorical_columns
            )

            category_counts = (
                df_clean[selected_column]
                .value_counts()
                .reset_index()
            )

            category_counts.columns = [
                "Category",
                "Frequency"
            ]

            fig = px.bar(
                category_counts,
                x="Category",
                y="Frequency",
                title=f"Frequency of {selected_column}"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No categorical columns available.")

    # Scatter Plot
    elif chart_type == "Scatter Plot":

        if len(numerical_columns) >= 2:

            col1, col2 = st.columns(2)

            with col1:
                x_column = st.selectbox(
                    "Select X-axis",
                    numerical_columns
                )

            with col2:
                y_column = st.selectbox(
                    "Select Y-axis",
                    numerical_columns,
                    index=1
                )

            fig = px.scatter(
                df_clean,
                x=x_column,
                y=y_column,
                title=f"{x_column} vs {y_column}"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info(
                "At least two numerical columns are required "
                "for a scatter plot."
            )

            # STAGE 10: AUTOMATED INSIGHTS GENERATION

    st.subheader("Automated Insights")

    st.write(
        "Automatically generated observations "
        "based on your uploaded dataset."
    )

    insights = []

    # Dataset Overview
    insights.append(
        f"Your dataset contains {df_clean.shape[0]} rows "
        f"and {df_clean.shape[1]} columns after cleaning."
    )

    # Missing Values
    missing_count = int(df.isnull().sum().sum())

    if missing_count == 0:
        insights.append("The original dataset has no missing values.")
    else:
        insights.append(
            f"The original dataset contains {missing_count} missing values."
        )

    # Duplicate Rows
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:
        insights.append(
            f"{duplicate_count} duplicate rows were identified "
            "in the original dataset."
        )
    else:
        insights.append("No duplicate rows were found.")

    # Numerical Analysis
    numerical_df = df_clean.select_dtypes(include=np.number)

    if not numerical_df.empty:

        for column in numerical_df.columns:

            mean_value = numerical_df[column].mean()
            median_value = numerical_df[column].median()

            insights.append(
                f"{column}: Mean is {mean_value:.2f} "
                f"and median is {median_value:.2f}."
            )

        # Highest average numerical column
        column_means = numerical_df.mean()

        highest_column = column_means.idxmax()

        insights.append(
            f"{highest_column} has the highest numerical mean "
            f"({column_means[highest_column]:.2f}) "
            "among the numerical columns."
        )

    # Outlier Analysis
    if "outlier_report" in locals() and not outlier_report.empty:

        total_outliers = int(
            outlier_report["Outlier Count"].sum()
        )

        insights.append(
            f"The dataset contains {total_outliers} "
            "potential numerical outliers based on the IQR method."
        )

    # Correlation Analysis
    if "correlation_matrix" in locals():

        corr_values = (
            correlation_matrix.where(
                np.triu(
                    np.ones(correlation_matrix.shape),
                    k=1
                ).astype(bool)
            ).stack()
        )

        if not corr_values.empty:

            strongest_pair = corr_values.abs().idxmax()

            strongest_value = corr_values.loc[strongest_pair]

            insights.append(
                f"The strongest linear correlation is between "
                f"{strongest_pair[0]} and {strongest_pair[1]}, "
                f"with a correlation of {strongest_value:.2f}."
            )

    # Display Automated Insights
    for number, insight in enumerate(insights, start=1):

        st.info(f"Insight {number}: {insight}")

        # STAGE 11: PDF REPORT GENERATION

    st.subheader("PDF Report Generation")

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from io import BytesIO

    def generate_pdf_report():

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=35,
            leftMargin=35,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()
        elements = []

        # Prepare numerical data for PDF report
        numeric_df = df_clean.select_dtypes(include="number")

        numerical_report = numeric_df.describe().T

        # Prepare correlation matrix for PDF report
        correlation_matrix = numeric_df.corr()              

        # Report Title
        elements.append(
            Paragraph(
                "Automated Data Analysis Report",
                styles["Title"]
            )
        )

        elements.append(Spacer(1, 20))

        # Dataset Overview
        elements.append(
            Paragraph("1. Dataset Overview", styles["Heading2"])
        )

        overview_data = [
            ["Metric", "Value"],
            ["Original Rows", str(df.shape[0])],
            ["Total Columns", str(df.shape[1])],
            ["Cleaned Rows", str(df_clean.shape[0])],
            ["Missing Values", str(int(df.isnull().sum().sum()))],
            ["Duplicate Rows Removed", str(duplicates_removed)]
        ]

        table = Table(overview_data, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

        # Data Quality
        elements.append(
            Paragraph("2. Data Quality Analysis", styles["Heading2"])
        )

        quality_data = [["Column", "Data Type", "Missing", "Unique"]]

        for column in df.columns:
            quality_data.append([
                str(column),
                str(df[column].dtype),
                str(int(df[column].isnull().sum())),
                str(int(df[column].nunique()))
            ])

        table = Table(quality_data, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 5)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

        # Numerical Analysis
        elements.append(
            Paragraph("3. Numerical Analysis", styles["Heading2"])
        )

        numerical_data = numerical_report.reset_index()
        numerical_data = numerical_data.round(2)

        numerical_table_data = [
            [str(column) for column in numerical_data.columns]
        ] + [
            [str(value) for value in row]
            for row in numerical_data.values.tolist()
        ]

        table = Table(numerical_table_data, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 4)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

        if "outlier_report" in locals():
            outlier_data = [
                [str(column) for column in outlier_report.columns]
            ] + [
                [str(value) for value in row]
                for row in outlier_report.values.tolist()
            ]

            table = Table(outlier_data, repeatRows=1)

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 7)
            ]))

            elements.append(table)

        elements.append(Spacer(1, 15))

        # Correlation Analysis
        elements.append(
            Paragraph("4. Correlation Analysis", styles["Heading2"])
        )

        numeric_df = df_clean.select_dtypes(include="number")
        correlation_matrix = numeric_df.corr()
        correlation_data = [
            ["Column"] + [
                str(column) for column in correlation_matrix.columns
            ]
        ]

        for index, row in correlation_matrix.iterrows():
            correlation_data.append(
                [str(index)] + [
                    str(round(value, 2)) for value in row
                ]
            )

        table = Table(correlation_data, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 15))

        # Automated Insights
        elements.append(
            Paragraph("5. Automated Insights", styles["Heading2"])
        )

        for number, insight in enumerate(insights, start=1):
            elements.append(
                Paragraph(
                    f"{number}. {insight}",
                    styles["BodyText"]
                )
            )
            elements.append(Spacer(1, 6))

        document.build(elements)

        buffer.seek(0)

        return buffer.getvalue()

    # Generate PDF
    pdf_file = generate_pdf_report()

    st.download_button(
        label="Download Complete PDF Report",
        data=pdf_file,
        file_name="Automated_Data_Analysis_Report.pdf",
        mime="application/pdf"
    )

    # STAGE 12: COMPREHENSIVE EXCEL REPORT GENERATION

    st.subheader("Excel Report Generation")

    from io import BytesIO

    def generate_excel_report():

        excel_buffer = BytesIO()

        # Create Excel workbook
        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            # Sheet 1: Dataset Overview
            overview = pd.DataFrame({
                "Metric": [
                    "Original Rows",
                    "Original Columns",
                    "Cleaned Rows",
                    "Duplicate Rows Removed",
                    "Original Missing Values",
                    "Remaining Missing Values"
                ],
                "Value": [
                    len(df),
                    len(df.columns),
                    len(df_clean),
                    duplicates_removed,
                    int(df.isnull().sum().sum()),
                    int(df_clean.isnull().sum().sum())
                ]
            })

            overview.to_excel(
                writer,
                sheet_name="Dataset Overview",
                index=False
            )

            # Sheet 2: Original Dataset
            df.to_excel(
                writer,
                sheet_name="Original Dataset",
                index=False
            )

            # Sheet 3: Cleaned Dataset
            df_clean.to_excel(
                writer,
                sheet_name="Cleaned Dataset",
                index=False
            )

            # Sheet 4: Data Quality
            quality_report.to_excel(
                writer,
                sheet_name="Data Quality"
            )

            # Sheet 5: Numerical Analysis
            if not numerical_df.empty:

                numerical_report.to_excel(
                    writer,
                    sheet_name="Numerical Analysis"
                )

            # Sheet 6: Categorical Analysis
            categorical_frames = []

            for column in categorical_columns:

                frequency = df_clean[column].value_counts(
                    dropna=False
                )

                percentage = (
                    frequency / len(df_clean) * 100
                ).round(2)

                temp = pd.DataFrame({
                    "Column": column,
                    "Category": frequency.index.astype(str),
                    "Frequency": frequency.values,
                    "Percentage": percentage.values
                })

                categorical_frames.append(temp)

            if categorical_frames:

                categorical_report = pd.concat(
                    categorical_frames,
                    ignore_index=True
                )

                categorical_report.to_excel(
                    writer,
                    sheet_name="Categorical Analysis",
                    index=False
                )

            # Sheet 7: Outlier Analysis
            if "outlier_report" in globals() or "outlier_report" in locals():

                outlier_report.to_excel(
                    writer,
                    sheet_name="Outlier Analysis",
                    index=False
                )

            # Sheet 8: Correlation Analysis
            if "correlation_matrix" in globals() or "correlation_matrix" in locals():

                correlation_matrix.to_excel(
                    writer,
                    sheet_name="Correlation Analysis"
                )

            # Sheet 9: Automated Insights
            insights_report = pd.DataFrame({
                "Automated Insights": insights
            })

            insights_report.to_excel(
                writer,
                sheet_name="Automated Insights",
                index=False
            )

        excel_buffer.seek(0)

        return excel_buffer.getvalue()

    # Generate Excel Workbook
    excel_file = generate_excel_report()

    st.download_button(
        label="Download Complete Excel Report",
        data=excel_file,
        file_name="Automated_Data_Analysis_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # ============================================
# STATIC DATA VISUALIZATION PDF REPORT
# ============================================

def generate_visualization_pdf():

    st.subheader("Visual Charts Generation")

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(pdf_buffer)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Data Visualization Report", styles["Title"])
    )
    elements.append(Spacer(1, 20))

    numeric_data = df_clean.select_dtypes(include="number")

    categorical_data = df_clean.select_dtypes(
        include=["object", "category"]
    )

    # Function to add chart images
    def add_chart(fig):

        chart_buffer = BytesIO()

        fig.savefig(
            chart_buffer,
            format="png",
            dpi=150,
            bbox_inches="tight"
        )

        plt.close(fig)
        chart_buffer.seek(0)

        elements.append(
            RLImage(chart_buffer, width=450, height=280)
        )

        elements.append(Spacer(1, 25))

    # 1. CORRELATION HEATMAP
    if numeric_data.shape[1] >= 2:

        fig, ax = plt.subplots(figsize=(9, 6))

        sns.heatmap(
            numeric_data.corr(),
            annot=True,
            cmap="coolwarm",
            fmt=".2f",
            ax=ax
        )

        ax.set_title("Correlation Heatmap")

        add_chart(fig)

    # 2. NUMERICAL DISTRIBUTION
    for column in numeric_data.columns[:5]:

        fig, ax = plt.subplots(figsize=(8, 5))

        sns.histplot(
            numeric_data[column].dropna(),
            kde=True,
            ax=ax
        )

        ax.set_title(f"Distribution of {column}")

        add_chart(fig)

    # 3. CATEGORICAL BAR CHARTS
    for column in categorical_data.columns[:5]:

        fig, ax = plt.subplots(figsize=(8, 5))

        categorical_data[column].astype(str).value_counts().head(10).plot(
            kind="bar",
            ax=ax
        )

        ax.set_title(f"Category Distribution: {column}")
        ax.set_ylabel("Frequency")

        plt.xticks(rotation=45, ha="right")

        add_chart(fig)

    # 4. SCATTER PLOT
    if numeric_data.shape[1] >= 2:

        fig, ax = plt.subplots(figsize=(8, 5))

        sns.scatterplot(
            data=numeric_data,
            x=numeric_data.columns[0],
            y=numeric_data.columns[1],
            ax=ax
        )

        ax.set_title("Numerical Relationship")

        add_chart(fig)

    document.build(elements)

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()


# ============================================
# DOWNLOAD VISUALIZATION PDF
# ============================================

if "df_clean" in globals():

    visualization_pdf = generate_visualization_pdf()

    st.download_button(
        label="Download Visualization PDF",
        data=visualization_pdf,
        file_name="Data_Visualization_Report.pdf",
        mime="application/pdf"
    )

    st.markdown("---")

st.markdown(
    """
    <div style="text-align: center; color: gray; font-size: 13px;">
        © 2026 Vivek Jadhav | Developed using Python & Streamlit
    </div>
    """,
    unsafe_allow_html=True
)



