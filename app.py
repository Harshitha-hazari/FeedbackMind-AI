
import streamlit as st
import pandas as pd
import plotly.express as px
import io
from modules.trend_analysis import (
    get_daily_trends,
    get_category_trends,
    compare_weekly_periods
)
from modules.decision_memory import (
    initialize_decision_table,
    save_decision,
    get_all_decisions,
    update_decision_outcome
)
from modules.analysis import analyze_feedback
from modules.explainability import explain_feedback

from database.db import initialize_database, get_all_feedback
from modules.memory import process_feedback_batch
from modules.agent import run_agent
from modules.tools import cluster_stored_feedback, get_memory_summary


st.set_page_config(
    page_title="FeedbackMind AI",
    page_icon="🧠",
    layout="wide"
)

initialize_database()
initialize_decision_table()

st.title("🧠 FeedbackMind AI")
st.caption(
    "Memory-driven customer feedback intelligence and issue analysis"
)

# Sidebar: AI Agent
st.sidebar.header("Ask FeedbackMind AI")

question = st.sidebar.text_input(
    "Ask a question about customer feedback",
    placeholder="What are the recurring issues?"
)

if st.sidebar.button("Ask Agent"):
    if question.strip():
        with st.spinner("Analysing stored feedback..."):
            response = run_agent(question)

        st.sidebar.success(response["answer"])
        st.sidebar.write("Tool used:", response["tool_used"])

        if response["evidence"]:
            st.sidebar.write("Evidence:")
            st.sidebar.json(response["evidence"])

# Main dashboard
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Dashboard",
    "Analyse Feedback",
    "Issue Clusters",
    "Memory",
    "Historical Trends",
    "Decision Memory",
    "Explainability"
])


# TAB 1: Dashboard
with tab1:
    st.header("Feedback Overview")

    summary = get_memory_summary()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Feedback", summary["total_feedback"])

    negative_count = summary["sentiment_distribution"].get(
        "NEGATIVE", 0
    )
    col2.metric("Negative Feedback", negative_count)

    high_count = (
        summary["priority_distribution"].get("HIGH", 0)
        + summary["priority_distribution"].get("CRITICAL", 0)
    )
    col3.metric("High / Critical Priority", high_count)

    st.subheader("Sentiment Distribution")

    sentiment_data = pd.DataFrame(
        list(summary["sentiment_distribution"].items()),
        columns=["Sentiment", "Count"]
    )

    if not sentiment_data.empty:
        figure = px.pie(
            sentiment_data,
            names="Sentiment",
            values="Count",
            title="Customer Sentiment"
        )
        st.plotly_chart(figure, use_container_width=True)
    else:
        st.info("No feedback has been stored yet.")

    st.subheader("Priority Distribution")

    priority_data = pd.DataFrame(
        list(summary["priority_distribution"].items()),
        columns=["Priority", "Count"]
    )

    if not priority_data.empty:
        figure = px.bar(
            priority_data,
            x="Priority",
            y="Count",
            title="Feedback Priority"
        )
        st.plotly_chart(figure, use_container_width=True)



with tab2:
    st.header("Analyse Customer Feedback")

    input_method = st.radio(
        "Choose input method",
        ["Manual Entry", "CSV Upload"],
        horizontal=True
    )

    if input_method == "Manual Entry":
        feedback_text = st.text_area(
            "Enter feedback (one message per line)",
            height=180,
            placeholder="Enter customer feedback..."
        )

        if st.button("Analyse Feedback"):
            feedback_list = [
                line.strip()
                for line in feedback_text.splitlines()
                if line.strip()
            ]

            if not feedback_list:
                st.warning("Please enter at least one feedback message.")
            else:
                with st.spinner("Analysing feedback..."):
                    result = process_feedback_batch(feedback_list)

                st.success("Feedback analysis completed.")

                st.subheader("Analysis Summary")
                st.json(result["summary"])

                st.subheader("Category Comparison")
                st.json(result["category_comparison"])

    else:
        st.write("Upload a CSV file containing customer feedback.")

        uploaded_file = st.file_uploader(
            "Choose CSV file",
            type=["csv"]
        )

        if uploaded_file is not None:
            try:
                dataframe = pd.read_csv(uploaded_file)

                st.subheader("CSV Preview")
                st.dataframe(dataframe.head(10), use_container_width=True)

                if "feedback" not in dataframe.columns:
                    st.error(
                        "CSV must contain a column named 'feedback'."
                    )

                else:
                    st.success(
                        f"{len(dataframe)} rows found."
                    )

                    if st.button("Analyse Uploaded CSV"):
                        feedback_list = (
                            dataframe["feedback"]
                            .dropna()
                            .astype(str)
                            .tolist()
                        )

                        if not feedback_list:
                            st.warning(
                                "No valid feedback messages found."
                            )
                        else:
                            customer_ids = None

                            if "customer_id" in dataframe.columns:
                                valid_rows = dataframe[
                                    dataframe["feedback"].notna()
                                ]
                                customer_ids = (
                                    valid_rows["customer_id"]
                                    .fillna("")
                                    .astype(str)
                                    .tolist()
                                )

                            with st.spinner(
                                "Processing uploaded feedback..."
                            ):
                                result = process_feedback_batch(
                                    feedback_list,
                                    customer_ids=customer_ids
                                )

                            st.success(
                                "CSV feedback analysis completed."
                            )

                            st.subheader("Analysis Summary")
                            st.json(result["summary"])

                            st.subheader("Category Comparison")
                            st.json(result["category_comparison"])

                            analysed_records = get_all_feedback()
                            saved_ids = set(result["saved_ids"])

                            exported_records = [
                                record for record in analysed_records
                                if record["id"] in saved_ids
                            ]

                            if exported_records:
                                export_df = pd.DataFrame(
                                    exported_records
                                )

                                export_df["aspects"] = (
                                    export_df["aspects"].apply(
                                        lambda value: str(value)
                                    )
                                )

                                csv_data = export_df.to_csv(
                                    index=False
                                ).encode("utf-8")

                                st.download_button(
                                    "Download Analysis Results",
                                    data=csv_data,
                                    file_name="feedbackmind_analysis.csv",
                                    mime="text/csv"
                                )

            except Exception as error:
                st.error(f"Unable to process CSV: {error}")



# TAB 3: Semantic issue clusters
with tab3:
    st.header("Recurring Customer Issues")

    if st.button("Discover Issue Clusters"):
        try:
            with st.spinner("Finding semantically similar complaints..."):
                clusters = cluster_stored_feedback()

            if not clusters:
                st.info("No feedback is available for clustering.")
            else:
                st.success(f"Discovered {len(clusters)} clusters.")

                for cluster in clusters:
                    with st.expander(
                        f"{cluster['issue']} — {cluster['count']} records"
                    ):
                        st.write(
                            "Average similarity:",
                            cluster["average_similarity"]
                        )

                        for feedback in cluster["feedback"]:
                            st.write("•", feedback)

        except Exception as error:
            st.error(f"Clustering failed: {error}")


# TAB 4: Persistent memory
with tab4:
    st.header("Stored Customer Feedback")

    records = get_all_feedback()

    if records:
        dataframe = pd.DataFrame(records)

        display_columns = [
            "id",
            "feedback_text",
            "sentiment",
            "priority",
            "created_at"
        ]

        st.dataframe(
            dataframe[display_columns],
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"{len(records)} records stored in SQLite memory.")

    else:
        st.info("No stored feedback is available.")


with tab5:
    st.header("Historical Trend Analysis")

    records = get_all_feedback()

    if not records:
        st.info("No feedback records available yet.")

    else:
        st.subheader("Daily Feedback Volume")

        daily_data = get_daily_trends(records)

        if not daily_data.empty:
            daily_chart = px.line(
                daily_data,
                x="date",
                y="total_feedback",
                markers=True,
                title="Daily Feedback Volume"
            )

            st.plotly_chart(
                daily_chart,
                use_container_width=True
            )

        st.divider()

        st.subheader("Category-wise Complaint Analysis")

        category_data = get_category_trends(records)

        if not category_data.empty:
            category_chart = px.bar(
                category_data,
                x="category",
                y="feedback_count",
                title="Feedback by Complaint Category",
                text="feedback_count"
            )

            st.plotly_chart(
                category_chart,
                use_container_width=True
            )

            st.dataframe(
                category_data,
                use_container_width=True
            )

        st.divider()

        st.subheader("Weekly Issue Growth Detection")

        weekly_result = compare_weekly_periods(records)

        if weekly_result["status"] == "success":
            col1, col2 = st.columns(2)

            col1.metric(
                "Previous 7-day feedback",
                weekly_result["previous_feedback"]
            )

            col2.metric(
                "Latest 7-day feedback",
                weekly_result["current_feedback"]
            )

            st.write(
                "Previous period:",
                weekly_result["previous_period"]
            )

            st.write(
                "Current period:",
                weekly_result["current_period"]
            )

            comparison_df = pd.DataFrame(
                weekly_result["comparison"]
            )

            st.dataframe(
                comparison_df,
                use_container_width=True
            )

            increasing = comparison_df[
                comparison_df["status"] == "INCREASING"
            ]

            if not increasing.empty:
                st.warning(
                    "Some complaint categories have increased "
                    "as a share of feedback."
                )
                st.dataframe(
                    increasing,
                    use_container_width=True
                )
            else:
                st.success(
                    "No increasing complaint categories detected."
                )

        else:
            st.info(weekly_result["message"])

            if "current_feedback" in weekly_result:
                st.write(
                    "Latest period records:",
                    weekly_result["current_feedback"]
                )

                st.write(
                    "Previous period records:",
                    weekly_result["previous_feedback"]
                )


with tab6:
    st.header("Decision Memory")
    st.caption(
        "Record decisions and track their observed outcomes."
    )

    st.subheader("Record a New Decision")

    with st.form("decision_form"):
        issue_category = st.selectbox(
            "Issue Category",
            [
                "Delivery",
                "Product Quality",
                "Customer Support",
                "Payment",
                "Refund",
                "Pricing",
                "Packaging",
                "User Experience",
                "Other"
            ]
        )

        decision_text = st.text_area(
            "Decision / Action Taken",
            placeholder="Describe the action decided upon..."
        )

        expected_outcome = st.text_area(
            "Expected Outcome",
            placeholder="What improvement do you expect?"
        )

        submit_decision = st.form_submit_button(
            "Save Decision"
        )

        if submit_decision:
            if not decision_text.strip():
                st.error("Please enter a decision.")
            else:
                decision_id = save_decision(
                    issue_category,
                    decision_text,
                    expected_outcome
                )

                st.success(
                    f"Decision #{decision_id} saved successfully."
                )

    st.divider()

    st.subheader("Previously Recorded Decisions")

    decisions = get_all_decisions()

    if not decisions:
        st.info("No decisions recorded yet.")

    else:
        for decision in decisions:
            with st.expander(
                f"Decision #{decision['id']} - "
                f"{decision['issue_category']} "
                f"({decision['status']})"
            ):
                st.write(
                    "**Decision:**",
                    decision["decision_text"]
                )

                st.write(
                    "**Expected Outcome:**",
                    decision["expected_outcome"] or "Not specified"
                )

                st.write(
                    "**Recorded On:**",
                    decision["created_at"]
                )

                if decision["status"] == "PENDING":
                    with st.form(
                        f"outcome_form_{decision['id']}"
                    ):
                        actual_outcome = st.text_area(
                            "Observed Outcome",
                            key=f"outcome_{decision['id']}",
                            placeholder=(
                                "Describe what happened after "
                                "the decision was implemented..."
                            )
                        )

                        submit_outcome = st.form_submit_button(
                            "Record Outcome"
                        )

                        if submit_outcome:
                            if not actual_outcome.strip():
                                st.error(
                                    "Please enter the observed outcome."
                                )
                            else:
                                update_decision_outcome(
                                    decision["id"],
                                    actual_outcome
                                )

                                st.success(
                                    "Outcome recorded successfully."
                                )

                                st.rerun()

                else:
                    st.write(
                        "**Observed Outcome:**",
                        decision["actual_outcome"]
                    )

                    st.write(
                        "**Reviewed On:**",
                        decision["reviewed_at"]
                    )


# -----------------------------------------
# TAB 7: EXPLAINABLE AI
# -----------------------------------------

with tab7:

    st.header("Explainable AI")
    st.write(
        "Understand why FeedbackMind AI classified "
        "a customer feedback message in a particular way."
    )

    feedback_input = st.text_area(
        "Enter customer feedback",
        placeholder=(
            "Example: The product quality is excellent, "
            "but delivery was late."
        ),
        height=120,
        key="explainability_feedback"
    )

    if st.button("Analyse and Explain", key="explain_feedback_button"):

        if not feedback_input.strip():

            st.warning("Please enter customer feedback.")

        else:

            try:

                # Run existing analysis engine
                analysis_result = analyze_feedback(feedback_input)

                # Generate explanation
                explanation_result = explain_feedback(
                    analysis_result
                )

                st.divider()

                st.subheader("Analysis Results")

                sentiment = explanation_result[
                    "overall_sentiment"
                ]

                st.metric(
                    "Overall Sentiment",
                    sentiment
                )

                st.subheader("Aspect-wise Explanation")

                aspects = explanation_result[
                    "aspect_explanations"
                ]

                if aspects:

                    for item in aspects:

                        with st.expander(
                            f"{item['aspect']} — {item['sentiment']}"
                        ):

                            st.write("Positive evidence")

                            if item["positive_evidence"]:
                                for phrase in item["positive_evidence"]:
                                    st.success(phrase)
                            else:
                                st.write("No positive phrase matched.")

                            st.write("Negative evidence")

                            if item["negative_evidence"]:
                                for phrase in item["negative_evidence"]:
                                    st.error(phrase)
                            else:
                                st.write("No negative phrase matched.")

                else:

                    st.info("No specific aspects were identified.")

                st.divider()

                col1, col2 = st.columns(2)

                with col1:

                    st.subheader("Detected Emotions")

                    for emotion in explanation_result["emotions"]:
                        st.write(f"• {emotion}")

                with col2:

                    st.subheader("Detected Intents")

                    for intent in explanation_result["intents"]:
                        st.write(f"• {intent}")

                st.divider()

                st.subheader("Urgency Assessment")

                urgency = explanation_result["urgency"]

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Priority",
                        urgency.get("priority", "UNKNOWN")
                    )

                with col2:
                    st.metric(
                        "Urgency Score",
                        urgency.get("score", 0)
                    )

                st.divider()

                st.subheader("Human-readable Explanation")

                st.info(
                    explanation_result["explanation"]
                )

                st.caption(
                    "These explanations reflect the existing "
                    "keyword-based and VADER analysis rules. "
                    "They are supporting evidence, not proof "
                    "that a prediction is correct."
                )

            except Exception as error:

                st.error(
                    f"Analysis failed: {error}"
                )

