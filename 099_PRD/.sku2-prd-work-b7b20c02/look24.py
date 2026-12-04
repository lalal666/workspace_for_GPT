from check24 import *
for r in d.xpath('//tr[td]|//p|//li'):
 t=tx(r)
 if re.search('0[.]30|0\\.3[ ～~-]*3\\.0|11\\.3|32 条|32条|120 KB|−85|[Φφ]62|800 lx|00:05|00：05|2 个心跳|0[.]3 V|8 m.*6 m|≥20 N|30/50|2\\.0 μA|20%.*5%|5%.*20%|2 m～|安装高度|墙装高度|吸顶高度|WorkBuddy|4\\.1\\.1\\.4',t,re.I) and 'S-02' not in t: print(t[:300])
print('SPEC')
for x in d.xpath('//main//pre|//main//details/summary|//section[@id="ch-1"]//tr|//section[@id="ch-2"]/h4'):
 print(tx(x)[:125])
print('anchors',[(tx(a),a.get('href')) for a in d.xpath('//main//a[starts-with(@href,"#")]')])

