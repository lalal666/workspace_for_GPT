from emit import *
from itertools import zip_longest
from collections import Counter
p=html.fromstring(path.read_text(encoding='utf8'))
def text0(e):return norm(e.text_content())
s=norm(' '.join(p.xpath('//main')[0].itertext()))
ids=[x.get("id") for x in p.xpath('//*[@id]')]
print("chapters",[text0(e) for e in p.xpath('//main//h2')])
print("STRUCT",len(p.xpath('//table')),len(p.xpath('//svg')),Counter(x for x in ids if ids.count(x)>1))
origids=lambda st:set(re.findall(r'(?<![\w-])(?:FR-(?:\d+\.\d+-\d+|\d{3}[a-z]?|[A-Z]+-\d+)|TC-\d{2}|D-\d{2}|NFR-\d{2}|E-\d{2}|E\d{3})(?![\w-])',st))
def leadids(root):
    return [text0(t) for t in root.xpath('.//tr/td[1]')]
srcfr=[v for v in leadids(section(5)) if v.startswith('FR-')]
events=[v for v in leadids(section(7)) if re.fullmatch(r'E\d{3}',v)]
mainids=leadids(p);print("primary FR",len(srcfr),'missing',set(srcfr)-set(mainids));print("matrix",len(events),"missing",set(events)-set(mainids))
t=p.xpath('//table[@class="eventmatrix"]')[0];main={text0(r[0]):[text0(c) for c in r] for r in t.xpath('.//tr[td]') if len(r)>2}
orig={text0(r[0]):[text0(c) for c in r] for r in section(7).xpath('.//tr[td]') if len(r)>8}
assert set(main)==set(orig) and all(main[k][3:]==orig[k][3:] for k in main)
print("TC",len(set(x for x in mainids if re.match(r'^TC-\d\d$',x))),"aliases",len(p.xpath('//table[@class="alias"]/tbody/tr')),"wire",len(p.xpath('//table[@class="wiretable"]/tbody/tr')))
raw=' '.join(md);print("orphan src ids",sorted(origids(raw)-origids(s)));print('anchorbroken',[x.get('href') for x in p.xpath('//a[starts-with(@href,"#")]') if x.get('href')[1:] not in ids])
for rx in [r'.{0,28}(?:50\s*[FＦ]|400\s*mAh|150\s*J|137\s*J|8\.4\s*个月|0.72\s*V|1.5–1.9\s*年|免换电|已验证|已具备|已定型|免维护|实测约|2.3\s*[µμ]A|50 lux 可自持).{0,30}',r'.{0,30}(?:第[一二三四五六七八九十]+章|SPST|单刀|<100 lux|S-0[1-9] 的.{0,20}已).{0,20}']:
    print("AUDIT", [(m.group()) for m in re.finditer(rx,s)][:100])
for r in p.xpath('//tr'):
    cells=r.xpath('./th|./td')
    if cells and all(not text0(e) for e in cells): print("emptyrow")
for c in p.xpath('//main//p|//main//td'):
    if ' | ' in c.text_content() and c.tag=='p':print('literal table',text0(c)[:90])
print("TYPES",[(x.get('class'),len(x.xpath('.//tr')),len(x.xpath('.//thead/tr/th'))) for x in p.xpath('//table[@class="tcgrid" or @class="wiretable" or @class="frtable" or @class="eventmatrix" or @class="propertytable"]')])
print("BADCTRL",len(re.findall(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]',path.read_text(encoding='utf8'))))
assert len(p.xpath('//main//h2'))==9 and len(p.xpath('//table[@class="eventmatrix"]/tbody/tr[td[9]]'))==54

