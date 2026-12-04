from pathlib import Path
from lxml import html
from openpyxl import load_workbook
import json, re, sys
from collections import Counter
base = Path(__file__).resolve().parent
root = base.parent / "多合一"
names = ["多合一存在传感器-SKU2-双鉴存在传感器-V2.1-02.md","澜潮_微能量双鉴存在传感器_产品需求文档_PRD_v2.0.html","LC物模型定义总表V4.68(1).xlsx","LC-PIR01-BL-C3-2_matched.xlsx"]
def source(i):
    p = base/"source"/names[i]
    if p.is_file(): return p
    return [root/"PRD"/names[0],root/"参考资料"/names[1],root/"参考资料"/"LC物模型定义总表V4.68.xlsx", root/"BOM"/names[3]][i]
def norm(s): return " ".join(s.split())
def dump(p,data): (base/p).write_text(data,encoding="utf-8")
md = source(0).read_text(encoding="utf-8-sig").splitlines()
tree = html.fromstring(source(1).read_text(encoding="utf-8-sig"))
def extract():
    heads = [(i+1,x) for i,x in enumerate(md) if re.match(r"^#{1,6} ",x)]
    dump("mdheads.txt","\n".join(f"{i} {s}" for i,s in heads))
    print("MD",len(md),len(heads),[x for i,x in heads if x.startswith(("# ","## "))])
    print("HTML",[(h.tag,norm(h.text_content()),h.get('id'),h.getparent().tag,h.getparent().get('id')) for h in tree.xpath('//h1|//h2')])
    dump("htmlheads.txt","\n".join(f"{e.tag} {norm(e.text_content())}" for e in tree.xpath("//h1|//h2|//h3|//h4")))
    hparts=[]; hidx=0
    for e in tree.xpath('//body//*[self::h1 or self::h2 or self::h3 or self::h4 or self::p or self::li or self::tr or self::pre or ((self::div or self::span) and not(*) and normalize-space())]'):
        if e.tag=="h2": hidx+=1
        if e.tag=="tr": s=" | ".join(norm(c.text_content()) for c in e.xpath("./th|./td"))
        else: s=norm(e.text_content())
        if s: hparts.append((hidx,e.tag,s))
    for i in sorted(set(h[0] for h in hparts)): dump(f"ht{i:02}.txt","\n".join(x[2] for x in hparts if x[0]==i))
    print("media",[(x.tag,x.get("src"),x.get("class")) for x in tree.xpath('//img|//svg|//canvas|//script')][:40], "md images",[(i+1,x[:160]) for i,x in enumerate(md) if "![" in x][:60])
    for j in [2,3]:
        book=load_workbook(source(j),read_only=True,data_only=True)
        print("FILE",source(j).name)
        allrows={}
        for s in book:
            rows=[]
            for i,row in enumerate(s.values,1):
                vals = [f"{k}:{norm(str(v))}" for k,v in enumerate(row,1) if v is not None and str(v).strip()!=""]
                if vals: rows.append((i,vals))
            allrows[s.title]=rows
            print("SHEET",s.title,len(rows),s.max_column,rows[:1] if j==3 else "")
        dump("book"+str(j)+".json",json.dumps(allrows,ensure_ascii=False))
        book.close()
if __name__=="__main__": extract()
