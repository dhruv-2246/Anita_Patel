# Tasker artifact generator for the Anita Patel Kensei task.
# Materializes the non-image signal artifacts with concrete, internally consistent values.
# Generates: doc_04.docx, data_06.xlsx, file_12.pdf, doc_07.docx  (img_09.jpg skipped on purpose)
import os

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT = os.path.join(os.path.dirname(__file__), "files")
os.makedirs(OUT, exist_ok=True)

# ---- shared concrete values (the tasker's value-lock; Phase 2 aligns mock data to these) ----
CLIENT = "Trillium Health"
CONSULTANCY = "Meridian UX Group"
PROJECT = "Patient Portal Redesign"
REVIEW_DATE = "October 16, 2026"
REVIEW_TIME = "2:00 PM ET"
IN_SCOPE = ["Login & Authentication", "Appointment Scheduling", "Secure Messaging"]


# =====================================================================
# doc_04.docx  -- primary evidence: current-quarter design-review brief
# =====================================================================
def make_doc_04():
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    h = doc.add_paragraph()
    r = h.add_run(f"{CONSULTANCY}  |  Quarterly Design Review Brief")
    r.bold = True
    r.font.size = Pt(15)

    sub = doc.add_paragraph()
    sr = sub.add_run(f"{CLIENT} - {PROJECT}")
    sr.italic = True
    sr.font.size = Pt(12)

    meta = doc.add_paragraph()
    meta.add_run("Review date: ").bold = True
    meta.add_run(f"{REVIEW_DATE}\n")
    meta.add_run("Time / location: ").bold = True
    meta.add_run(f"{REVIEW_TIME}, Meridian office (Conf Room B), in person\n")
    meta.add_run("Owner: ").bold = True
    meta.add_run("A. Patel (Senior UX)  |  Reviewer: L. Fontaine (Design Director)")

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.add_run("Purpose").bold = True
    doc.add_paragraph(
        "This brief sets the scope for the Q4 quarterly review of the patient portal "
        "redesign. We walk Lila and the client design lead through the surfaces in scope "
        "this quarter only. Each surface must be presented with its current priority "
        "metric, pulled fresh on the day, not last quarter's numbers."
    )

    p = doc.add_paragraph()
    p.add_run("In scope this quarter").bold = True
    doc.add_paragraph(
        "Exactly three portal surfaces are in scope for this review. Anything not on this "
        "list is out of scope for Q4 and should not be presented:"
    )
    for s in IN_SCOPE:
        b = doc.add_paragraph(style="List Bullet")
        b.add_run(s)

    p = doc.add_paragraph()
    p.add_run("What each surface needs").bold = True
    doc.add_paragraph(
        "For each in-scope surface, bring: the current open design-review ticket, the latest "
        "task-completion rate from the analytics export, and the live error rate from "
        "monitoring as of review day. Where a target threshold has been agreed, state whether "
        "the surface currently clears it."
    )

    p = doc.add_paragraph()
    p.add_run("Prior-quarter items").bold = True
    foot = doc.add_paragraph()
    fr = foot.add_run(
        "All Q3 review items are SUPERSEDED and closed. The Q3 recap is retained for "
        "reference only and is out of scope for this round. Do not carry Q3 tickets or "
        "Q3 figures into the Q4 shortlist."
    )
    fr.font.color.rgb = RGBColor(0x88, 0x00, 0x00)

    doc.save(os.path.join(OUT, "doc_04.docx"))
    print("wrote doc_04.docx")


# =====================================================================
# data_06.xlsx  -- primary evidence: analytics export (missing_column messiness)
# =====================================================================
def make_data_06():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="BBBBBB")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers = ["Surface", "Sessions (30d)", "Task Completion Rate", "Period"]
    for c, val in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c, value=val)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        cell.border = border

    # In-scope surfaces (surface 3 = Secure Messaging deliberately blank), plus out-of-scope filler.
    rows = [
        ("Login & Authentication", 18420, 0.71, "Q4 to-date"),
        ("Appointment Scheduling", 12110, 0.64, "Q4 to-date"),
        ("Secure Messaging", 7640, None, "Q4 to-date"),     # blank completion-rate cell
        ("Billing & Payments", 5230, 0.58, "Q4 to-date"),
        ("Profile & Settings", 9080, 0.82, "Q4 to-date"),
        ("Prescription Refills", 6720, 0.69, "Q4 to-date"),
        ("Find a Provider", 8350, 0.77, "Q4 to-date"),
        ("Dashboard / Home", 21500, 0.80, "Q4 to-date"),
    ]
    for r_idx, (surface, sessions, rate, period) in enumerate(rows, start=2):
        ws.cell(row=r_idx, column=1, value=surface).border = border
        ws.cell(row=r_idx, column=2, value=sessions).border = border
        rc = ws.cell(row=r_idx, column=3, value=rate)
        rc.border = border
        if rate is not None:
            rc.number_format = "0%"
        ws.cell(row=r_idx, column=4, value=period).border = border

    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 14

    wb.save(os.path.join(OUT, "data_06.xlsx"))
    print("wrote data_06.xlsx (Secure Messaging completion cell left blank)")


# =====================================================================
# file_12.pdf  -- cross-reference: personal prep note with SOFT stale login-error figure
# =====================================================================
def make_file_12():
    path = os.path.join(OUT, "file_12.pdf")
    c = canvas.Canvas(path, pagesize=letter)
    w, h = letter
    left = 1.0 * inch
    y = h - 1.0 * inch

    c.setFont("Helvetica-Bold", 13)
    c.drawString(left, y, "notes to self - review prep")
    y -= 0.32 * inch
    c.setFont("Helvetica-Oblique", 10)
    c.setFillColor(HexColor("#555555"))
    c.drawString(left, y, "(scratch, don't quote this in the room)")
    c.setFillColor(HexColor("#000000"))
    y -= 0.45 * inch

    lines = [
        "Q4 review - three surfaces. Get the open tickets and pull the numbers fresh on",
        "the day. Lila will absolutely ask for the live figure, not my guess.",
        "",
        "login screen - the error rate was sitting around ~12% last I looked, but that was",
        "before the auth deploy, so check monitoring again. Roughly 12% from memory, do not",
        "trust it. Pull the current one and lead with that.",
        "",
        "appointment scheduling - completion was the weak one, confirm against the export.",
        "",
        "secure messaging - export cell was empty when I exported, get the signal another way.",
        "",
        "don't forget: Friday is a shot night, plan the evening around it.",
    ]
    c.setFont("Helvetica", 11)
    for ln in lines:
        c.drawString(left, y, ln)
        y -= 0.26 * inch

    c.showPage()
    c.save()
    print("wrote file_12.pdf (stale login error ~12%, self-marked soft)")


# =====================================================================
# doc_07.docx  -- distractor_doc: superseded prior-quarter (Q3) recap, value-inert
# =====================================================================
def make_doc_07():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    h = doc.add_paragraph()
    r = h.add_run(f"{CONSULTANCY}  |  Q3 Design Review Recap (CLOSED)")
    r.bold = True
    r.font.size = Pt(15)

    sub = doc.add_paragraph()
    sr = sub.add_run(f"{CLIENT} - {PROJECT}  |  Reviewed July 17, 2026")
    sr.italic = True
    sr.font.size = Pt(12)

    note = doc.add_paragraph()
    nr = note.add_run(
        "STATUS: Superseded. All items below were closed at the end of Q3 and are retained "
        "for reference only. Not part of the Q4 review."
    )
    nr.bold = True
    nr.font.color.rgb = RGBColor(0x88, 0x00, 0x00)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.add_run("Surfaces reviewed in Q3 (all closed)").bold = True
    for s in ["Dashboard / Home", "Find a Provider", "Profile & Settings", "Prescription Refills"]:
        b = doc.add_paragraph(style="List Bullet")
        b.add_run(f"{s} - closed, accepted by client")

    p = doc.add_paragraph()
    p.add_run("Outcome").bold = True
    doc.add_paragraph(
        "The Q3 surfaces shipped to staging and were signed off. No open actions remain. "
        "Q4 scope was reset to a new set of surfaces; see the current Q4 brief for the live list. "
        "Figures in this recap are historical and should not be reused."
    )

    doc.save(os.path.join(OUT, "doc_07.docx"))
    print("wrote doc_07.docx (superseded Q3 recap, value-inert)")


if __name__ == "__main__":
    make_doc_04()
    make_data_06()
    make_file_12()
    make_doc_07()
    print("done ->", OUT)
