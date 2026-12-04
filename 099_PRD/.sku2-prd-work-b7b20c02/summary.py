from inspect_sources import *
from collections import Counter
import sys
for a in sys.argv[1:]:
 if a=="html":
  for sec in tree.xpath("//section[h2]"):
   h=sec.xpath("./h2")[0]
   print("\n",h.text_content(),[(e.tag,e.get('class','')) for e in sec][:12])
   for t in sec.xpath(".//table"):
    rows=t.xpath(".//tr");print(len(rows),[norm(c.text_content()) for c in rows[0]])
   print("figures",[(svg.get("viewbox"),norm(svg.text_content())[:170]) for svg in sec.xpath('.//svg')])
 if a=="evt":
  for t in tree.xpath('//*[@id="s7"]/..//table'):
   er=[r for r in t.xpath('.//tr') if r.xpath('./td') and re.match(r'^E\d{3}$',norm(r.xpath('./td')[0].text_content()))]
   if er:
    print("count, optional",len(er),Counter(norm(r[-1].text_content()) for r in er))
    for r in er: print(" | ".join(norm(c.text_content()) for c in list(r)[:3]))
 if a=="mdrows":
  for i,s in enumerate(md,1):
   if re.match(r"^\| *(?:E-\d\d|FR-|NFR-|D-\d|TC-7\d)",s):
    cs=[norm(x) for x in s.strip("| ").split("|")];print(i, " | ".join(cs[:2])[:160])
 if a=="tables":
  intable=False; codeblock=False
  for i,s in enumerate(md,1):
   if s.startswith("```"): print("FENCE",i,s);codeblock=not codeblock
   if not codeblock and ((not intable and s.startswith("|")) or re.match(r"^#{2,5} ",s)): print(i,norm(s)[:145])
   elif not codeblock and intable and not s.startswith("|") and s.strip(): print("CONT",i,norm(s)[:150])
   intable=bool(s.strip()) and (s.startswith("|") or intable) and not codeblock

