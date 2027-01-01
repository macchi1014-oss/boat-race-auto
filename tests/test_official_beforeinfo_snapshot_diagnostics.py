import unittest
from types import SimpleNamespace

from official_beforeinfo_snapshot import fetch_preview


class FakeResponse:
    def __init__(self, html):
        self.text = html
        self.headers = {}
        self.status_code = 200
        self.elapsed = SimpleNamespace(total_seconds=lambda: 0.01)
        self.apparent_encoding = "utf-8"
        self.encoding = "utf-8"

    def raise_for_status(self):
        return None


class FakeSession:
    def __init__(self, html):
        self.response = FakeResponse(html)
        self.cookies = SimpleNamespace(clear=lambda: None)

    def get(self, *args, **kwargs):
        return self.response


def preview_html(missing_exhibition_time_for=None, include_tables=True):
    if not include_tables:
        return "<html><head><title>Changed layout</title></head><body></body></html>"

    exhibition_rows = []
    start_rows = []
    for lane in range(1, 7):
        exhibition_time = "" if lane == missing_exhibition_time_for else f"6.{lane}5"
        cells = [
            str(lane), "photo", "racer", "52.0", exhibition_time,
            "0.0", "prop", "R", "x", str(lane),
        ]
        exhibition_rows.append(
            "<tbody><tr>" + "".join(f"<td>{value}</td>" for value in cells) + "</tr></tbody>"
        )
        start_rows.append(
            "<tr>"
            f'<td><span class="table1_boatImage1Number">{lane}</span></td>'
            f'<td><span class="table1_boatImage1Time">.1{lane}</span></td>'
            "</tr>"
        )
    return (
        "<html><head><title>Preview</title></head><body>"
        '<table class="is-w748">' + "".join(exhibition_rows) + "</table>"
        '<table class="is-w238"><tbody>' + "".join(start_rows) + "</tbody></table>"
        "</body></html>"
    )


class OfficialPreviewDiagnosticsTests(unittest.TestCase):
    def test_complete_preview_has_no_parse_diagnostics(self):
        result = fetch_preview(
            FakeSession(preview_html()), "20270101", 1, 1, None
        )

        self.assertIsNone(result["parse_diagnostics"])
        self.assertEqual(result["field_counts"]["exhibition_time"], 6)
        self.assertEqual(result["field_counts"]["exhibition_course_number"], 6)
        self.assertEqual(result["field_counts"]["start_table_course_number"], 6)
        self.assertEqual(result["field_counts"]["start_timing"], 6)

    def test_partial_preview_records_per_boat_and_cell_diagnostics(self):
        result = fetch_preview(
            FakeSession(preview_html(missing_exhibition_time_for=3)),
            "20270101", 1, 1, None,
        )

        diagnostics = result["parse_diagnostics"]
        self.assertIsNotNone(diagnostics)
        self.assertEqual(diagnostics["reason"], "partial_preview_parse")
        self.assertEqual(diagnostics["field_counts"]["exhibition_time"], 5)
        self.assertIsNone(diagnostics["boats"]["3"]["exhibition_time"])
        row3 = next(row for row in diagnostics["exhibition_rows"] if row["entry_number"] == 3)
        self.assertEqual(len(row3["cells"]), 10)
        self.assertEqual(row3["cells"][4]["text"], "")

    def test_missing_preview_tables_raise_structure_error(self):
        with self.assertRaisesRegex(ValueError, "official page structure missing"):
            fetch_preview(
                FakeSession(preview_html(include_tables=False)),
                "20270101", 1, 1, None,
            )


if __name__ == "__main__":
    unittest.main()
