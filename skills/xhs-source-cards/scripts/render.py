"""Render trusted local card data. Works without network access."""
import argparse
from layout import layout, PALETTES
from PIL import Image
import json

from html import escape
from pathlib import Path

def need(ok, why):
    if not ok:
        raise ValueError(why)


def esc(value):
    need(isinstance(value, str) and value.strip(), "Empty or non-text field")
    return escape(value)


def compile_deck(src, out, html_only):
    data = json.loads(src.read_text(encoding="utf-8"))
    theme = data.get("theme", "pine")
    need(theme in PALETTES, "Unknown theme")
    facts = data["facts"]
    need(facts and isinstance(facts, dict), "No verified facts")
    audit = ["# 作者核对表", ""]
    for code, f in facts.items():
        for key in ("source", "loc", "claim"):
            esc(f[key])
        audit.append(f'- {code} ｜ {f["claim"]} ｜ {f["source"]} · {f["loc"]}')
    audit += ["", "## 未采用或未验证"] + ["- "+s for s in data.get("skipped", [])]
    audit += ["", "## 每页对应的依据"]
    pages = data["pages"]
    need(pages and pages[0]["type"] == "cover", "Start with cover")
    html = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
            '<meta name="viewport" content="width=360"><title>'+esc(data["series"])+'</title>',
            '<style>body{margin:0;background:#ddd}svg{display:block;margin:12px auto;width:min(100%,540px);break-after:page}@media print{svg{width:100%;margin:0}}</style><body>']
    texts, images = [], []
    for i, page in enumerate(pages, 1):
        refs = page["refs"]
        need(isinstance(refs,list) and refs and all(k in facts for k in refs), f"Page {i} missing fact")
        audit.append(f'{i}. {page["title"].replace(chr(10)," ")} ｜ '+", ".join(refs))
        im,svg = layout(data,page,i,src.resolve().parent)
        images.append(im)
        html.append(svg)
        if page["type"] == "quote":
            texts.append(page["body"])
    html.append("</body></html>")
    caption = "\n".join(data["titles"])+"\n\n"+data["caption"]
    out.mkdir(parents=True, exist_ok=False)
    for name, value in [("cards.html","".join(html)),("audit.md","\n".join(audit)),
                        ("caption.txt",caption),("copy.txt","\n\n".join(texts))]:
        if value:
            (out/name).write_text(value+"\n", encoding="utf-8")


    if not html_only:
        cols = min(3,len(images))
        contact = Image.new("RGB",(cols*372,((len(images)+cols-1)//cols)*492),"#ddd")
        for i, im in enumerate(images):
            im.save(out/f"{i+1:02d}.png")
            contact.paste(im.resize((360,480),Image.Resampling.LANCZOS),
                          (i%cols*372+6,i//cols*492+6))
        contact.save(out/"contact.jpg",quality=94)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--html-only",action="store_true")
    args = parser.parse_args()
    compile_deck(args.input, args.output, args.html_only)
