
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from modules.analysis import analyze_feedback


DATASET_PATH = "data/evaluation_feedback.csv"

LABELS = [
    "POSITIVE",
    "NEGATIVE",
    "NEUTRAL",
    "MIXED"
]


def evaluate_model():

    print("\nFEEDBACKMIND AI - MODEL EVALUATION")
    print("=" * 50)

    # Load labelled dataset
    df = pd.read_csv(DATASET_PATH)

    required_columns = {"feedback", "true_sentiment"}

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "CSV must contain feedback and true_sentiment columns."
        )

    df = df.dropna(subset=["feedback", "true_sentiment"])

    df["feedback"] = df["feedback"].astype(str).str.strip()
    df["true_sentiment"] = (
        df["true_sentiment"].astype(str).str.strip().str.upper()
    )

    df = df[
        df["true_sentiment"].isin(LABELS)
        & (df["feedback"] != "")
    ].copy()

    if df.empty:
        raise ValueError("No valid evaluation records found.")

    # Generate predictions
    predictions = []

    for feedback in df["feedback"]:

        result = analyze_feedback(feedback)

        predicted = result["overall_sentiment"]["label"]

        predictions.append(predicted)

    df["predicted_sentiment"] = predictions

    # Calculate metrics
    accuracy = accuracy_score(
        df["true_sentiment"],
        df["predicted_sentiment"]
    )

    print("\nTotal evaluated records:", len(df))

    print("\nAccuracy:")
    print(f"{accuracy:.4f} ({accuracy * 100:.2f}%)")

    print("\nClassification Report:")

    print(
        classification_report(
            df["true_sentiment"],
            df["predicted_sentiment"],
            labels=LABELS,
            zero_division=0
        )
    )

    # Confusion matrix
    matrix = confusion_matrix(
        df["true_sentiment"],
        df["predicted_sentiment"],
        labels=LABELS
    )

    print("\nConfusion Matrix:")
    print("Label order:", LABELS)
    print(matrix)

    # Incorrect predictions
    incorrect = df[
        df["true_sentiment"] != df["predicted_sentiment"]
    ]

    print("\nIncorrect Predictions:")
    print("=" * 50)

    if incorrect.empty:
        print("No incorrect predictions.")
    else:
        for _, row in incorrect.iterrows():

            print("\nFeedback:", row["feedback"])
            print("Actual:", row["true_sentiment"])
            print("Predicted:", row["predicted_sentiment"])

    # Export results
    output_path = "data/evaluation_results.csv"

    df.to_csv(output_path, index=False)

    print("\nEvaluation results saved to:", output_path)
    print("\nEvaluation completed.")


if __name__ == "__main__":
    evaluate_model()
