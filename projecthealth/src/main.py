"""
main.py

Entry point for the AI Project Health Reporting Agent
"""

import os
import pandas as pd

from utils import load_project, clean_dataframe
from health_agent import ProjectHealthAgent
from report_generator import WeeklyReportGenerator
from ppt_generator import PPTGenerator
from charts import ChartGenerator


def main():

    print("=" * 70)
    print("AI PROJECT HEALTH REPORTING AGENT")
    print("=" * 70)

    INPUT_FILE = "../data/S2P Project.xlsx"

    OUTPUT_DIR = "../outputs"

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # -------------------------------------------------------
    # Load Project
    # -------------------------------------------------------

    print("\nLoading Project Plan...")

    df = load_project(INPUT_FILE)

    df = clean_dataframe(df)

    print(f"Loaded {len(df)} tasks.")

    # -------------------------------------------------------
    # Health Evaluation
    # -------------------------------------------------------

    print("\nEvaluating Project Health...")

    agent = ProjectHealthAgent()

    health_scores = []
    rag_status = []
    reasons = []
    recommendations = []
    results = []


    for _, row in df.iterrows():

        result = agent.analyze(row)
        results.append(result)

    df["Health Score"] = [r["Health Score"] for r in results]
    df["RAG"] = [r["RAG"] for r in results]
    df["Observation"] = [r["Observation"] for r in results]
    df["Reason"] = [r["Reason"] for r in results]
    df["Business Impact"] = [r["Business Impact"] for r in results]
    df["Recommendation"] = [r["Recommendation"] for r in results]
    df["Confidence"] = [r["Confidence"] for r in results]

    # -------------------------------------------------------
    # Portfolio Statistics
    # -------------------------------------------------------

    completed = (df["Status"] == "Completed").sum()
    in_progress = (df["Status"] == "In Progress").sum()
    not_started = (df["Status"] == "Not Started").sum()
    on_hold = (df["Status"] == "On Hold").sum()

    green = (df["RAG"] == "GREEN").sum()
    amber = (df["RAG"] == "AMBER").sum()
    red = (df["RAG"] == "RED").sum()

    avg_health = round(df["Health Score"].mean(), 2)

    avg_completion = round(
        df["% Complete"].fillna(0).mean() * 100,
        2
    )

    print("\nPortfolio Summary")

    print("-" * 40)

    print(f"Tasks           : {len(df)}")
    print(f"Completed       : {completed}")
    print(f"In Progress     : {in_progress}")
    print(f"Not Started     : {not_started}")
    print(f"On Hold         : {on_hold}")

    print()

    print(f"Green           : {green}")
    print(f"Amber           : {amber}")
    print(f"Red             : {red}")

    print()

    print(f"Average Health  : {avg_health}")
    print(f"Completion      : {avg_completion}%")

    # -------------------------------------------------------
    # Save Health Report
    # -------------------------------------------------------

    output_excel = os.path.join(
        OUTPUT_DIR,
        "weekly_health_report.xlsx"
    )

    df.to_excel(output_excel, index=False)

    print(f"\nSaved {output_excel}")

    # -------------------------------------------------------
    # Generate Weekly Report
    # -------------------------------------------------------

    report = WeeklyReportGenerator()

    report.generate(
        df,
        os.path.join(
            OUTPUT_DIR,
            "weekly_report.md"
        )
    )

    # -------------------------------------------------------
    # Generate Executive PPT
    # -------------------------------------------------------

    charts = ChartGenerator()

    charts.generate(
        df,
        "../outputs"
    )

    ppt = PPTGenerator()

    ppt.generate(
        df,
        os.path.join(
            OUTPUT_DIR,
            "monthly_executive_summary.pptx"
        )
    )

    print("\nDone!")

    print("=" * 70)


if __name__ == "__main__":
    main()