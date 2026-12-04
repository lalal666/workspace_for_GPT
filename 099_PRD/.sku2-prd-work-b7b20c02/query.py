from inspect_sources import *
import argparse
ap=argparse.ArgumentParser()
ap.add_argument("mode");ap.add_argument("arg",nargs="*", default=[])
a=ap.parse_args()
if a.mode=="book":
    d=json.loads((base/("book"+a.arg[0]+".json")).read_text(encoding="utf8"))
    for sh in a.arg[1:]:
        print("==",sh)
        for ix,row in d[sh]: print(ix," | ".join(row))
elif a.mode=="md":
    i,j=map(int,a.arg[:2]); pat=re.compile(a.arg[2],re.I) if len(a.arg)>2 else None
    for k in range(i-1,j):
        if pat is None or pat.search(md[k]): print(k+1,md[k])
elif a.mode=="html":
    for arg in a.arg: print((base/f"ht{int(arg):02}.txt").read_text(encoding='utf8'))
elif a.mode=="tables":
    for h in tree.xpath("//section[h2]"):
        print(h[0].text_content()[:25],[(len(t.xpath(".//tr"))," / ".join(c.text_content() for c in t.xpath(".//tr[1]/th")[:8])) for t in h.xpath(".//table")])
elif a.mode=="catalog":
    for x in [e for e in tree.xpath("//section[h2]")]:
        print(norm(x.xpath("./h2")[0].text_content()),[(k.tag,k.get("class",""),norm(k.text_content())[:34]) for k in x if isinstance(k.tag,str) and k.tag not in ["h2"]][:65])

