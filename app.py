
import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt


st.set_page_config(
    page_title="Student Performance Analysis",
    layout="wide"
)

CSV_FILE = "StudentPerformanceFactors - StudentPerformanceFactors.csv"
DB_FILE = "student_performance.db"


@st.cache_data
def load_data():
    data = pd.read_csv(CSV_FILE)

    def performance(score):
        if score < 60:
            return "Low"
        elif score < 80:
            return "Average"
        else:
            return "High"

    data["Performance_Category"] = data["Exam_Score"].apply(performance)

    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error("CSV dataset not found. Please upload the dataset.")
    st.stop()


def performance(score):
    if score < 60:
        return "Low"
    elif score < 80:
        return "Average"
    else:
        return "High"



conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Hours_Studied INTEGER,
    Attendance INTEGER,
    Parental_Involvement TEXT,
    Access_to_Resources TEXT,
    Motivation_Level TEXT,
    Gender TEXT,
    Exam_Score INTEGER,
    Performance_Category TEXT
)
""")

cursor.execute("SELECT COUNT(*) FROM students")

if cursor.fetchone()[0] == 0:

    records = df[[
        "Hours_Studied",
        "Attendance",
        "Parental_Involvement",
        "Access_to_Resources",
        "Motivation_Level",
        "Gender",
        "Exam_Score",
        "Performance_Category"
    ]].values.tolist()

    cursor.executemany("""
    INSERT INTO students (
        Hours_Studied, Attendance,
        Parental_Involvement, Access_to_Resources,
        Motivation_Level, Gender,
        Exam_Score, Performance_Category
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, records)

    conn.commit()



st.sidebar.title("Student Performance Analytics and Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        "NumPy and Pandas",
        "Data Exploration and Visualization",
        "Database Management"
    ]
)


if page == "NumPy and Pandas":

    st.title("NumPy and Pandas")
    st.write("Student dataset analysis using NumPy and Pandas.")

    st.subheader("First 10 Records")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Dataset Information")

    df.info()

    st.write("Number of Rows and Columns:", df.shape)
    st.write("Column Data Types:")
    st.dataframe(df.dtypes.rename("Data Type"))

    st.subheader("Missing Values")
    st.dataframe(df.isnull().sum().rename("Missing Values"))

    complete_rows = df.dropna()
    st.write("Shape after dropna():", complete_rows.shape)

    st.subheader("Exam Score Statistics")

    score = df["Exam_Score"]

    col1, col2, col3 = st.columns(3)

    col1.metric("Mean", round(np.mean(score), 2))
    col2.metric("Median", round(np.median(score), 2))
    col3.metric("Standard Deviation", round(np.std(score, ddof=1), 2))

    col4, col5, col6 = st.columns(3)

    col4.metric("Maximum", score.max())
    col5.metric("Minimum", score.min())
    col6.metric("Students Above 80", int((score > 80).sum()))

    st.subheader("Updated DataFrame")

    updated_df = df.copy()

    total_hours = updated_df["Hours_Studied"].sum()

    if total_hours != 0:
        updated_df["study_efficiency"] = (
            updated_df["Exam_Score"] / total_hours * 100
        )
    else:
        updated_df["study_efficiency"] = 0

    st.dataframe(updated_df, use_container_width=True)




elif page == "Data Exploration and Visualization":

    st.title("Data Exploration and Visualization")
    st.write("Explore and analyze student performance.")

    st.sidebar.subheader("Filters")

    gender = st.sidebar.multiselect(
        "Gender",
        sorted(df["Gender"].dropna().unique()),
        default=sorted(df["Gender"].dropna().unique())
    )

    parental = st.sidebar.multiselect(
        "Parental Involvement",
        sorted(df["Parental_Involvement"].dropna().unique()),
        default=sorted(df["Parental_Involvement"].dropna().unique())
    )

    resources = st.sidebar.multiselect(
        "Access to Resources",
        sorted(df["Access_to_Resources"].dropna().unique()),
        default=sorted(df["Access_to_Resources"].dropna().unique())
    )

    motivation = st.sidebar.multiselect(
        "Motivation Level",
        sorted(df["Motivation_Level"].dropna().unique()),
        default=sorted(df["Motivation_Level"].dropna().unique())
    )

    filtered_df = df[
        (df["Gender"].isin(gender)) &
        (df["Parental_Involvement"].isin(parental)) &
        (df["Access_to_Resources"].isin(resources)) &
        (df["Motivation_Level"].isin(motivation))
    ]

    st.subheader("Overall Statistics")

    if not filtered_df.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Exam Score",
            round(filtered_df["Exam_Score"].mean(), 2)
        )

        col2.metric(
            "Average Attendance",
            round(filtered_df["Attendance"].mean(), 2)
        )

        col3.metric(
            "Average Study Hours",
            round(filtered_df["Hours_Studied"].mean(), 2)
        )

    else:
        st.warning("No students found for the selected filters.")

    st.write("Total Students:", len(filtered_df))

    if not filtered_df.empty:

        st.divider()

        st.subheader("Visualizations")

        col1, col2 = st.columns(2)

        with col1:
            st.write("Average Exam Score by Gender")

            gender_score = filtered_df.groupby("Gender")[
                "Exam_Score"
            ].mean()

            st.bar_chart(gender_score)

        with col2:
            st.write("Performance Category Distribution")

            category_counts = filtered_df[
                "Performance_Category"
            ].value_counts()

            fig, ax = plt.subplots()

            ax.pie(
                category_counts,
                labels=category_counts.index,
                autopct="%1.1f%%",
                startangle=90
            )

            ax.set_title("Performance Distribution")

            st.pyplot(fig)
            plt.close(fig)

        col3, col4 = st.columns(2)

        with col3:
            st.write("Distribution of Exam Scores")

            fig, ax = plt.subplots()

            ax.hist(
                filtered_df["Exam_Score"],
                bins=10,
                edgecolor="black"
            )

            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            ax.set_title("Exam Score Distribution")

            st.pyplot(fig)
            plt.close(fig)

        with col4:
            st.write("Study Hours vs Exam Scores")

            st.scatter_chart(
                filtered_df,
                x="Hours_Studied",
                y="Exam_Score"
            )

        st.divider()

        st.subheader("Parental Involvement Comparison")

        summary = filtered_df.groupby(
            "Parental_Involvement"
        )["Exam_Score"].mean().reset_index()

        summary.columns = [
            "Parental Involvement",
            "Average Exam Score"
        ]

        st.dataframe(summary, use_container_width=True)

        st.subheader("Download Filtered Data")

        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV",
            data=csv,
            file_name="filtered_students.csv",
            mime="text/csv"
        )




elif page == "Database Management":

    st.title("Database Management")
    st.write("Student record management using SQLite.")

    cursor.execute("SELECT COUNT(*) FROM students")
    total_records = cursor.fetchone()[0]

    col1, col2 = st.columns(2)

    col1.metric("Database", DB_FILE)
    col2.metric("Total Student Records", total_records)

    st.divider()

    operation = st.selectbox(
        "Select Operation",
        [
            "View Students",
            "Add Student",
            "Update Student",
            "Delete Student"
        ]
    )

    

    if operation == "View Students":

        st.subheader("Student Records")

        db_df = pd.read_sql_query(
            "SELECT * FROM students",
            conn
        )

        st.dataframe(db_df, use_container_width=True)

    

    elif operation == "Add Student":

        st.subheader("Add Student")

        with st.form("add_student"):

            hours = st.number_input("Hours Studied", min_value=0)

            attendance = st.number_input(
                "Attendance",
                min_value=0,
                max_value=100
            )

            parental_value = st.selectbox(
                "Parental Involvement",
                ["Low", "Medium", "High"]
            )

            resource_value = st.selectbox(
                "Access to Resources",
                ["Low", "Medium", "High"]
            )

            motivation_value = st.selectbox(
                "Motivation Level",
                ["Low", "Medium", "High"]
            )

            gender_value = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            score = st.number_input(
                "Exam Score",
                min_value=0,
                max_value=100
            )

            submit = st.form_submit_button("Add Student")

            if submit:

                cursor.execute("""
                INSERT INTO students (
                    Hours_Studied, Attendance,
                    Parental_Involvement, Access_to_Resources,
                    Motivation_Level, Gender,
                    Exam_Score, Performance_Category
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    hours,
                    attendance,
                    parental_value,
                    resource_value,
                    motivation_value,
                    gender_value,
                    score,
                    performance(score)
                ))

                conn.commit()

                st.success("Student added successfully!")
                st.rerun()



    elif operation == "Update Student":

        st.subheader("Update Student")

        with st.form("update_student"):

            student_id = st.number_input(
                "Student ID",
                min_value=1,
                step=1
            )

            new_score = st.number_input(
                "New Exam Score",
                min_value=0,
                max_value=100
            )

            new_attendance = st.number_input(
                "New Attendance",
                min_value=0,
                max_value=100
            )

            new_hours = st.number_input(
                "New Study Hours",
                min_value=0
            )

            submit = st.form_submit_button("Update Student")

            if submit:

                cursor.execute("""
                UPDATE students
                SET Exam_Score = ?,
                    Attendance = ?,
                    Hours_Studied = ?,
                    Performance_Category = ?
                WHERE Student_ID = ?
                """, (
                    new_score,
                    new_attendance,
                    new_hours,
                    performance(new_score),
                    student_id
                ))

                conn.commit()

                if cursor.rowcount > 0:
                    st.success("Student updated successfully!")
                else:
                    st.warning("Student ID not found.")

                st.rerun()


    elif operation == "Delete Student":

        st.subheader("Delete Student")

        student_id = st.number_input(
            "Student ID",
            min_value=1,
            step=1
        )

        if st.button("Delete Student"):

            cursor.execute(
                "DELETE FROM students WHERE Student_ID = ?",
                (student_id,)
            )

            conn.commit()

            if cursor.rowcount > 0:
                st.success("Student deleted successfully!")
            else:
                st.warning("Student ID not found.")

            st.rerun()

conn.close()
