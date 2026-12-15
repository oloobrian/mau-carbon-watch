from io import BytesIO
import sys
from types import SimpleNamespace

from openpyxl import load_workbook

from app.reports.export import to_pdf, to_xlsx
from app.schemas import MonitorResult


def example():
    return MonitorResult(
        area_label="Synthetic example", previous_carbon=80, current_carbon=60,
        carbon_change=-20, percentage_change=-25, status="Loss", warning="red",
        recommended_action="=1+1", message="<em>Review</em>", demo=True,
    )


def test_excel_stores_text_as_text():
    sheet = load_workbook(BytesIO(to_xlsx(example())), data_only=False).active
    matches = [row[1] for row in sheet.iter_rows() if row[0].value == "Recommended action"]
    assert matches[0].value == "=1+1"
    assert matches[0].data_type == "s"


def test_pdf_escapes_report_fields(monkeypatch):
    class Renderer:
        def __init__(self, *, string, url_fetcher):
            assert "&lt;em&gt;Review&lt;/em&gt;" in string
            assert "<em>Review</em>" not in string
            assert "Synthetic demonstration" in string
            assert callable(url_fetcher)

        def write_pdf(self):
            return b"renderer stub"

    monkeypatch.setitem(sys.modules, "weasyprint", SimpleNamespace(HTML=Renderer))
    assert to_pdf(example()) == b"renderer stub"
