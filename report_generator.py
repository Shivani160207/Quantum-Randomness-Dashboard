from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable
)
from reportlab.graphics.shapes import Drawing, String, Rect, Line
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.charts.legends import Legend

# Report palette
NAVY = colors.HexColor("#172554")
BLUE = colors.HexColor("#3157A4")
PURPLE = colors.HexColor("#6856C7")
TEAL = colors.HexColor("#159A8C")
INK = colors.HexColor("#202938")
MUTED = colors.HexColor("#657185")
PALE = colors.HexColor("#EEF2FA")
GRID = colors.HexColor("#D8DFEA")
WHITE = colors.white


def _safe(value):
    """Escape values before placing them inside ReportLab Paragraph markup."""
    return escape(str(value))


def _format(value, digits=5):
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _paragraph(value, style):
    return Paragraph(_safe(value), style)


def _draw_page(canvas, document):
    """Consistent running header, footer and page number on every page."""
    canvas.saveState()
    width, height = A4
    if document.page > 1:
        canvas.setStrokeColor(GRID)
        canvas.setLineWidth(0.6)
        canvas.line(18 * mm, height - 15 * mm, width - 18 * mm, height - 15 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, height - 12 * mm, "QUANTUM RANDOMNESS DASHBOARD")
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.6)
    canvas.line(18 * mm, 14 * mm, width - 18 * mm, 14 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 9 * mm, "Quantum vs Classical Experiment Report")
    canvas.drawRightString(width - 18 * mm, 9 * mm, f"Page {document.page}")
    canvas.restoreState()


def _make_bar_chart(labels, values):
    """Draw a compact bar chart with distinct colours for each generator."""
    drawing = Drawing(485, 235)
    left, bottom, chart_width, chart_height = 52, 48, 405, 145
    maximum = max(values or [0])
    axis_max = max(1, maximum * 1.2)

    drawing.add(String(242, 218, "Outcome frequency comparison", textAnchor="middle",
                       fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))
    # Horizontal gridlines and value labels.
    for tick in range(6):
        value = axis_max * tick / 5
        y = bottom + chart_height * tick / 5
        drawing.add(Line(left, y, left + chart_width, y, strokeColor=GRID, strokeWidth=0.5))
        drawing.add(String(left - 8, y - 2, f"{int(value):,}", textAnchor="end",
                           fontName="Helvetica", fontSize=7, fillColor=MUTED))

    slot = chart_width / max(1, len(values))
    bar_width = min(54, slot * 0.58)
    fills = [PURPLE, PURPLE, TEAL, TEAL]
    for index, (label, value) in enumerate(zip(labels, values)):
        height = max(0, float(value)) / axis_max * chart_height
        x = left + slot * index + (slot - bar_width) / 2
        drawing.add(Rect(x, bottom, bar_width, height,
                        fillColor=fills[index % len(fills)], strokeColor=None))
        drawing.add(String(x + bar_width / 2, bottom - 15, str(label),
                           textAnchor="middle", fontName="Helvetica", fontSize=7,
                           fillColor=INK))
    drawing.add(Line(left, bottom, left + chart_width, bottom,
                     strokeColor=MUTED, strokeWidth=0.7))
    # Compact legend clarifies the colour grouping.
    drawing.add(Rect(155, 10, 8, 8, fillColor=PURPLE, strokeColor=None))
    drawing.add(String(168, 11, "Quantum simulator", fontName="Helvetica", fontSize=8, fillColor=INK))
    drawing.add(Rect(285, 10, 8, 8, fillColor=TEAL, strokeColor=None))
    drawing.add(String(298, 11, "Classical PRNG", fontName="Helvetica", fontSize=8, fillColor=INK))
    return drawing


def _make_autocorrelation_chart(quantum_rows, classical_rows):
    q_data = [(int(row["Lag"]), float(row["Autocorrelation"]))
              for row in quantum_rows if row.get("Autocorrelation") is not None]
    c_data = [(int(row["Lag"]), float(row["Autocorrelation"]))
              for row in classical_rows if row.get("Autocorrelation") is not None]
    if not q_data and not c_data:
        return Spacer(1, 1)

    drawing = Drawing(485, 235)
    chart = LinePlot()
    chart.x, chart.y = 48, 45
    chart.width, chart.height = 405, 150
    chart.data = [q_data, c_data]
    chart.xValueAxis.valueMin = 1
    chart.xValueAxis.valueMax = max([p[0] for p in q_data + c_data] or [10])
    chart.xValueAxis.labels.fontName = "Helvetica"
    chart.xValueAxis.labels.fontSize = 7
    chart.yValueAxis.valueMin = -1
    chart.yValueAxis.valueMax = 1
    chart.yValueAxis.valueStep = 0.5
    chart.yValueAxis.labels.fontName = "Helvetica"
    chart.yValueAxis.labels.fontSize = 7
    chart.lines[0].strokeColor = PURPLE
    chart.lines[1].strokeColor = TEAL
    chart.lines[0].strokeWidth = 1.8
    chart.lines[1].strokeWidth = 1.8
    chart.xValueAxis.strokeColor = GRID
    chart.yValueAxis.strokeColor = GRID
    drawing.add(chart)
    drawing.add(String(242, 218, "Lagged ±1 correlation diagnostic", textAnchor="middle",
                       fontName="Helvetica-Bold", fontSize=10, fillColor=NAVY))
    legend = Legend()
    legend.x, legend.y = 150, 8
    legend.fontName = "Helvetica"
    legend.fontSize = 8
    legend.colorNamePairs = [(PURPLE, "Quantum simulator"), (TEAL, "Classical PRNG")]
    drawing.add(legend)
    return drawing


def _styled_table(data, widths=None):
    cell_style = ParagraphStyle(
        "ReportTableCell", fontName="Helvetica", fontSize=8,
        leading=10, textColor=INK, spaceAfter=0, spaceBefore=0
    )
    header_style = ParagraphStyle(
        "ReportTableHeader", parent=cell_style,
        fontName="Helvetica-Bold", textColor=WHITE
    )
    wrapped = []
    for row_index, row in enumerate(data):
        style = header_style if row_index == 0 else cell_style
        wrapped.append([Paragraph(_safe(value), style) for value in row])

    table = Table(wrapped, colWidths=widths, repeatRows=1, hAlign="LEFT", splitByRow=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
        ("GRID", (0, 0), (-1, -1), 0.45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return table


def generate_pdf_report(report_data, output_path=None):
    """Generate a polished PDF from the dashboard comparison-results dictionary.

    Returns PDF bytes when output_path is omitted. If a path is supplied, writes
    the file there and returns the generated bytes as well.
    """
    if not isinstance(report_data, dict):
        raise TypeError("report_data must be a dictionary of comparison results")

    buffer = BytesIO()
    destination = str(output_path) if output_path is not None else buffer
    document = SimpleDocTemplate(
        destination, pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=21 * mm,
        title="Quantum Randomness Experiment Report",
        author="Quantum Randomness Dashboard",
        subject="Statistical comparison of simulated quantum and classical random bits"
    )

    base = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CoverTitle", parent=base["Title"], fontName="Helvetica-Bold",
        fontSize=23, leading=29, textColor=NAVY, alignment=TA_CENTER,
        spaceAfter=9
    )
    subtitle_style = ParagraphStyle(
        "CoverSubtitle", parent=base["Normal"], fontSize=11,
        leading=16, textColor=MUTED, alignment=TA_CENTER, spaceAfter=12
    )
    section_style = ParagraphStyle(
        "ReportSection", parent=base["Heading2"], fontName="Helvetica-Bold",
        fontSize=13, leading=17, textColor=NAVY,
        spaceBefore=13, spaceAfter=7, keepWithNext=True
    )
    sub_style = ParagraphStyle(
        "ReportSubsection", parent=base["Heading3"], fontName="Helvetica-Bold",
        fontSize=9.5, leading=13, textColor=BLUE,
        spaceBefore=8, spaceAfter=5, keepWithNext=True
    )
    body_style = ParagraphStyle(
        "ReportBody", parent=base["BodyText"], fontName="Helvetica",
        fontSize=9, leading=13, textColor=INK, spaceAfter=6
    )
    note_style = ParagraphStyle(
        "ReportNote", parent=body_style, fontSize=8, leading=11,
        textColor=MUTED, backColor=PALE, borderColor=GRID,
        borderWidth=0.5, borderPadding=8, spaceBefore=5, spaceAfter=8
    )
    meta_style = ParagraphStyle(
        "ReportMeta", parent=body_style, alignment=TA_CENTER,
        fontSize=8.5, textColor=MUTED
    )

    q = report_data.get("quantum") or {}
    c = report_data.get("classical") or {}
    qstats = report_data.get("quantum_stats") or {}
    cstats = report_data.get("classical_stats") or {}
    shots = report_data.get("shots", "N/A")

    story = [
        Spacer(1, 12 * mm),
        Paragraph("QUANTUM RANDOMNESS", subtitle_style),
        Paragraph("Experiment Analysis Report", title_style),
        Paragraph("Quantum Simulator vs Classical Pseudorandom Generator", subtitle_style),
        Spacer(1, 5 * mm),
        HRFlowable(width="72%", thickness=2, color=PURPLE, hAlign="CENTER"),
        Spacer(1, 8 * mm),
        Paragraph(f"Generated on {datetime.now().strftime('%d %B %Y, %I:%M %p')}", meta_style),
        Paragraph(f"Number of samples per generator: {_safe(shots)}", meta_style),
        Spacer(1, 12 * mm),
        Paragraph("Executive Summary", section_style),
        Paragraph(
            "This report presents a side-by-side analysis of binary outcomes from a "
            "Qiskit Aer quantum circuit simulation and Python's pseudorandom number "
            "generator (PRNG). It summarizes observed frequencies, execution timings, "
            "and selected statistical diagnostics. The results describe this experiment "
            "only and should not be interpreted as proof of randomness or security.", body_style
        ),
        Paragraph("1. Experiment Overview", section_style),
        Paragraph(
            "The quantum generator prepares a single qubit with a Hadamard gate and "
            "measures it in the computational basis. The classical baseline generates "
            "bits using Python's random-number facilities. Both generators are evaluated "
            "using the same requested sample count.", body_style
        ),
        Paragraph("2. Experiment Results", section_style),
        _styled_table([
            ["Metric", "Quantum simulator", "Classical PRNG"],
            ["Measurements", shots, shots],
            ["Zero outcomes", q.get("zero", "N/A"), c.get("zero", "N/A")],
            ["One outcomes", q.get("one", "N/A"), c.get("one", "N/A")],
            ["Execution time (seconds)", _format(q.get("time")), _format(c.get("time"))],
            ["Zero percentage", _format(qstats.get("Zero Percentage", "N/A")), _format(cstats.get("Zero Percentage", "N/A"))],
            ["One percentage", _format(qstats.get("One Percentage", "N/A")), _format(cstats.get("One Percentage", "N/A"))],
            ["Deviation from 50%", _format(qstats.get("Deviation from 50%", "N/A")), _format(cstats.get("Deviation from 50%", "N/A"))],
        ], [57 * mm, 57 * mm, 57 * mm]),
        Spacer(1, 4),
    ]

    first_diagnostic = True

    def add_metric_table(title, q_result, c_result, keys):
        nonlocal first_diagnostic
        rows = [["Metric", "Quantum simulator", "Classical PRNG"]]
        for label, key in keys:
            rows.append([label, _format(q_result.get(key, "N/A")), _format(c_result.get(key, "N/A"))])
        block = []
        if first_diagnostic:
            block.append(Paragraph("3. Statistical Diagnostics", section_style))
            first_diagnostic = False
        block.extend([Paragraph(title, sub_style),
                      _styled_table(rows, [57 * mm, 57 * mm, 57 * mm]), Spacer(1, 5)])
        story.append(KeepTogether(block))

    add_metric_table("3.1 Chi-square goodness-of-fit", report_data.get("quantum_quality") or {},
                     report_data.get("classical_quality") or {}, [
        ("Chi-square statistic", "Chi-square Statistic"),
        ("P-value", "P-value"),
        ("Interpretation", "Interpretation")
    ])
    add_metric_table("3.2 Binary Shannon entropy", report_data.get("quantum_entropy") or {},
                     report_data.get("classical_entropy") or {}, [
        ("Entropy (bits)", "Entropy"),
        ("Maximum entropy (bits)", "Maximum Entropy"),
        ("Entropy percentage", "Entropy Percentage")
    ])
    add_metric_table("3.3 Runs test", report_data.get("quantum_runs") or {},
                     report_data.get("classical_runs") or {}, [
        ("Total runs", "Total Runs"),
        ("Expected runs", "Expected Runs"),
        ("Z-score", "Z-Score"),
        ("Interpretation", "Interpretation")
    ])

    quantum_auto = report_data.get("quantum_autocorrelation") or []
    classical_auto = report_data.get("classical_autocorrelation") or []
    if quantum_auto or classical_auto:
        story.append(Paragraph("3.4 Autocorrelation by lag", sub_style))
        q_map = {int(row["Lag"]): row.get("Autocorrelation", "N/A") for row in quantum_auto}
        c_map = {int(row["Lag"]): row.get("Autocorrelation", "N/A") for row in classical_auto}
        auto_rows = [["Lag", "Quantum simulator", "Classical PRNG"]]
        for lag in sorted(set(q_map) | set(c_map)):
            auto_rows.append([lag, _format(q_map.get(lag, "N/A")), _format(c_map.get(lag, "N/A"))])
        story.extend([_styled_table(auto_rows, [35 * mm, 68 * mm, 68 * mm]), Spacer(1, 5)])
        if quantum_auto and classical_auto:
            story.extend([_make_autocorrelation_chart(quantum_auto, classical_auto), Spacer(1, 12 * mm)])

    outcome_values = [int(q.get("zero", 0) or 0), int(q.get("one", 0) or 0),
                      int(c.get("zero", 0) or 0), int(c.get("one", 0) or 0)]
    story += [
        KeepTogether([Paragraph("4. Outcome Distribution", section_style),
                      _make_bar_chart(["Quantum 0", "Quantum 1", "Classical 0", "Classical 1"], outcome_values)]),
        Spacer(1, 5 * mm),
        Paragraph("5. Interpretation", section_style),
        Paragraph(
            "The chi-square test checks whether the observed zero/one counts depart "
            "significantly from a specified 50:50 model. A p-value of 0.05 or greater "
            "means that this test did not detect a statistically significant departure; "
            "it does not establish that the model is true. The runs test examines the "
            "number of consecutive groups in the bit sequence. The autocorrelation "
            "diagnostic examines lagged relationships. Each test covers only a limited "
            "property of the sequence.", body_style
        ),
        Paragraph("6. Limitations and Responsible Interpretation", section_style),
        Paragraph(
            "<b>Simulation:</b> Quantum outcomes in this project are produced by Qiskit "
            "Aer simulation, not by physical quantum hardware or a hardware quantum "
            "entropy source.<br/><br/>"
            "<b>Classical baseline:</b> Python's standard random generator is a "
            "pseudorandom generator and is not intended for cryptographic security.<br/><br/>"
            "<b>Entropy:</b> Binary Shannon entropy calculated from outcome frequencies "
            "measures balance between zeros and ones; it does not by itself measure "
            "sequence unpredictability.<br/><br/>"
            "<b>Statistical tests:</b> Passing these diagnostics does not prove true "
            "randomness, independence, or cryptographic security. Results can vary "
            "between runs.<br/><br/>"
            "<b>Timing:</b> Execution times include simulator and software overhead and "
            "are not a direct comparison of quantum hardware with classical hardware.", body_style
        ),
        Paragraph(
            "Conclusion: this dashboard is an educational and experimental comparison "
            "tool. In this run, the quantum simulator produced "
            f"{_safe(q.get('zero', 'N/A'))} zero outcomes and {_safe(q.get('one', 'N/A'))} one outcomes, "
            "while the classical PRNG produced "
            f"{_safe(c.get('zero', 'N/A'))} zero outcomes and {_safe(c.get('one', 'N/A'))} one outcomes. "
            "These observed differences describe this sample only; they do not establish "
            "that either generator is more random. Interpret all results within the scope "
            "and limitations of the implemented generators and statistical tests.", note_style
        ),
    ]

    document.build(story, onFirstPage=_draw_page, onLaterPages=_draw_page)

    if output_path is not None:
        with open(output_path, "rb") as generated:
            return generated.read()
    return buffer.getvalue()


