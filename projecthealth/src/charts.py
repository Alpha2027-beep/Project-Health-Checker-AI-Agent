"""
charts.py

Generates charts used in the executive PowerPoint.
"""

import os
import matplotlib.pyplot as plt


class ChartGenerator:

    def generate(self, df, output_dir):

        os.makedirs(output_dir, exist_ok=True)

        plt.style.use("seaborn-v0_8-whitegrid")

        palette = {
            "green": "#2E7D32",
            "amber": "#F9A825",
            "red": "#D32F2F",
            "navy": "#122244",
            "blue": "#0D47A1",
            "slate": "#5B6B7E"
        }

        # -----------------------------
        # Health Distribution
        # -----------------------------

        health_counts = (
            df["RAG"]
            .value_counts()
            .reindex(["GREEN", "AMBER", "RED"], fill_value=0)
        )

        plt.figure(figsize=(6,5), facecolor="white")

        wedges, _, _ = plt.pie(
            health_counts,
            labels=None,
            autopct="%1.0f%%",
            startangle=90,
            colors=[
                palette["green"],
                palette["amber"],
                palette["red"]
            ],
            wedgeprops={"width": 0.38, "edgecolor": "white"},
            pctdistance=0.78
        )

        plt.legend(
            wedges,
            health_counts.index,
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            frameon=False
        )

        plt.title(
            "Portfolio Health Mix",
            fontsize=14,
            fontweight="bold",
            color=palette["navy"]
        )

        plt.ylabel("")

        plt.savefig(
            os.path.join(
                output_dir,
                "health_distribution.png"
            ),
            dpi=300,
            bbox_inches="tight",
            facecolor="white"
        )

        plt.close()

        # -----------------------------
        # Status Distribution
        # -----------------------------

        status_counts = (
            df["Status"]
            .value_counts()
        )

        status_counts = status_counts.sort_values(ascending=True)

        plt.figure(figsize=(7.5,4.6), facecolor="white")

        bars = plt.barh(
            status_counts.index,
            status_counts.values,
            color=palette["blue"]
        )

        for bar in bars:

            width = bar.get_width()
            plt.text(
                width + max(status_counts.values) * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{int(width)}",
                va="center",
                fontsize=9,
                color=palette["slate"]
            )

        plt.title(
            "Task Status Distribution",
            fontsize=14,
            fontweight="bold",
            color=palette["navy"]
        )

        plt.xlabel("Tasks")

        plt.ylabel("")

        plt.tight_layout()

        plt.savefig(
            os.path.join(
                output_dir,
                "status_distribution.png"
            ),
            dpi=300
            ,
            facecolor="white"
        )

        plt.close()