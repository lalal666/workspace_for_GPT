from inspect_sources import *
for el in tree.xpath('//section[h2]'):
 id=el.xpath("./h2")[0].get("id")
 if id in ("s1","s2","s3","s4","s5","s6","s7","s9","s10","s11","s13","s14","s15"):
  print("==",id)
  for z in el.xpath('./p|./div[contains(@class,"callout")]'):
   print(norm(z.text_content())[:490])
print("PROPERTIES")
for r in tree.xpath('//*[@id="s6"]/..//table')[1].xpath('.//tr'):
 print(" | ".join(norm(c.text_content()) for c in r)[:450])
print("MD REF")
for l in md[771:829]:print(norm(l)[:470])

