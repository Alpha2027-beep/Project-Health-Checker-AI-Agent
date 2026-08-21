"""
health_agent.py

Project Health AI Agent

Observe → Analyze → Reason → Recommend
"""

from utils import (
    normalize_status,
    parse_completion,
    parse_variance,
    safe_yes,
    comment_risk,
    is_overdue
)


class ProjectHealthAgent:

    def analyze(self, row):

        # -----------------------------
        # Observe
        # -----------------------------

        task = str(row.get("Task Name", "Unknown"))

        status = normalize_status(row.get("Status"))

        completion = parse_completion(row.get("% Complete"))

        variance = parse_variance(row.get("Variance"))

        critical = safe_yes(row.get("Critical ?"))

        at_risk = safe_yes(row.get("At Risk?"))

        on_hold = safe_yes(row.get("On Hold?"))

        overdue = is_overdue(row.get("End Date"))

        risk_score = comment_risk(row.get("Comments"))

        score = 100

        observations = []
        reasoning = []
        recommendations = []

        confidence = 1.0

        # ===================================================
        # Observe
        # ===================================================

        observations.append(f"Status: {status}")
        observations.append(f"Completion: {completion:.1f}%")

        # ===================================================
        # Analyze
        # ===================================================

        if status == "Completed":

            score = 100

            reasoning.append(
                "The task has been successfully completed."
            )

            recommendations.append(
                "No further action required."
            )

        elif status == "Not Started":

            score -= 60

            reasoning.append(
                "The task has not yet started."
            )

            recommendations.append(
                "Confirm task readiness and begin execution."
            )

        elif status == "In Progress":

            if completion >= 80:

                reasoning.append(
                    "The task is progressing well."
                )

            elif completion >= 40:

                score -= 20

                reasoning.append(
                    "Progress is slower than expected."
                )

                recommendations.append(
                    "Monitor execution closely."
                )

            else:

                score -= 40

                reasoning.append(
                    "Task progress is significantly behind schedule."
                )

                recommendations.append(
                    "Increase resources or review blockers."
                )

        elif status == "On Hold":

            score -= 70

            reasoning.append(
                "Task is currently on hold."
            )

            recommendations.append(
                "Resolve blockers immediately."
            )

        elif status == "Not Applicable":

            score = 100

            reasoning.append(
                "Task is not applicable."
            )

        # ===================================================
        # Schedule
        # ===================================================

        if overdue and status != "Completed":

            score -= 20

            reasoning.append(
                "The planned finish date has passed."
            )

            recommendations.append(
                "Review project schedule."
            )

        # ===================================================
        # Critical
        # ===================================================

        if critical:

            score -= 10

            reasoning.append(
                "Task is on the critical path."
            )

            recommendations.append(
                "Track this task daily."
            )

        # ===================================================
        # At Risk
        # ===================================================

        if at_risk:

            score -= 15

            reasoning.append(
                "Project Manager flagged this task as At Risk."
            )

        # ===================================================
        # On Hold flag
        # ===================================================

        if on_hold:

            score -= 15

            reasoning.append(
                "Task is currently on hold."
            )

        # ===================================================
        # Variance
        # ===================================================

        if variance > 10:

            score -= 20

            reasoning.append(
                f"Schedule variance is +{variance} days."
            )

        elif variance > 5:

            score -= 10

            reasoning.append(
                f"Schedule variance is +{variance} days."
            )

        elif variance < 0:

            reasoning.append(
                "Task is ahead of schedule."
            )

        # ===================================================
        # Comments
        # ===================================================

        if risk_score > 0:

            score -= risk_score * 3

            reasoning.append(
                "Risk-related comments detected."
            )

        # ===================================================
        # Confidence
        # ===================================================

        if row.get("Comments") is None:

            confidence -= 0.05

        if row.get("End Date") is None:

            confidence -= 0.05

        if row.get("Status") is None:

            confidence -= 0.20

        confidence = max(confidence, 0.50)

        # ===================================================
        # Final Score
        # ===================================================

        score = max(score, 0)

        if score >= 80:

            rag = "GREEN"

        elif score >= 60:

            rag = "AMBER"

        else:

            rag = "RED"

        # ===================================================
        # Business Impact
        # ===================================================

        if rag == "GREEN":

            impact = (
                "No immediate business impact is expected."
            )

        elif rag == "AMBER":

            impact = (
                "Minor delivery risk exists and should be monitored."
            )

        else:

            impact = (
                "High probability of downstream schedule impact."
            )

        # ===================================================
        # Default Recommendation
        # ===================================================

        if len(recommendations) == 0:

            recommendations.append(
                "Continue monitoring according to project plan."
            )

        # ===================================================
        # Return
        # ===================================================

        return {

            "Task Name": task,

            "Health Score": score,

            "RAG": rag,

            "Observation": " | ".join(observations),

            "Reason": " ".join(reasoning),

            "Business Impact": impact,

            "Recommendation": " ".join(recommendations),

            "Confidence": round(confidence, 2)

        }