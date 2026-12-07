"""Kiểm thử chuyển đổi tài liệu sang Markdown."""

from pathlib import Path
import tempfile
import unittest
import zipfile

from docx import Document

from scripts.convert_docs import convert_directory, main


def _create_sample_pptx(path: Path, slides: list[str]) -> None:
    ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    with zipfile.ZipFile(path, "w") as archive:
        for idx, text in enumerate(slides, start=1):
            xml = (
                f'<p:sld xmlns:a="{ns}" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                f"<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>{text}</a:t></a:r></a:p>"
                f"</p:txBody></p:sp></p:spTree></p:cSld></p:sld>"
            )
            archive.writestr(f"ppt/slides/slide{idx}.xml", xml.encode("utf-8"))


class ConvertDocsTests(unittest.TestCase):
    def test_convert_supported_formats_and_skip_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "nguon"
            dst = root / "md"
            src.mkdir()

            doc = Document()
            doc.add_heading("Tích hợp hệ thống", level=1)
            doc.add_paragraph("Nội dung tiếng Việt có dấu đầy đủ.")
            table = doc.add_table(rows=2, cols=2)
            table.cell(0, 0).text = "Dịch vụ"
            table.cell(0, 1).text = "Cổng"
            table.cell(1, 0).text = "Gateway"
            table.cell(1, 1).text = "8080"
            doc.save(str(src / "de_bai.docx"))

            _create_sample_pptx(src / "slide.pptx", ["Giới thiệu môn học", "Kiến trúc API"])
            (src / "spec.html").write_text("<h1>Đặc tả</h1><p>Đoạn văn bản</p>", encoding="utf-8")
            (src / "sample.json").write_text('{"status": "ok"}', encoding="utf-8")

            converted, skipped, errors = convert_directory(src, dst)
            self.assertEqual(errors, [])
            self.assertEqual(converted, 4)
            self.assertEqual(skipped, 0)

            docx_md = (dst / "de_bai.md").read_text(encoding="utf-8")
            self.assertIn("# Tích hợp hệ thống", docx_md)
            self.assertIn("Nội dung tiếng Việt có dấu đầy đủ.", docx_md)
            self.assertIn("| Dịch vụ | Cổng |", docx_md)

            pptx_md = (dst / "slide.md").read_text(encoding="utf-8")
            self.assertIn("## Slide 1", pptx_md)
            self.assertIn("Kiến trúc API", pptx_md)

            html_md = (dst / "spec.md").read_text(encoding="utf-8")
            self.assertIn("# Đặc tả", html_md)

            json_md = (dst / "sample.md").read_text(encoding="utf-8")
            self.assertIn("```json", json_md)

            converted2, skipped2, errors2 = convert_directory(src, dst)
            self.assertEqual((converted2, skipped2, errors2), (0, 4, []))

            exit_code = main(["--src", str(src), "--dst", str(dst), "--force"])
            self.assertEqual(exit_code, 0)

    def test_image_skipped_and_unsupported_extension_returns_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "nguon"
            dst = root / "md"
            src.mkdir()
            (src / "diagram.png").write_bytes(b"png")
            (src / "unknown.xyz").write_bytes(b"xyz")

            converted, skipped, errors = convert_directory(src, dst)
            self.assertEqual((converted, skipped), (0, 1))
            self.assertEqual(len(errors), 1)
            self.assertIn("Chưa hỗ trợ định dạng '.xyz'", errors[0])

    def test_convert_zip_archive_creates_markdown_and_skips_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "nguon"
            dst = root / "md"
            src.mkdir()
            zip_path = src / "sample.zip"
            with zipfile.ZipFile(zip_path, "w") as archive:
                archive.writestr("README.md", "# Tài liệu mẫu\n")
                archive.writestr("services/app.js", "console.log('ok');\n")
                archive.writestr("img/arch.png", b"png")

            converted, skipped, errors = convert_directory(src, dst)
            self.assertEqual((converted, skipped, errors), (1, 0, []))
            self.assertTrue((dst / "sample" / "INDEX.md").exists())
            self.assertIn("# Tài liệu mẫu", (dst / "sample" / "README.md").read_text(encoding="utf-8"))
            self.assertIn("```javascript", (dst / "sample" / "services" / "app.js.md").read_text(encoding="utf-8"))

            converted2, skipped2, errors2 = convert_directory(src, dst)
            self.assertEqual((converted2, skipped2, errors2), (0, 1, []))


if __name__ == "__main__":
    unittest.main()
