
import pandas as pd
from collections import Counter


def extract_categories(aspects):
    """
    Extract category names from stored aspect data.
    Supports dictionary and string-based aspect records.
    """
    categories = []

    if not aspects:
        return categories

    if isinstance(aspects, str):
        return [aspects] if aspects.strip() else []

    if isinstance(aspects, list):
        for aspect in aspects:
            if isinstance(aspect, dict):
                category = (
                    aspect.get("category")
                    or aspect.get("aspect")
                    or aspect.get("name")
                )

                if category:
                    categories.append(str(category))

            elif isinstance(aspect, str):
                categories.append(aspect)

    return categories


def prepare_trend_dataframe(records):
    """
    Convert stored feedback records into a trend dataframe.
    """
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    required_columns = [
        "created_at",
        "sentiment",
        "priority",
        "aspects"
    ]

    for column in required_columns:
        if column not in df.columns:
            df[column] = None

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="coerce"
    )

    df = df.dropna(subset=["created_at"]).copy()

    df["categories"] = df["aspects"].apply(
        extract_categories
    )

    return df


def get_daily_trends(records):
    """
    Calculate daily feedback volume and sentiment distribution.
    """
    df = prepare_trend_dataframe(records)

    if df.empty:
        return pd.DataFrame()

    df["date"] = df["created_at"].dt.date

    daily = (
        df.groupby("date")
        .agg(
            total_feedback=("id", "count")
        )
        .reset_index()
    )

    sentiments = (
        df.pivot_table(
            index="date",
            columns="sentiment",
            values="id",
            aggfunc="count",
            fill_value=0
        )
        .reset_index()
    )

    return daily.merge(
        sentiments,
        on="date",
        how="left"
    ).fillna(0)


def get_category_trends(records):
    """
    Calculate category frequency and percentage of
    feedback records mentioning each category.
    """
    df = prepare_trend_dataframe(records)

    if df.empty:
        return pd.DataFrame()

    total_records = len(df)
    category_counts = Counter()

    for categories in df["categories"]:
        # Count a category only once per feedback record.
        category_counts.update(set(categories))

    results = []

    for category, count in category_counts.items():
        results.append({
            "category": category,
            "feedback_count": count,
            "feedback_percentage": round(
                (count / total_records) * 100, 2
            )
        })

    return pd.DataFrame(results).sort_values(
        "feedback_count",
        ascending=False
    ).reset_index(drop=True)


def compare_weekly_periods(records):
    """
    Compare the latest 7-day period with the previous
    7-day period using the latest stored timestamp.
    """
    df = prepare_trend_dataframe(records)

    if df.empty:
        return {
            "status": "insufficient_data",
            "message": "No valid dated feedback records found.",
            "comparison": []
        }

    latest_date = df["created_at"].max()

    current_start = (
        latest_date - pd.Timedelta(days=6)
    ).normalize()

    previous_start = (
        current_start - pd.Timedelta(days=7)
    )

    previous_end = current_start

    current_period = df[
        (df["created_at"] >= current_start)
        & (df["created_at"] < current_start + pd.Timedelta(days=7))
    ]

    previous_period = df[
        (df["created_at"] >= previous_start)
        & (df["created_at"] < previous_end)
    ]

    current_total = len(current_period)
    previous_total = len(previous_period)

    if current_total < 5 or previous_total < 5:
        return {
            "status": "insufficient_data",
            "message": (
                "At least 5 feedback records in each "
                "7-day period are required for comparison."
            ),
            "current_feedback": current_total,
            "previous_feedback": previous_total,
            "comparison": []
        }

    def category_rates(period):
        counts = Counter()

        for categories in period["categories"]:
            counts.update(set(categories))

        return {
            category: round(
                (count / len(period)) * 100, 2
            )
            for category, count in counts.items()
        }

    current_rates = category_rates(current_period)
    previous_rates = category_rates(previous_period)

    all_categories = (
        set(current_rates) | set(previous_rates)
    )

    comparison = []

    for category in all_categories:
        current_rate = current_rates.get(category, 0)
        previous_rate = previous_rates.get(category, 0)

        difference = round(
            current_rate - previous_rate, 2
        )

        if difference > 0:
            status = "INCREASING"
        elif difference < 0:
            status = "DECREASING"
        else:
            status = "UNCHANGED"

        comparison.append({
            "category": category,
            "previous_percentage": previous_rate,
            "current_percentage": current_rate,
            "change_percentage_points": difference,
            "status": status
        })

    comparison.sort(
        key=lambda item: item["change_percentage_points"],
        reverse=True
    )

    return {
        "status": "success",
        "current_period": (
            str(current_start.date()),
            str((current_start + pd.Timedelta(days=6)).date())
        ),
        "previous_period": (
            str(previous_start.date()),
            str((previous_end - pd.Timedelta(days=1)).date())
        ),
        "current_feedback": current_total,
        "previous_feedback": previous_total,
        "comparison": comparison
    }
