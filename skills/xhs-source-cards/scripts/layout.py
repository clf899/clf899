"""A 360x480 design grid shared by selectable SVG and 3x PNG."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from io import BytesIO
import os
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps

PALETTES = {
    "pine": ("#112f31","#006454","#fffaf0","#def383","#e0ede6"),
    "berry": ("#401e31","#862445","#fff8ee","#ffca94","#ffe1e4"),
    "ink": ("#142443","#2245a2","#f8f7ef","#ffdc70","#e1eaff")
}


@lru_cache(None)
def font(size, bold):
    path = os.getenv("XHS_BOLD" if bold else "XHS_REGULAR")
    if path:
        index = os.getenv("XHS_INDEX","0")
    else:
        face = "Noto Sans CJK SC:style=" + ("Bold" if bold else "Regular")
        path, index = subprocess.check_output(
            ["fc-match","-f","%{file}|%{index}",face],text=True).split("|")
    return ImageFont.truetype(path, size*3, index=int(index or 0))


class Canvas:
    def __init__(self, bg):
        self.im = Image.new("RGB",(1080,1440),bg)
        self.draw = ImageDraw.Draw(self.im)
        self.svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 480" '
                    'font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">']
        self.box(0,0,360,480,bg)

    def box(self,x,y,w,h,c,r=0):
        self.draw.rounded_rectangle((x*3,y*3,(x+w)*3-1,(y+h)*3-1),r*3,fill=c)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')

    def text(self,x,y,s,size,c,w,bold=False,step=None):
        f = font(size,bold)
        step = step or int(size*1.43)
        for para in s.split("\n"):
            if not para:
                y += step//2
            while para:
                n = min(len(para),100)
                while n and f.getlength(para[:n])>w*3:
                    n -= 1
                while n>1 and ((n<len(para) and para[n] in "、，。？！：；）」”》%") or para[n-1] in "「（《“"):
                    n -= 1
                if not n:
                    raise ValueError("Column too narrow")
                row,para = para[:n],para[n:].lstrip()
                self.draw.text((x*3,(y+size)*3),row,font=f,fill=c,anchor="ls")
                self.svg.append(f'<text x="{x}" y="{y+size}" font-size="{size}" fill="{c}" '
                                f'font-weight="{700 if bold else 400}">{escape(row)}</text>')
                y += step
        return y

    def photo(self, file, alt):
        with Image.open(file) as raw:
            pic = ImageOps.exif_transpose(raw).convert("RGB")
            pic.thumbnail((948,690), Image.Resampling.LANCZOS)
        x,y = (1080-pic.width)//2, (690-pic.height)//2+351
        self.im.paste(pic,(x,y))
        buf=BytesIO()
        pic.save(buf,format="PNG")
        src=b64encode(buf.getvalue()).decode()
        self.svg.append(f'<image x="{x/3}" y="{y/3}" width="{pic.width/3}" height="{pic.height/3}" '
                        f'href="data:image/png;base64,{src}"><title>{escape(alt)}</title></image>')


def layout(d,p,i,folder):
    ink,a,paper,pop,soft = PALETTES[d.get("theme","pine")]
    k = p["type"]
    bg,fg = (a,paper) if k in ("cover","quote") else (soft if k=="check" else paper,ink)
    cv = Canvas(bg)
    t,b = cv.text,cv.box
    b(22,24,9,9,fg,5)
    if max(t(38,19,d["series"],12,fg,190,True),t(245,19,p["label"],12,fg,93,True))>40:
        raise ValueError(f"Shorten header {i}")
    b(22,46,316,1,fg)
    if k=="cover":
        first,sep,focus = p["title"].partition("\n")
        y=t(20,69,first,38,fg,322,True,51)
        if sep:
            y=t(20,y,focus,38,pop,322,True,51)
        y=t(23,y+19,p["lead"],18,fg,314,False,28)
        top=max(282,y+23)
        b(28,top+7,310,112,ink,12)
        b(22,top,310,112,paper,12)
        b(22,top,103,112,pop,12)
        b(110,top,15,112,pop)
        for yy in range(top+6,top+110,9):
            b(124,yy,1,4,ink)
        for yy in [top-7,top+105]:
            b(118,yy,14,14,a,7)
        y=max(top+112,t(38,top+24,p["badge"],22,ink,82,True,30)+7,
              t(143,top+26,p["result"],18,ink,180,True,28)+8)
        if y>top+112:
            raise ValueError(f"Shorten cover badge or result {i}")
    else:
        y=t(21,65,p["title"],28,pop if k=="quote" else fg,318,True,37)+17
        if k=="quote":
            if y > 119:
                raise ValueError("Use a single line quote title")
            b(22,y,316,310,paper,13)
            y=t(39,y+16,p["body"],18,ink,282,False,29)+16
            if y < 431:
                b(22,y,316,431-y,bg)
        elif k=="shot":
            file=(folder/p["image"]).resolve()
            if not file.is_relative_to(folder) or y>119:
                raise ValueError("Use a local image and one line title")
            b(22,117,316,230,soft,10)
            cv.photo(file,p["alt"])
            y=351
        else:
            rows=p["rows"]
            if not rows or (k=="compare" and len(rows)!=2):
                raise ValueError("Check row count")
            for j,(key,value) in enumerate(rows,1):
                if k in ("steps","check"):
                    if k=="steps":
                        b(22,y+3,34,34,a,17)
                        t(33,y+7,str(j),18,paper,22,True)
                    else:
                        b(22,y+3,34,34,pop,7)
                        t(31,y+7,"✓",18,ink,24,True)
                    y=t(69,y,key,19,ink,269,True,29)
                    y=t(69,y+2,value,17,ink,269,False,25)+15
                elif k=="fields":
                    b(22,y,316,1,soft)
                    y=max(t(22,y+13,key,16,a,90,True),t(122,y+12,value,18,ink,216,True))+15
                elif k=="compare":
                    b(22,y,316,130,soft if j==1 else pop,12)
                    end=t(38,y+15,key,16,ink,284,True,26)
                    end=t(38,end+4,value,17,ink,284,False,25)
                    if end>y+125:
                        raise ValueError(f"Shorten comparison on page {i}")
                    y+=142
                else:
                    raise ValueError(f"Unknown template {k}")
    if p.get("note"):
        y=t(23,y+7,p["note"],16,fg,314,False,24)
    if y>443:
        raise ValueError(f"Page {i} overflows at {y}. Shorten or split.")
    b(22,454,100,3,fg)
    b(22,454,round(i*100/len(d["pages"])),3,pop if bg==a else a)
    t(278,445,f'{i:02d} / {len(d["pages"]):02d}',12,fg,64,True)
    return cv.im, "".join(cv.svg)+"</svg>"
