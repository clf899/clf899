"""Local text extraction. Keep locators for the agent that reads the output."""
import json
import re
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def parts(path):
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        result = subprocess.run(["pdftotext", "-layout", str(path.resolve()), "-"],
                                check=True, capture_output=True)
        pages = result.stdout.decode("utf-8").split("\f")
        if pages and not pages[-1].strip():
            pages.pop()
        for i, page in enumerate(pages, 1):
            yield f"p{i}", page
    elif suffix in (".docx", ".pptx"):
        with ZipFile(path) as z:
            if suffix == ".docx":
                root = ET.fromstring(z.read("word/document.xml"))
                for i, p in enumerate(root.findall(".//{*}p"), 1):
                    yield f"¶{i}", "".join(t.text or "" for t in p.findall(".//{*}t"))
            else:
                ns = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
                pres = ET.fromstring(z.read("ppt/presentation.xml"))
                rel = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
                files = {e.get("Id"): e.get("Target") for e in rel}
                for i, slide in enumerate(pres.findall("./p:sldIdLst/p:sldId", ns), 1):
                    key = next(v for k, v in slide.attrib.items() if k.endswith("}id"))
                    name = files[key]
                    name = name[1:] if name.startswith("/") else "ppt/" + name
                    page = ET.fromstring(z.read(name))
                    yield f"slide{i}", "\n".join(t.text or "" for t in page.findall(".//{*}t"))
    elif suffix in (".txt", ".md", ".markdown"):
        for i, part in enumerate(re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig")), 1):
            yield f"¶{i}", part
    else:
        raise ValueError("Use visual reading or a native reader for this format")


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit("extract.py FILE [FILE ...]")
    out = []
    for i, name in enumerate(sys.argv[1:], 1):
        src = {"id": f"S{i}", "name": Path(name).name, "units": []}
        try:
            for loc, text in parts(Path(name)):
                src["units"].append({"loc": loc, "text": text.strip(),
                                     "check_image": not bool(text.strip())})
            if not src["units"]:
                src["error"] = "No text units found. Inspect original."
        except Exception as exc:
            src["error"] = str(exc)
        out.append(src)
    print(json.dumps(out, ensure_ascii=False, indent=2))
