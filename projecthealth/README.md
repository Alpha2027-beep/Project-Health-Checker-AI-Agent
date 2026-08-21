# AI Project Health Reporting Agent

## What this delivers

This repository generates an AI-assisted project health report from a project plan and produces:

- A weekly markdown report
- An Excel health output
- An executive PowerPoint presentation

## Tech Stack

- Python
- pandas
- matplotlib
- python-pptx
- JSON-driven layout
- Renderer-based PowerPoint generation

## How it works

1. Load the project plan from the input workbook.
2. Clean and normalize the data.
3. Score each task using the health agent.
4. Derive RAG status, reasons, recommendations, and confidence.
5. Generate weekly report outputs.
6. Generate an executive PowerPoint with a consulting-style layout.

## How to run

From the `src` folder:

```bash
python main.py
```

## Key outputs

- `outputs/weekly_health_report.xlsx`
- `outputs/weekly_report.md`
- `outputs/monthly_executive_summary.pptx`

## Submission notes

- The PowerPoint is designed for executive review and stays within the requested slide range.
- The final slide deck focuses on trends, risks, recommendations, and executive actions.
- The RAG framework is documented in `RAG_Methodology.md`.

## File map

- `src/main.py` - entry point
- `src/health_agent.py` - scoring and reasoning logic
- `src/ppt_generator.py` - slide orchestration
- `src/renderer.py` - reusable PowerPoint rendering helpers
- `src/charts.py` - chart generation
- `src/report_generator.py` - weekly markdown report
- `assets/layout.json` - slide regions and dimensions
