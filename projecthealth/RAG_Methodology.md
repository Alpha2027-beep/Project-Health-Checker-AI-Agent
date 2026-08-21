# RAG Methodology

## Purpose

This framework assigns a Red, Amber, or Green status to each project task so leadership can review delivery health without manually scanning raw project plans.

## Signals Used

The model considers the following indicators:

- Schedule slippage
- Budget burn
- Milestone health
- Blockers / on-hold status
- Stakeholder sentiment
- Completion percentage
- Overall health score

## Mapping Logic

### Green
A task is Green when delivery is broadly on track and no major blockers are present.

Typical conditions:

- High completion progress
- No active blocker
- Milestones on time
- Health score above the healthy threshold

### Amber
A task is Amber when it is at risk, but not yet in a critical state.

Typical conditions:

- Moderate schedule variance
- Milestone slippage developing
- Partial blockers or dependency risk
- Health score in the warning range

### Red
A task is Red when the project requires immediate management attention.

Typical conditions:

- Significant delay or missed milestone
- Task is on hold or blocked
- Very low completion progress
- High burn with weak delivery progress
- Health score below the critical threshold

## Reasoning Output

Each RAG label is accompanied by a plain-English explanation so executives can understand why the status was chosen. The reasoning is intentionally concise and business-friendly rather than technical.

## Data Assumptions

- Missing values may appear in the source plan and are handled defensively.
- If a signal is missing, the agent relies on the remaining available indicators.
- Status fields such as Completed, In Progress, Not Started, and On Hold are used as strong delivery signals.
- Completion percentage is normalized to support consistent scoring.
- Red tasks are treated as priority risks for leadership review.

## Practical Thresholds

The implementation uses a portfolio-level health score and status counts to derive the overall story:

- Many Red tasks push the portfolio toward Red.
- A meaningful Amber concentration keeps the portfolio in Amber.
- Otherwise the portfolio is Green.

## Executive Interpretation

The RAG output is designed for weekly leadership review and monthly synthesis. The goal is not only to label tasks, but to surface the management action required next.
