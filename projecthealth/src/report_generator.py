"""
report_generator.py

Generates Weekly Executive Project Health Report
"""

from datetime import datetime
import pandas as pd


class WeeklyReportGenerator:

    def generate(self, df, output_file):

        completed = (df["Status"] == "Completed").sum()
        progress = (df["Status"] == "In Progress").sum()
        not_started = (df["Status"] == "Not Started").sum()
        on_hold = (df["Status"] == "On Hold").sum()

        green = (df["RAG"] == "GREEN").sum()
        amber = (df["RAG"] == "AMBER").sum()
        red = (df["RAG"] == "RED").sum()

        avg_completion = round(
            df["% Complete"].fillna(0).mean() * 100,
            2
        )

        avg_health = round(
            df["Health Score"].mean(),
            2
        )

        critical_tasks = (
            df["Critical ?"]
            .fillna("")
            .astype(str)
            .str.lower()
            .eq("yes")
            .sum()
        )

        with open(output_file, "w", encoding="utf-8") as f:

            f.write("# Weekly Project Health Report\n\n")

            f.write(
                f"Generated : {datetime.now().strftime('%d-%m-%Y %H:%M')}\n\n"
            )

            f.write("---\n\n")

            f.write("## Executive Summary\n\n")

            f.write(
                "The overall portfolio remains stable with strong execution "
                "across completed workstreams. A small number of tasks require "
                "management attention due to delays, on-hold status, or critical "
                "path dependencies.\n\n"
            )

            f.write("## Portfolio KPIs\n\n")

            f.write(f"- Total Tasks : {len(df)}\n")
            f.write(f"- Completed : {completed}\n")
            f.write(f"- In Progress : {progress}\n")
            f.write(f"- Not Started : {not_started}\n")
            f.write(f"- On Hold : {on_hold}\n\n")

            f.write(f"- Green Tasks : {green}\n")
            f.write(f"- Amber Tasks : {amber}\n")
            f.write(f"- Red Tasks : {red}\n\n")

            f.write(f"- Average Completion : {avg_completion}%\n")
            f.write(f"- Average Health Score : {avg_health}\n")
            f.write(f"- Critical Tasks : {critical_tasks}\n\n")

            f.write("---\n\n")

            f.write("## High Risk Tasks\n\n")

            risks = df[df["RAG"] == "RED"]

            if len(risks) == 0:

                f.write("No Red tasks identified.\n\n")

            else:

                for _, row in risks.iterrows():

                    f.write(
                        f"### {row['Task Name']}\n"
                    )

                    f.write(
                        f"- Owner : {row['Assigned To']}\n"
                    )

                    f.write(
                        f"- Status : {row['Status']}\n"
                    )

                    f.write(
                        f"- Completion : "
                        f"{round(row['% Complete']*100,1)}%\n"
                    )

                    f.write(
                        f"- Reason : {row['Reason']}\n"
                    )

                    f.write(
                        f"- Recommendation : "
                        f"{row['Recommendation']}\n\n"
                    )

            f.write("---\n\n")

            f.write("## Executive Recommendations\n\n")

            f.write(
                "### Immediate Actions\n"
            )

            f.write(
                "- Review all Red tasks.\n"
            )

            f.write(
                "- Resolve blocked workstreams.\n"
            )

            f.write(
                "- Monitor overdue critical-path tasks.\n\n"
            )

            f.write(
                "### Short-Term Actions\n"
            )

            f.write(
                "- Weekly portfolio review.\n"
            )

            f.write(
                "- Validate milestone completion.\n"
            )

            f.write(
                "- Review schedule variance.\n\n"
            )

            f.write(
                "### Long-Term Improvements\n"
            )

            f.write(
                "- Automate weekly reporting.\n"
            )

            f.write(
                "- Add predictive risk analytics.\n"
            )

            f.write(
                "- Integrate with Jira/MS Project.\n"
            )

        print("Weekly report generated.")