"""
utils.py

Utility functions for the AI Project Health Reporting Agent.
"""

import re
import pandas as pd


def load_project(file_path: str) -> pd.DataFrame:
    """
    Load the Microsoft Project Excel file.
    """

    return pd.read_excel(
        file_path,
        sheet_name="Outokumpu- S2P Project"
    )


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and standardize the dataframe.
    """

    df = df.copy()

    # Remove extra spaces/newlines from column names
    df.columns = (
        df.columns
        .str.strip()
        .str.replace("\n", " ", regex=False)
    )

    # Replace blank strings with NaN
    df.replace("", pd.NA, inplace=True)

    return df


def normalize_status(status) -> str:
    """
    Normalize project status values.
    """

    if pd.isna(status):
        return "Unknown"

    status = str(status).strip().lower()

    mapping = {
        "completed": "Completed",
        "complete": "Completed",
        "in progress": "In Progress",
        "in-progress": "In Progress",
        "not started": "Not Started",
        "not-started": "Not Started",
        "on hold": "On Hold",
        "not applicable": "Not Applicable",
        "na": "Not Applicable"
    }

    return mapping.get(status, status.title())


def parse_completion(value) -> float:
    """
    Convert completion values to percentages.

    Examples
    --------
    0.75 -> 75
    75 -> 75
    NaN -> 0
    """

    if pd.isna(value):
        return 0.0

    try:
        value = float(value)

        if value <= 1:
            return value * 100

        return value

    except Exception:
        return 0.0


def parse_variance(value) -> int:
    """
    Convert variance strings into integer days.

    Examples
    --------
    '-5d' -> -5
    '+3d' -> 3
    '0' -> 0
    NaN -> 0
    """

    if pd.isna(value):
        return 0

    value = str(value).strip()

    numbers = re.findall(r"-?\d+", value)

    if not numbers:
        return 0

    return int(numbers[0])


def safe_yes(value) -> bool:
    """
    Convert Yes/No style values to boolean.
    """

    if pd.isna(value):
        return False

    value = str(value).strip().lower()

    return value in [
        "yes",
        "y",
        "true",
        "1"
    ]


def is_overdue(end_date) -> bool:
    """
    Check whether a task is overdue.
    """

    if pd.isna(end_date):
        return False

    try:
        return pd.Timestamp.today().normalize() > pd.to_datetime(end_date)

    except Exception:
        return False


def comment_risk(comment) -> int:
    """
    Detect risk-related keywords in comments.

    Returns
    -------
    Number of risk keywords detected.
    """

    if pd.isna(comment):
        return 0

    comment = str(comment).lower()

    keywords = [
        "delay",
        "blocked",
        "blocker",
        "issue",
        "risk",
        "pending",
        "dependency",
        "dependencies",
        "late",
        "waiting",
        "escalation",
        "hold"
    ]

    score = 0

    for keyword in keywords:
        if keyword in comment:
            score += 1

    return score


def completion_bucket(completion: float) -> str:
    """
    Categorize completion percentage.
    """

    if completion >= 80:
        return "High"

    elif completion >= 40:
        return "Medium"

    return "Low"