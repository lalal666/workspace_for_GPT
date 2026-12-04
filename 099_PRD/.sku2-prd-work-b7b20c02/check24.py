from pathlib import Path
from lxml import html
import re, collections, hashlib
base=Path('多合一')
src=next((base/'PRD').glob('*V2.3.html'))
d=html.fromstring(src.read_text(encoding='utf8')); tx=lambda e:' '.join(e.text_content().split())
if __name__=='__main__':
 print('IDENTICAL',src.read_bytes()==next((base/'out').glob('*V2.3.html')).read_bytes())
 for sel in ['//main//h2|//main//h3|//main//h4','//main//figure|//main//pre|//main//svg','//main//tr[td]|//main//p|//main//li|//main//aside']:
  for e in d.xpath(sel):
   t=tx(e)
   if sel.startswith('//main//tr') and not re.search('S[-－]0?2|WorkBuddy|workbuddy|PRD-多合一存在传感器-wb',t,re.I):continue
   print(e.tag,e.get('id',''),t[:210])
 print(collections.Counter(e.tag for e in d.xpath('//main//*') if isinstance(e.tag,str)))

