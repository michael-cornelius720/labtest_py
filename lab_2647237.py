import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
st.set_page_config(
    page_title="Student Performance Analytics and Management System",
    layout="wide",
)
st.title("Student Performance Analytics and Management System")
df = pd.read_csv("StudentPerformanceFactors.csv")
cleaned_df = df.dropna().copy()
cleaned_df["Study_Efficiency"] = np.round(
    cleaned_df["Exam_Score"] / cleaned_df["Hours_Studied"], 2
)
cleaned_df["Performance_Category"]=np.where(
    cleaned_df["Exam_Score"]>=80,"Excellent",np.where(cleaned_df["Exam_Score"]>=60,"Good","Needs Improvement"),
)
tab1,tab2,tab3=st.tabs(["Data Summary","Exploration & Visualization","Student Database"])

with tab1:
    st.subheader("First 10 Student Records")
    st.dataframe(df.head(10))

    st.subheader("Dataset Info")
    st.write(f"Rows: {df.shape[0]},Columns:{df.shape[1]}")
    df_info=pd.DataFrame({
        "Column":df.columns,
        "Non-Null Count":df.notnull().sum().values,
        "Dtype":df.dtypes.astype(str).values,
    })
    st.dataframe(df_info)
    st.subheader("Missing Values")
    missing=df.isnull().sum()
    st.dataframe(missing[missing>0].rename("Missing Count"))
    st.write(f"Rows after removing missing values: {len(cleaned_df)}")
    st.subheader("NumPy Summary Statistics")
    exam_scores=cleaned_df["Exam_Score"].to_numpy()
    hours_studied=cleaned_df["Hours_Studied"].to_numpy()
    c1,c2,c3 =st.columns(3)
    c1.metric("Mean Exam Score", f"{np.mean(exam_scores):.2f}")
    c2.metric("Median Exam Score", f"{np.median(exam_scores):.2f}")
    c3.metric("Std Dev Exam Score", f"{np.std(exam_scores):.2f}")
    c4,c5,c6=st.columns(3)
    c4.metric("Min Hours Studied", int(np.min(hours_studied)))
    c5.metric("Max Hours Studied", int(np.max(hours_studied)))
    c6.metric("Students Scoring Above 80", int(np.sum(exam_scores>80)))
    st.subheader("Study Efficiency & Performance Category")
    st.dataframe(cleaned_df["Performance_Category"].value_counts().rename("Count"))
    st.dataframe(cleaned_df[["Hours_Studied","Attendance","Gender","Exam_Score","Study_Efficiency","Performance_Category"]].head(20))

with tab2:
    st.subheader("Filter Students")
    f1,f2,f3,f4=st.columns(4)
    gender_opts=sorted(cleaned_df["Gender"].unique())
    parental_opts=sorted(cleaned_df["Parental_Involvement"].unique())
    resource_opts=sorted(cleaned_df["Access_to_Resources"].unique())
    motivation_opts=sorted(cleaned_df["Motivation_Level"].unique())
    selected_gender=f1.multiselect("Gender", gender_opts, default=gender_opts)
    selected_parental=f2.multiselect("Parental Involvement", parental_opts, default=parental_opts)
    selected_resources=f3.multiselect("Access to Resources", resource_opts, default=resource_opts)
    selected_motivation=f4.multiselect("Motivation Level", motivation_opts, default=motivation_opts)
    filtered_df = cleaned_df[cleaned_df["Gender"].isin(selected_gender)& cleaned_df["Parental_Involvement"].isin(selected_parental)
        & cleaned_df["Access_to_Resources"].isin(selected_resources)& cleaned_df["Motivation_Level"].isin(selected_motivation)]
    if filtered_df.empty:
        st.warning("No records match the selected filters.")
    else:
        st.subheader("Overall Student Stats")
        m1,m2,m3=st.columns(3)
        m1.metric("Average Exam Score", f"{filtered_df['Exam_Score'].mean():.2f}")
        m2.metric("Average Attendance", f"{filtered_df['Attendance'].mean():.2f}%")
        m3.metric("Average Study Hours", f"{filtered_df['Hours_Studied'].mean():.2f}")
        st.subheader("Visualizations")
        r1_left,r1_right=st.columns(2)
        with r1_left:
            fig,ax=plt.subplots(figsize=(6,4))
            gender_avg=filtered_df.groupby("Gender")["Exam_Score"].mean()
            ax.bar(gender_avg.index,gender_avg.values,color=["steelblue","coral"])
            ax.set_title("Average Exam Score by Gender")
            ax.set_xlabel("Gender")
            ax.set_ylabel("Average Exam Score")
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        with r1_right:
            cat_counts=filtered_df["Performance_Category"].value_counts()
            total=cat_counts.sum()
            labels=[f"{k}: {v} ({v/total*100:.1f}%)" for k,v in cat_counts.items()]
            fig,ax=plt.subplots(figsize=(6,4))
            ax.pie(cat_counts,autopct=lambda p:f"{p:.1f}%" if p>=5 else "",startangle=140,colors=["steelblue","coral","seagreen"][:len(cat_counts)])
            ax.axis("equal")
            ax.set_title("Performance Category Distribution")
            ax.legend(labels,loc="upper center",bbox_to_anchor=(0.5,-0.02),fontsize=9,frameon=False)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        r2_left,r2_right=st.columns(2)
        with r2_left:
            fig,ax=plt.subplots(figsize=(6,4))
            ax.hist(filtered_df["Exam_Score"],bins=20,color="steelblue",edgecolor="white")
            ax.set_title("Distribution of Student Exam Scores")
            ax.set_xlabel("Exam Score")
            ax.set_ylabel("Number of Students")
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        with r2_right:
            fig,ax=plt.subplots(figsize=(6,4))
            ax.scatter(filtered_df["Hours_Studied"],filtered_df["Exam_Score"],alpha=0.5,s=20)
            ax.set_title("Hours Studied vs Exam Score")
            ax.set_xlabel("Hours Studied")
            ax.set_ylabel("Exam Score")
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        st.subheader("Average Exam Score by Parental Involvement")
        parental_summary=(filtered_df.groupby("Parental_Involvement", as_index=False)["Exam_Score"].mean().rename(columns={"Exam_Score": "Average Exam Score"}).round(2))
        st.dataframe(parental_summary, hide_index=True)
        st.download_button(label="Download Filtered Records as CSV",data=filtered_df.to_csv(index=False),file_name="filtered_student_records.csv",mime="text/csv",)
def get_conn():
    return sqlite3.connect("student_db.db")
def calc_metrics(hours,score):
    eff=round(score/hours,2) if hours > 0 else 0.0
    if score>=80:
        out="Excellent"
    elif score>=60:
        out="Good"
    else:
        out="Needs Improvement"
    return eff,out
def init_db(source_df):
    with get_conn() as conn:
        conn.execute("""
            create table if not exists student (student_id integer primary key,gender text,age integer,hours_studied integer,
                attendance integer,exam_score integer,parental_involvement text,access_to_resources text,motivation_level text,sleep_hours integer,previous_scores integer,extracurricular_activities text,internet_access text,tutoring_sessions integer,
                family_income text,teacher_quality text,school_type text,peer_influence text,physical_activity integer,learning_disabilities text,
                parental_education_level text,distance_from_home text,study_efficiency real,performance_category text)
            """)
        count=conn.execute("select count(*) from student").fetchone()[0]
        if count==0:
            rows=[]
            for idx,row in enumerate(source_df.itertuples(index=False), start=1):
                rows.append((idx,row.Gender,None,
                    int(row.Hours_Studied),
                    int(row.Attendance),
                    int(row.Exam_Score),
                    row.Parental_Involvement,
                    row.Access_to_Resources,
                    row.Motivation_Level,
                    int(row.Sleep_Hours),
                    int(row.Previous_Scores),
                    row.Extracurricular_Activities,
                    row.Internet_Access,
                    int(row.Tutoring_Sessions),
                    row.Family_Income,
                    row.Teacher_Quality,
                    row.School_Type,
                    row.Peer_Influence,
                    int(row.Physical_Activity),
                    row.Learning_Disabilities,
                    row.Parental_Education_Level,
                    row.Distance_from_Home,
                    float(row.Study_Efficiency),
                    row.Performance_Category,))
            conn.executemany('insert into student values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',rows,)
            conn.commit()
with tab3:
    init_db(cleaned_df)
    st.subheader("Search Student by ID")
    s_col1,s_col2=st.columns([1,3])
    search_id=s_col1.number_input("Student ID",min_value=1,step=1,value=1,key="search_id")
    if s_col1.button("Search"):
        with get_conn() as conn:
            found=pd.read_sql_query("select * from student where student_id=?",conn,params=(int(search_id),),)
        if found.empty:
            s_col2.warning(f"No student found with ID {int(search_id)}.")
        else:
            s_col2.dataframe(found, hide_index=True)
    crud_read, crud_create, crud_update, crud_delete = st.tabs(["View Records","Add Student","Update Student","Delete Student"])
    with crud_create:
        with st.form("add_student_form"):
            c1,c2,c3=st.columns(3)
            new_gender=c1.selectbox("Gender",["Male","Female"])
            new_age=c1.number_input("Age",min_value=10,max_value=100,value=18,step=1)
            new_hours=c2.number_input("Hours Studied",min_value=0,max_value=100,value=20,step=1)
            new_attendance=c2.number_input("Attendance (%)",min_value=0,max_value=100,value=85,step=1)
            new_score=c3.number_input("Exam Score",min_value=0,max_value=120,value=75,step=1)
            new_parental=c3.selectbox("Parental Involvement",["Low", "Medium", "High"],index=1)
            new_resources=c1.selectbox("Access to Resources",["Low", "Medium", "High"],index=1)
            new_motivation=c2.selectbox("Motivation Level",["Low", "Medium", "High"],index=1)
            add_btn=st.form_submit_button("Add Student")
        if add_btn:
            eff, out = calc_metrics(int(new_hours), int(new_score))
            with get_conn() as conn:
                new_id=conn.execute("select coalesce(max(student_id), 0) + 1 from student").fetchone()[0]
                conn.execute('''insert into student (student_id, gender, age, hours_studied, attendance, exam_score, parental_involvement, access_to_resources, motivation_level, study_efficiency, performance_category) 
                             values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',(int(new_id),new_gender,int(new_age),int(new_hours),int(new_attendance),int(new_score),new_parental,
                        new_resources,new_motivation,eff,out,),)
                conn.commit()
                added=pd.read_sql_query("select * from student where student_id = ?", conn, params=(int(new_id),))
            st.success(f"Student added with ID {new_id}.")
            st.dataframe(added,hide_index=True)
    with crud_update:
        upd_id=st.number_input("Student ID to Update",min_value=1,step=1,value=1,key="upd_id")
        with get_conn() as conn:
            rec_df=pd.read_sql_query("select * from student where student_id = ?", conn, params=(int(upd_id),))
        if rec_df.empty:
            st.info(f"No student found with ID:{int(upd_id)}.")
        else:
            rec=rec_df.iloc[0]
            genders=["Male", "Female"]
            levels=["Low", "Medium", "High"]
            with st.form(f"upd_form_{int(upd_id)}"):
                u1,u2,u3=st.columns(3)
                upd_gender=u1.selectbox("Gender", genders, index=genders.index(rec["gender"]) if rec["gender"] in genders else 0)
                upd_age=u1.number_input("Age", min_value=10, max_value=100, value=int(rec["age"]) if pd.notna(rec["age"]) else 18, step=1)
                upd_hours=u2.number_input("Hours Studied", min_value=0, max_value=100, value=int(rec["hours_studied"]), step=1)
                upd_attendance=u2.number_input("Attendance (%)", min_value=0, max_value=100, value=int(rec["attendance"]), step=1)
                upd_score = u3.number_input("Exam Score", min_value=0, max_value=120, value=int(rec["exam_score"]), step=1)
                upd_parental=u3.selectbox("Parental Involvement",levels,index=levels.index(rec["parental_involvement"]) if rec["parental_involvement"] in levels else 1,)
                upd_resources = u1.selectbox("Access to Resources",levels,index=levels.index(rec["access_to_resources"]) if rec["access_to_resources"] in levels else 1,)
                upd_motivation = u2.selectbox("Motivation Level",levels,index=levels.index(rec["motivation_level"]) if rec["motivation_level"] in levels else 1,)
                upd_btn = st.form_submit_button("Update Student")

            if upd_btn:
                eff, cat = calc_metrics(int(upd_hours), int(upd_score))
                with get_conn() as conn:
                    conn.execute("""update student set gender=?, age=?, hours_studied=?, attendance=?, exam_score=?, parental_involvement=?, access_to_resources=?
                    , motivation_level=?, study_efficiency=?, performance_category=? where student_id=?
                        """,(upd_gender,int(upd_age),int(upd_hours),int(upd_attendance),int(upd_score),upd_parental,upd_resources,upd_motivation,
                            eff,cat,int(upd_id),),)
                    conn.commit()
                    updated_df=pd.read_sql_query(
                        "select * from student where student_id = ?",conn,params=(int(upd_id),)
                    )
                st.success(f"Student {int(upd_id)} updated.")
                st.dataframe(updated_df,hide_index=True)
    with crud_delete:
        del_id=st.number_input("Student ID to Delete",min_value=1,step=1,value=1,key="del_id")
        with get_conn() as conn:
            del_df=pd.read_sql_query("select * from student where student_id = ?", conn, params=(int(del_id),))
        if del_df.empty:
            st.info(f"No student found with ID {int(del_id)}.")
        else:
            st.dataframe(del_df, hide_index=True)
            if st.button("Delete Student", type="primary"):
                with get_conn() as conn:
                    conn.execute("delete from student where student_id = ?", (int(del_id),))
                    conn.commit()
                st.success(f"Student {int(del_id)} deleted.")
    with crud_read:
        with get_conn() as conn:
            all_students = pd.read_sql_query(
                "select * from student order by student_id desc", conn
            )
        st.write(f"Total records in student_db: {len(all_students)}")
        st.dataframe(all_students.head(200), hide_index=True)
