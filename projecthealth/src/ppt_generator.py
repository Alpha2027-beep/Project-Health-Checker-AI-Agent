"""
ppt_generator.py

Executive PowerPoint Generator
Uses:
- layout.json
- renderer.py
- template.pptx
"""

import json
import os
from datetime import datetime

import pandas as pd

from pptx import Presentation

from renderer import Renderer


class PPTGenerator:

    def __init__(
        self,
        template="../assets/zycus template.pptx",
        layout="../assets/layout.json"
    ):

        self.prs = Presentation(template)

        with open(layout, "r") as f:
            self.layout = json.load(f)

        self.renderer = Renderer(
            self.prs,
            self.layout
        )

    # ---------------------------------------------------
    # Portfolio Metrics
    # ---------------------------------------------------

    def get_metrics(self, df):

        metrics = {}

        metrics["total_tasks"] = len(df)

        metrics["completed"] = (
            df["Status"] == "Completed"
        ).sum()

        metrics["progress"] = (
            df["Status"] == "In Progress"
        ).sum()

        metrics["not_started"] = (
            df["Status"] == "Not Started"
        ).sum()

        metrics["on_hold"] = (
            df["Status"] == "On Hold"
        ).sum()

        metrics["green"] = (
            df["RAG"] == "GREEN"
        ).sum()

        metrics["amber"] = (
            df["RAG"] == "AMBER"
        ).sum()

        metrics["red"] = (
            df["RAG"] == "RED"
        ).sum()

        metrics["avg_health"] = round(
            df["Health Score"].mean(),
            1
        )

        metrics["avg_completion"] = round(
            df["% Complete"].fillna(0).mean() * 100,
            1
        )

        return metrics

    def region(self, slide_cfg, name):

        if "regions" in slide_cfg:
            return slide_cfg["regions"][name]

        return slide_cfg[name]

    def delete_slide(self, slide_index):

        slide_id_list = self.prs.slides._sldIdLst
        slide_id = slide_id_list[slide_index]
        rId = slide_id.rId
        self.prs.part.drop_rel(rId)
        slide_id_list.remove(slide_id)

    def overall_status(self, metrics):

        if metrics["red"] > 100:
            return "RED"

        if metrics["amber"] > 20:
            return "AMBER"

        return "GREEN"

    def concise_status_story(self, metrics):

        status = self.overall_status(metrics)

        if status == "RED":
            lead = "The portfolio is under pressure with a large concentration of unresolved work."
        elif status == "AMBER":
            lead = "The portfolio is stable but needs closer governance on delayed workstreams."
        else:
            lead = "The portfolio is broadly healthy, with delivery performance holding steady."

        return (
            lead
            + f"\n\nTotal tasks: {metrics['total_tasks']}"
            + f"\nCompleted: {metrics['completed']}"
            + f"\nIn progress: {metrics['progress']}"
            + f"\nNot started: {metrics['not_started']}"
            + f"\nOn hold: {metrics['on_hold']}"
        )

    def executive_actions(self, metrics):

        actions = [
            "Review all RED work items within 48 hours.",
            "Reconfirm owners and due dates for stalled tasks.",
            "Escalate blockers that affect critical-path delivery.",
            "Run a weekly governance review until the red count drops.",
        ]

        if metrics["amber"] > 20:
            actions.append("Rebalance capacity on amber workstreams before delays expand.")

        return actions

    def build_risk_register(self, df):

        priority = {
            "RED": 0,
            "AMBER": 1,
            "GREEN": 2,
        }

        risk_df = df.copy()
        risk_df["_priority"] = risk_df["RAG"].map(priority).fillna(3)
        risk_df["_score"] = risk_df["Health Score"].fillna(100)
        risk_df = risk_df.sort_values(by=["_priority", "_score"], ascending=[True, True]).head(10)

        rows = []

        for _, row in risk_df.iterrows():

            status = str(row.get("Status", "")).lower()
            rag = str(row.get("RAG", "")).upper()
            task = row.get("Task Name", row.get("Project Name", ""))
            owner = row.get("Assigned To", "")

            if "not started" in status:
                risk = "Not started"
                action = "Confirm start date"
            elif "hold" in status:
                risk = "Blocked"
                action = "Remove blocker"
            elif rag == "RED":
                risk = "High risk"
                action = "Escalate now"
            else:
                risk = "Watch closely"
                action = "Review weekly"

            rows.append(
                {
                    "Task": task,
                    "Owner": owner,
                    "Risk": risk,
                    "Recommended Action": action,
                    "_RAG": rag,
                }
            )

        return pd.DataFrame(rows)

    def build_attention_table(self, df):

        attention = df.copy()
        attention["_priority"] = attention["RAG"].map({"RED": 0, "AMBER": 1, "GREEN": 2}).fillna(3)
        attention["_score"] = attention["Health Score"].fillna(100)
        attention = attention.sort_values(by=["_priority", "_score"], ascending=[True, True]).head(5)

        rows = []

        for _, row in attention.iterrows():

            project = row.get("Task Name", row.get("Project Name", ""))
            owner = row.get("Assigned To", "")
            status = str(row.get("RAG", "")).upper()
            health = row.get("Health Score", "")
            focus = row.get("Recommendation", row.get("Reason", ""))

            rows.append(
                {
                    "Project": project,
                    "Health": "" if pd.isna(health) else round(float(health), 1),
                    "Status": status,
                    "Owner": owner,
                    "Focus": focus,
                    "_RAG": status,
                }
            )

        return pd.DataFrame(rows)

    # ---------------------------------------------------
    # Main Generator
    # ---------------------------------------------------

    def generate(
        self,
        df,
        output
    ):

        metrics = self.get_metrics(df)
        slides = self.layout["slides"]
        overall = self.overall_status(metrics)

        def decorate(index, section):
            self.renderer.decorate_slide(
                self.prs.slides[index],
                section=section,
                slide_no=index + 1
            )

        # Slide 1: Cover
        slide = self.prs.slides[0]
        decorate(0, "Cover")
        cover = slides[0]["regions"]

        self.renderer.render_title(
            slide,
            cover["title"],
            "PROJECT PORTFOLIO HEALTH REVIEW"
        )
        self.renderer.render_body(
            slide,
            cover["project_name"],
            "Outokumpu S2P Implementation"
        )
        self.renderer.render_subtitle(
            slide,
            cover["subtitle"],
            "Business Insights Briefing\n\nGenerated by AI Project Health Agent"
        )
        self.renderer.render_body(
            slide,
            cover["meta"],
            "Reporting Period\nJuly 2026"
        )
        self.renderer.render_footer(
            slide,
            cover["version"],
            "Version 1.0"
        )
        self.renderer.draw_footer(
            slide,
            cover["footer"],
            "Confidential • AI Generated • Zycus Technical Assignment"
        )

        # Slide 2: Dashboard
        slide = self.prs.slides[1]
        decorate(1, "Overview")
        dashboard = slides[1]["regions"]

        self.renderer.render_title(slide, dashboard["title"], "Executive Portfolio Dashboard")

        area = dashboard["kpi_area"]
        kpis = [
            ("Total Tasks", metrics["total_tasks"], "primary"),
            ("Completed", metrics["completed"], "green"),
            ("Average Health Score", metrics["avg_health"], "amber"),
            ("Completion %", f"{metrics['avg_completion']}%", "red"),
        ]
        for index, (title, value, color) in enumerate(kpis):
            self.renderer.draw_kpi(
                slide,
                {
                    "left": area["left"] + index * (area["card_width"] + area["gap"]),
                    "top": area["top"],
                    "width": area["card_width"],
                    "height": area["card_height"],
                },
                title,
                value,
                color=color,
            )

        summary_text = (
            "Portfolio Summary\n\n"
            f"Total tasks: {metrics['total_tasks']}\n"
            f"Completed: {metrics['completed']}\n"
            f"In progress: {metrics['progress']}\n"
            f"Not started: {metrics['not_started']}\n"
            f"On hold: {metrics['on_hold']}"
        )
        self.renderer.draw_panel(
            slide,
            dashboard["summary_area"],
            "Portfolio Summary",
            summary_text,
            accent="primary"
        )

        health_text = (
            "Overall Status\n"
            f"{overall}\n\n"
            f"Green: {metrics['green']}\n"
            f"Amber: {metrics['amber']}\n"
            f"Red: {metrics['red']}\n"
            f"Average Health: {metrics['avg_health']}\n"
            f"Completion: {metrics['avg_completion']}%"
        )
        self.renderer.draw_panel(
            slide,
            dashboard["health_area"],
            "Portfolio Health",
            health_text,
            accent=overall.lower() if overall.lower() in {"green", "amber", "red"} else "primary"
        )

        # Slide 3: Analytics
        slide = self.prs.slides[2]
        decorate(2, "Analytics")
        analytics = slides[2]["regions"]

        self.renderer.render_title(slide, analytics["title"], "Portfolio Health Analytics")
        self.renderer.draw_chart(slide, analytics["left_chart"], "../outputs/health_distribution.png")
        self.renderer.draw_chart(slide, analytics["right_chart"], "../outputs/status_distribution.png")

        insight_text = (
            "KEY TAKEAWAYS\n\n"
            f"• Portfolio completion is {metrics['avg_completion']}%\n"
            f"• Majority of RED tasks are not started or blocked\n"
            f"• Only {metrics['on_hold']} tasks are on hold\n"
            f"• Weekly governance is recommended for high-risk workstreams"
        )
        self.renderer.draw_panel(
            slide,
            analytics["insight_panel"],
            "Insights",
            insight_text,
            accent="primary"
        )

        # Slide 4: Risks
        slide = self.prs.slides[3]
        decorate(3, "Risks")
        risks_slide = slides[3]["regions"]

        self.renderer.render_title(slide, risks_slide["title"], "Top Portfolio Risks")
        self.renderer.draw_table(slide, risks_slide["table_area"], self.build_risk_register(df))

        # Slide 5: Insights
        slide = self.prs.slides[4]
        decorate(4, "Insights")
        insights = slides[4]["regions"]

        self.renderer.render_title(slide, insights["title"], "Executive Insights")

        assessment = (
            "The portfolio is operationally stable, but the concentration of RED and not-started work indicates weak delivery confidence.\n\n"
            f"Completion is at {metrics['avg_completion']}%, and the current health score of {metrics['avg_health']} should be treated as a management signal rather than a forecast.\n\n"
            "The near-term priority is to remove blockers, confirm ownership, and keep the critical path visible every week."
        )
        actions = "\n".join(f"• {item}" for item in self.executive_actions(metrics))

        self.renderer.draw_panel(slide, insights["left_panel"], "Portfolio Assessment", assessment, accent="primary")
        self.renderer.draw_panel(slide, insights["right_panel"], "Leadership Actions", actions, accent="amber")

        # Slide 6: Recommendations
        slide = self.prs.slides[5]
        decorate(5, "Actions")
        rec = slides[5]["regions"]

        self.renderer.render_title(slide, rec["title"], "Executive Recommendations")

        cards = rec["three_card_layout"]
        card_width = cards["card_width"]
        card_height = cards["card_height"]
        gap = cards["gap"]
        left = cards["left"]
        top = cards["top"]

        self.renderer.draw_recommendation_card(
            slide,
            {"left": left, "top": top, "width": card_width, "height": card_height},
            "Immediate Actions",
            [
                "Review all RED tasks",
                "Resolve blockers",
                "Validate critical milestones",
                "Escalate delayed work",
            ],
            "red",
        )
        self.renderer.draw_recommendation_card(
            slide,
            {"left": left + card_width + gap, "top": top, "width": card_width, "height": card_height},
            "30 Day Actions",
            [
                "Weekly portfolio review",
                "Reallocate resources",
                "Monitor critical path",
                "Improve PM reporting",
            ],
            "amber",
        )
        self.renderer.draw_recommendation_card(
            slide,
            {"left": left + 2 * (card_width + gap), "top": top, "width": card_width, "height": card_height},
            "Strategic Improvements",
            [
                "Predictive AI alerts",
                "Power BI dashboard integration",
                "Jira and MS Project linkage",
                "Automated portfolio reviews",
            ],
            "green",
        )

        # Slide 7: Summary
        slide = self.prs.slides[6]
        decorate(6, "Summary")
        summary = slides[6]["regions"]

        self.renderer.render_title(slide, summary["title"], "Executive Portfolio Summary")

        top_risks = self.build_risk_register(df)
        attention = self.build_attention_table(df)

        left_summary = (
            f"Overall Health\n{overall}\n\n"
            f"Portfolio Score\n{metrics['avg_health']}\n\n"
            f"Top Risks\n{len(top_risks)} priority tasks require leadership attention\n\n"
            "Top Recommendations\nFocus on blockers, not-started work, and weekly governance"
        )
        right_summary = (
            "Management View\n\n"
            "• Delivery confidence improves when RED items are addressed first\n"
            "• Not-started work should be revalidated against current milestones\n"
            "• Weekly escalation keeps the critical path visible\n"
            "• Executive attention should stay on the highest-risk tasks"
        )

        self.renderer.draw_panel(
            slide,
            summary["left_panel"],
            "Executive Summary",
            left_summary,
            accent=overall.lower() if overall.lower() in {"green", "amber", "red"} else "primary",
        )
        self.renderer.draw_panel(
            slide,
            summary["right_panel"],
            "Top Recommendations",
            right_summary,
            accent="primary",
        )
        self.renderer.draw_table(slide, summary["attention_table"], attention)

        # Slide 8: Thank You
        slide = self.prs.slides[7]
        decorate(7, "Close")
        thank_you = slides[7]["regions"]

        self.renderer.render_title(slide, thank_you["title"], "THANK YOU")
        self.renderer.render_subtitle(
            slide,
            thank_you["subtitle"],
            "Questions?\n\nPrepared by\nProject Health AI Agent\n\nExecutive portfolio reporting"
        )
        self.renderer.draw_footer(
            slide,
            thank_you["footer"],
            "Confidential • AI Generated • Zycus Technical Assignment"
        )

        self.delete_slide(7)

        try:
            self.prs.save(output)
        except PermissionError:
            base, ext = os.path.splitext(output)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            fallback = f"{base}_{timestamp}{ext}"
            self.prs.save(fallback)
            output = fallback
            print(f"Output file was locked; saved to {output}")

        print("=" * 60)
        print("Executive Presentation Generated Successfully")
        print(output)
        print("=" * 60)