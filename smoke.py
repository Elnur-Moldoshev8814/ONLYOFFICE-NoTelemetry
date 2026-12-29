"""Exercise the installed converter with synthetic documents. No user files."""
import argparse
import os
import xml.etree.ElementTree as ET
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile


def smoke(app):
    converter = app / "converter"
    x2t = converter / ("x2t.exe" if os.name == "nt" else "x2t")
    env = os.environ.copy()
    if os.name == "nt":
        env["PATH"] = str(app) + os.pathsep + env["PATH"]
    else:
        env["LD_LIBRARY_PATH"] = os.pathsep.join(map(str, (converter, app)))
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)

        fonts = root / "fonts"
        fonts.mkdir()
        subprocess.run([str(x2t), "-create-allfonts", str(fonts), str(app / "fonts")],
                       cwd=converter, env=env, check=True, timeout=180)
        if not (fonts / "AllFonts.js").is_file():
            raise ValueError("Missing temporary font index")

        def convert(source, name):
            output = root / name
            job = ET.Element("TaskQueueDataConvert")
            for key, value in {"m_sFileFrom": source, "m_sFileTo": output,
                               "m_sFontDir": fonts, "m_sAllFontsPath": fonts / "AllFonts.js"}.items():
                ET.SubElement(job, key).text = str(value)
            xml = root / "job.xml"
            ET.ElementTree(job).write(xml, encoding="utf-8", xml_declaration=True)
            subprocess.run([str(x2t), str(xml)], cwd=converter,
                           env=env, check=True, timeout=120)
            if not output.stat().st_size:
                raise ValueError(name)
            print(source.suffix, "->", output.suffix, output.stat().st_size, flush=True)
            return output

        text = root / "sample.txt"
        text.write_text("OfficeLocalSmoke42 test", encoding="utf-8-sig")
        doc = convert(text, "sample.docx")
        with ZipFile(doc) as archive:
            if b"OfficeLocalSmoke42" not in archive.read("word/document.xml"):
                raise ValueError("DOCX content did not survive conversion")
        for ext in ("docx", "xlsx", "pptx"):
            source = doc if ext == "docx" else converter / "empty" / "en-US" / ("new." + ext)
            output = convert(source, ext + ".pdf")
            data = output.read_bytes()
            if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
                raise ValueError("Invalid PDF for " + ext)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installed", type=Path)
    smoke(parser.parse_args().installed.resolve(strict=True))
