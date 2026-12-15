"""Report generation. Excel via openpyxl (always available); PDF via WeasyPrint.

One function per format, returning bytes. Wired to
GET /api/jobs/{id}/report.{pdf,xlsx} in app/api/routes.py.
Note: WeasyPrint needs GTK/Pango native libs — present in the Docker image,
often absent in a bare local venv, so the PDF route returns 501 there.
"""
from datetime import datetime, timezone
from html import escape
from io import BytesIO
from app.schemas import MonitorResult

WARNING_HEX = {"green": "#16a34a", "yellow": "#ca8a04", "orange": "#ea580c", "red": "#dc2626"}


def _rows(r: MonitorResult):
    rows = [
        ("Selected area", r.area_label),
        ("Data mode", "Synthetic demonstration" if r.demo else "Modeled estimate"),
        ("Previous period", f"{r.previous_period.start} to {r.previous_period.end}" if r.previous_period else "Unavailable"),
        ("Current period", f"{r.current_period.start} to {r.current_period.end}" if r.current_period else "Unavailable"),
        ("Previous carbon density (t C/ha)", r.previous_carbon),
        ("Current carbon density (t C/ha)", r.current_carbon),
        ("Change in modeled density (t C/ha)", r.carbon_change),
        ("Percentage change (%)", r.percentage_change),
        ("Status", r.status),
        ("Warning", r.warning.value.upper()),
    ]
    if r.coverage:
        rows.extend([
            ("Scenes passing filter, previous", r.coverage.previous_scenes),
            ("Scenes passing filter, current", r.coverage.current_scenes),
            ("Paired pixels scored", r.coverage.paired_pixels),
        ])
    rows.append(("Recommended action", r.recommended_action))
    return rows


INTERPRETATION = "Use for exploratory screening. Field verification is recommended before acting."


def to_xlsx(r: MonitorResult) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = Workbook()
    ws = wb.active
    ws.title = "Carbon Report"

    ws.append(["Mau Carbon Watch — Monitoring Report"])
    ws["A1"].font = Font(size=14, bold=True, color="166534")
    ws.append([f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}"])
    ws["A2"].font = Font(size=9, italic=True, color="777777")
    ws.append([])

    header_fill = PatternFill("solid", fgColor="166534")
    for col, name in enumerate(("Field", "Value"), start=1):
        cell = ws.cell(row=4, column=col, value=name)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
    for field, value in _rows(r):
        ws.append([field, value])
    if r.message:
        ws.append([])
        ws.append(["Summary", r.message])

    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 60
    for row in ws.iter_rows(min_row=5):
        if isinstance(row[1].value, str):
            row[1].data_type = "s"
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    ws.append(["Interpretation", INTERPRETATION])
    ws.cell(row=ws.max_row, column=2).alignment = Alignment(wrap_text=True, vertical="top")

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def to_pdf(r: MonitorResult) -> bytes:
    from weasyprint import HTML

    color = WARNING_HEX.get(r.warning.value, "#334155")
    generated = f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}"
    demo_note = '<p class="demo">Synthetic demonstration data.</p>' if r.demo else ""
    rows_html = "".join(
        f"<tr><th>{escape(k)}</th><td>{escape(str(v))}</td></tr>" for k, v in _rows(r)[:-1]
    )
    html = f"""
    <html><head><meta charset="utf-8"><style>
      @page {{ margin: 2cm; size: A4; }}
      body {{ font-family: 'Helvetica Neue', Arial, sans-serif; color: #1e293b; }}
      .brand {{ color: #166534; font-size: 22px; font-weight: 800; margin: 0; }}
      .sub {{ color: #64748b; font-size: 12px; margin: 2px 0 18px; }}
      .badge {{ display: inline-block; padding: 3px 12px; border-radius: 999px;
                color: #fff; background: {color}; font-weight: 700; font-size: 12px;
                text-transform: uppercase; letter-spacing: .04em; }}
      table {{ border-collapse: collapse; width: 100%; margin: 16px 0; font-size: 13px; }}
      th, td {{ border: 1px solid #e2e8f0; padding: 8px 12px; text-align: left; }}
      th {{ background: #f1f5f9; color: #475569; width: 40%; font-weight: 600; }}
      .action {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px;
                 padding: 12px; font-size: 13px; }}
      .demo {{ background:#fffbeb; border:1px solid #fde68a; color:#92400e;
               padding:8px 12px; border-radius:8px; font-size:12px; }}
      .msg {{ color:#334155; font-size:13px; }}
    </style></head><body>
      <h1 class="brand">🌲 Mau Carbon Watch — Monitoring Report</h1>
      <p class="sub">Generated {generated}</p>
      {demo_note}
      <p><span class="badge">{r.warning.value}</span></p>
      <table>{rows_html}</table>
      <p class="msg">{escape(r.message)}</p>
      <div class="action"><b>Recommended action</b> {escape(r.recommended_action)}</div>
      <p class="msg">{INTERPRETATION}</p>
    </body></html>
    """
    def deny_url(*args, **kwargs):
        raise ValueError("Report rendering uses embedded content only.")

    return HTML(string=html, url_fetcher=deny_url).write_pdf()
