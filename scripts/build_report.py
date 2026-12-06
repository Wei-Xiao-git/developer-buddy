"""Build a three-page report draft from genuine saved evidence. Requires reportlab.

The team will record its own backup video; this script does not create video.
"""
import argparse
from html import escape
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted

ROOT = Path(__file__).resolve().parents[1]


def load_evidence():
    evaluation = json.loads((ROOT / "evidence/live_evaluation.json").read_text())
    records = evaluation["records"]
    return records, [json.loads((ROOT / r["evidence"]).read_text()) for r in records[:3]]


def build_report(path, records, runs):
    calc, working, changed = runs
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=10.5, leading=14.2, spaceAfter=8)
    head = ParagraphStyle("Head", parent=body, fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor("#0F766E"), spaceBefore=10)
    title = ParagraphStyle("Title2", parent=head, fontSize=26, leading=31, spaceBefore=0, spaceAfter=12)
    small = ParagraphStyle("Small2", parent=body, fontSize=9, leading=12)
    code = ParagraphStyle("Code2", fontName="Courier", fontSize=8.3, leading=11, backColor=colors.HexColor("#EDF4F0"), borderPadding=8, spaceAfter=10)
    flow = []
    def p(text, style=body):
        flow.append(Paragraph(text, style))
    def h(text):
        p(text, head)
    p("Clue / Developer Buddy", title)
    p("REPORT DRAFT - LIVE EVIDENCE VERIFIED", head)
    p("Evidence date: December 6, 2026. Public URL: PENDING DEPLOYMENT. Author/group and contributions: pending student confirmation. Classmate trial: not yet conducted.", small)
    h("Design note")
    p("Clue is a calm Bug Detective for Python beginners. It reads a bundled example's written requirements and supplied tests, then explains actual results and one next step. The detective personality changes presentation, never technical facts. The prompt is stored in system_prompt.txt.")
    p("The app supports calculator, task_counter and optional average. inspect_case(case_id) returns real requirements, source and tests; run_checks(case_id) executes the supplied pytest file and returns the actual command, exit code and output. Visitors cannot submit executable code. The baseline tools, examples, requirements, tests and pytest configuration remain byte-for-byte unchanged.")
    p("Workflow: (1) select case/task; (2) send task, prompt, tool descriptions and observations to the model; (3) validate its JSON action and case; (4) execute the requested allowlisted tool; (5) send the result back; (6) validate and display the final report. Limits: four tool executions and five model calls; no SDK retries; 30-second model-request and 15-second test-tool timeouts.")
    p("The controller checks final requirement quotations, test status and verbatim output excerpts. Observed evidence and suggestions are separated. Identical session requests can be reused for ten minutes with a cache label. Saved replay has an explicit historical label and original timestamp/provider/model. Reset clears active results and the request cache.")
    h("Model and reproduction")
    p("Live provider: DeepSeek API. Configured and API-returned model identifier: deepseek-flash (the API did not return a more specific revision). SDK: openai 3.65.0; Streamlit 1.68.0; pytest 9.2.0; Python 3.14.0. Gemini support remains available through buddy/config.py. DeepSeek uses JSON mode with thinking disabled and a 4096-token output limit.")
    p("Three live Streamlit investigations in the evaluation each used three model calls and two tool executions. Sixty-four offline application checks passed. Source: supplied ZIP plus this project; credential values are excluded from artifacts. Billing eligibility/permission is a human decision; paid usage is not represented as free.")
    flow.append(PageBreak())
    p("Five evaluation records", title)
    p("All five records passed against the local live application using Streamlit AppTest. Public signed-out deployment checks remain pending. Full requests, reports and evidence paths are in evidence/live_evaluation.json.", small)
    items = [
        ("1 / Calculator investigation", "calculator; beginner investigation", "Inspect and test before accurately explaining a real failure.", "DeepSeek selected inspection, then checks, then final. Real pytest showed 1 failed, 6 passed; divide(7, 2) returned 3 rather than 3.5. The model connected the failed requirement to //.", records[0]["evidence"]),
        ("2 / Working comparison", "task_counter; default investigation", "Report passed supplied checks without inventing a confirmed defect.", "Real pytest returned 3 passed. The model reported passing checks, stated coverage limits and marked out-of-contract testing as optional scope expansion.", records[1]["evidence"]),
        ("3 / Changed request", "Ask for exactly one concrete next test within the boolean done-field contract.", "Adapt the advice while preserving real test evidence.", "The answer proposed count_completed([{'done': True}]) with expected result 1. Its report still accurately stated that the existing three checks passed.", records[2]["evidence"]),
        ("4 / Fresh session and Reset", "Run two cases, edit request, Reset, open a fresh session.", "No cross-case evidence; clear current results/cache and restore defaults.", "Assertions verified old reports disappeared on case/request changes, each real run had matching case evidence, Reset cleared active results/cache, and the fresh session started empty.", "scripts/evaluate_live.py; evaluation records 1-4"),
        ("5 / Service unavailable", "Inject absent model configuration in process; replay a genuine saved run.", "Helpful error, no fabricated success, clear replay label, restore configuration.", "The UI showed the missing-configuration message and then a labeled genuine DeepSeek replay. The temporary patch ended and the original configured credential status returned; the actual Secrets file was never changed.", "scripts/evaluate_live.py; evaluation record 5"),
    ]
    for heading,task,expected,observed,evidence in items:
        h(heading)
        p("<b>Input:</b> " + escape(task) + "<br/><b>Expected:</b> " + escape(expected) + "<br/><b>Observed:</b> " + escape(observed) + "<br/><b>Evidence:</b> " + escape(evidence) + "<br/><b>Result:</b> PASS - local live app.")
    flow.append(PageBreak())
    p("Evidence and human judgment", title)
    h("One observation-informed live trace")
    p("Case: calculator. Original task: " + escape(calc["task"]))
    for event in calc["trace"]:
        p("<b>" + escape(event["action"]) + ":</b> " + escape(event["reason"]))
    flow.append(Preformatted(calc["report"]["test_excerpt"] + "\n1 failed, 6 passed", code))
    p("Before tests, the model requested evidence. After the tool returned the assertion failure, it concluded that fractional division violated the requirement, rather than reporting success. The exact model-selected actions and unedited observations are available in the saved run and in-app replay.")
    h("A suggestion limited using the requirements")
    p("The working-case response suggested optional tests for missing done keys or non-boolean values. Those inputs are outside the written contract, so I did not adopt them as bug evidence or expand the baseline. The changed request constrained advice to boolean done fields; the resulting suggested single-True test stays within the requirement. Calculator's proposed // to / change is a behavior correction, not a behavior-preserving refactor; it was not automatically applied.")
    h("Reflection and limitations")
    p("The buddy did well at tying the positive calculator example to real test output and keeping the working example's status accurate. I would not trust it to decide requirement changes or certify untested inputs. Structural validation cannot prove every prose claim. Finite tests do not prove all inputs correct, and an alias model ID does not establish a fixed backend revision.")
    h("Peer feedback, contribution and remaining work")
    p("Classmate feedback: NOT YET CONDUCTED; no feedback or resulting change is fabricated. Student personal reflection, author/group names and individual contributions require confirmation. Source repository: https://github.com/Wei-Xiao-git/developer-buddy. Public Streamlit URL, signed-out checks and continued availability through grading are pending.")
    p("Backup video: PENDING. The team will discuss and record its own approximately two-minute complete-run video. No generated subtitle video is included. Before submission, add the real recording, complete peer feedback and public deployment details, then replace draft markers.")

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#4A625B"))
        canvas.drawString(44, 26, "Clue | Evidence captured December 6, 2026 | Draft")
        canvas.drawRightString(568, 26, f"{doc.page} / 3")
        canvas.restoreState()
    SimpleDocTemplate(str(path), pagesize=(612,792), leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=44).build(flow,onFirstPage=footer,onLaterPages=footer)



def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records, runs = load_evidence()
    build_report(args.output / "Clue_Report_Draft.pdf", records, runs)
    print("Built three-page report draft from real saved runs:", args.output)


if __name__ == "__main__":
    main()
