from pathlib import Path
from copy import deepcopy
import re
from lxml import html, etree
here=Path(__file__).parent
src=next((here.parent/'多合一'/'out').glob('*V2.2.html'))
out=src.with_name(src.name.replace('V2.2','V2.3'))
d=html.fromstring(src.read_bytes().decode('utf8'))
get=d.get_element_by_id
text=lambda e:' '.join(e.text_content().split())
def el(tag, label='', **attrs):
    e=html.Element(tag,**attrs);e.text=label;return e
def steps(td,lines):
    td.clear()
    for i,s in enumerate(lines,1):
        td.append(el('div',f'{i}）{s}',**{'class':'reqstep'}))
def replace_text(e,s):
    for child in list(e):e.remove(child)
    e.text=s
def heading(n,s):
    return el('h'+str(min(6,n.count('.')+3)),n+' '+s,id='sec-'+n.replace('.','-'))
c=get('ch-4');old=list(c)
preserved5=text(get('ch-5'))
base_rows={text(r[0])[3:]:r for r in c.xpath('.//tr[td]') if re.fullmatch(r'FR-\d{3}[abc]?',text(r[0]))}
groups=[]
for ln in (here/'v23-fr.txt').read_text(encoding='utf8').splitlines():
    if ln.startswith('# '):groups.append((ln[2:],[]))
    elif ln.startswith('## '):groups[-1][1].append((ln[3:],[]))
    else:
        k,ss=ln.split(' ',1);groups[-1][1][-1][1].append((k,ss.split('|')))
assert set(base_rows)=={k for _,sub in groups for _,rs in sub for k,_ in rs}
# Hardware constraints for each function. Numbered steps refer to targets validated in chapter 5.
qualifiers=[
'先验证 PIR 在深睡时可唤醒主控、雷达能受控启动且能返回有效样本。缺失任何一项时，把受影响的判断标为未知，并向平台报告原因。无有效扫描不能判无人，也不能据此关灯。',
'小板原理图列有 OPT3001，SKU2 专用 BOM 尚待确认该小板实装。只有实装、完成标定并读到新鲜有效值的点位，才启用以下照度规则。数据缺失时照常报人员事件，界面显示照度不可用。',
'OPV 的 214 µW 是 200 lx 条件下的面板标称输出。净充电、供电源识别、USB 补能和电池接管门限，以实装 U8、电源测点及负载测试为准。实测前只下发可验证的运行档位。',
'设备作为低功耗叶节点接入。父节点的并发数、缓存和时隙由兼容机型的联调结果决定；配置下发后，界面以终端回读作为生效依据。',
'事件由有效采样、状态变化或配置结果触发。设备、父节点和云端分别记录各自的确认结果。逐事件默认值、锁定项和场景模板见第 4.2.3 节。',
'本地灯控依赖已绑定的目标组、已生效规则和当前可用的传感输入。空间状态为未知时暂停无人关灯；补报的历史动作只用于追溯。',
'自检项目以实装器件和开放诊断接口为准。没有硬件证据时输出“疑似”或“未支持”，供现场复核。']
supps=[range(56,59),range(47,52),range(10,18),range(22,26),range(27,30),range(41,44),range(34,37)]
notes={'102':'实测无人态雷达供电与漏电是否达到已签核的关断指标；同时验证 PIR 能唤醒主控。','206b':'逐项注入可观测条件并核对状态；无法区分的输入应返回未知。','501':'按硬件支持的测点逐项注入故障，记录可识别项目和未覆盖项目。','502':'按模组开放接口注入可重复的故障；仅验收已验证的诊断项。','112':'可诊断的 PIR 电气故障以 60 s 为告警目标；贴镜片按遮挡或长时间零触发另验。','113':'可识别的雷达故障以 60 s 为告警目标；单次未检出目标不得触发故障。','208':'以样机实测确认预留机制、末次上报所需电量和最低带载电压；隔离方式由硬件评审签核。','111':'以模组实装固件能输出的等级为测试前提，分类一致性目标 ≥85%。','216':'对每种可观测复位原因做故障注入；不可区分的原因上报未知。','504':'在确认通道可观测后验证遮挡与正常暗环境的区分，24 h 为候选发现时限。','509':'本版现场调试时限取 ≤10 min，结束后回读状态并验证恢复。'}
for e in old[2:59]:c.remove(e)
idx=2
def put(e):
    global idx
    c.insert(idx,e);idx+=1
h=heading('4.1','软件功能需求');h.tag='h3';put(h)
put(el('p','每条主需求列出触发条件、处理顺序和验收目标。研发按需求 ID 实现，测试按对应样机、运行模式和有效输入验证。'))
for gi,(g,subgroups) in enumerate(groups,1):
    num=f'4.1.{gi}'
    hh=heading(num,g);hh.tag='h4';put(hh);put(el('p',qualifiers[gi-1],**{'class':'boundary'}))
    for si,(sub,rows) in enumerate(subgroups,1):
        hh=heading(f'{num}.{si}',sub);hh.tag='h5';put(hh)
        w=el('div',**{'class':'tblwrap'});table=el('table');w.append(table)
        thead=deepcopy(old[54].xpath('.//thead')[0]);table.append(thead);body=el('tbody');table.append(body)
        for k,ss in rows:
            row=base_rows[k];steps(row[1],ss)
            if k in notes:replace_text(row[-1],notes[k])
            body.append(row)
        put(w)
    hh=heading(f'{num}.{len(subgroups)+1}','SKU2 实现条件与验收追踪');hh.tag='h5';put(hh)
    for j in supps[gi-1]:
        node=old[j]
        if node.tag=='h5':continue
        if j==56:node.text=node.text.replace('§4.1.1 的共用要求','§4.1.2')
        for r in node.xpath('.//tr[td]'):
            if not text(r[0]).startswith('FR-'):continue
            desc=r[1];s=desc.text_content().strip()
            if '30 min 自动退出' in s:s=s.replace('S-02 提出无操作 30 min 自动退出，阈值随功耗验证。','现场调试按 FR-509 的 10 min 上限退出。')
            parts=[v.strip() for v in re.findall(r'[^。]+。?',s) if v.strip()]
            if len(parts)>1:steps(desc,parts)
        put(node)
# Update the active version, leaving revision history intact.
d.xpath('//title')[0].text=d.xpath('//title')[0].text.replace('V2.2','V2.3')
d.xpath('//body')[0].set('data-filename',out.name)
for e in get('cover').iter('span'):
    if e.text:e.text=e.text.replace('V2.2','V2.3').replace('2026-11-18','2026-11-19')
for e in d.xpath('//footer|//strong[text()="V2.2"]'):
    e.text=e.text.replace('V2.2','V2.3')
v=d.xpath('//td[text()="V2.2"]')[0].getparent()
r=el('tr')
for s in ['2026-11-19','V2.3','功能需求评审稿','按功能点重组软件需求，列出触发、处理、硬件前提与验收条件。','第 4 章及全文导航；第 5 章沿用 V2.2。']:r.append(el('td',s))
v.addnext(r)
# Include every numbered heading and pre-existing named subsection. Anchor IDs stay stable after edits.
nav=get('nav');nav.clear();nav.set('id','nav')
for chapter in d.xpath('//section[contains(@class,"chapter")]'):
    for p in chapter.xpath('./p[strong]'):
        if len(p)==1 and text(p)==text(p[0]) and re.match(r'^\d+(?:\.\d+)+\s',text(p)):
            p.tag='h4'
    unit=el('div',**{'class':'navsection','data-section':chapter.get('id')});nav.append(unit)
    a=el('a',href='#'+chapter.get('id'));unit.append(a)
    for sp in chapter.find('h2'):a.append(deepcopy(sp))
    sub=el('div',**{'class':'subnav'});unit.append(sub)
    for h in chapter.xpath('.//h3|.//h4|.//h5|.//h6'):
        s=text(h);num=re.match(r'^(\d+(?:\.\d+)+)(?:\s|[、.]|$)',s)
        if not num and h.get('id') is None:continue
        if not h.get('id'):h.set('id','sec-'+num[1].replace('.','-'))
        h.set('data-outline','1');a=el('a',s,href='#'+h.get('id'));a.set('data-level',h.tag[1:]);sub.append(a)
script=d.xpath('//script')[-1];srcjs=script.text
srcjs=srcjs.replace('h3[id],h4[data-nav],h5[data-nav]','[data-outline]')
srcjs=srcjs.replace('a.textContent=h.textContent;sub.append(a);','a.textContent=h.textContent;a.dataset.level=h.tagName.slice(1);sub.append(a);')
srcjs=srcjs.replace('for(const a of all(".navsection.active .subnav a"))a.classList.toggle("current",sub && a.hash==="#"+sub.id);','for(const a of nav.querySelectorAll("a.current,.navsection.active .subnav a")){const selected=!!sub && a.hash==="#"+sub.id;a.classList.toggle("current",selected);if(selected)a.setAttribute("aria-current","location");else a.removeAttribute("aria-current");}')
srcjs=srcjs.replace('const clone=document.documentElement.cloneNode(true);','rebuildNav();visibleChapter="";updateNav();const clone=document.documentElement.cloneNode(true);')
script.text=srcjs
d.xpath('//style')[0].text+='''
@media screen and (min-width:761px){.shell{max-width:none;grid-template-columns:clamp(226px,21vw,312px) minmax(0,1fr);gap:clamp(14px,1.8vw,30px);padding-left:clamp(12px,2vw,32px);padding-right:clamp(12px,2vw,32px)}}
.subnav,.navsection.active .subnav{display:block}.subnav{margin:1px 0 9px 7px;padding-left:7px}.subnav a{padding:4px 5px}.subnav a[data-level="4"]{padding-left:14px}.subnav a[data-level="5"],.subnav a[data-level="6"]{padding-left:22px}.subnav a.current{background:#e4f1ed;border-radius:4px;font-weight:650}.boundary{background:#f1f6f4;padding:12px 15px;border-left:3px solid #4a8377}.reqstep+.reqstep{margin-top:.33em}.chapter [data-outline]{scroll-margin-top:85px}
'''
assert text(get('ch-5'))==preserved5
assert len(d.xpath('//*[@id]'))==len(set(d.xpath('//*[@id]/@id')))
assert all(d.xpath('//*[@id=$id]',id=a.get('href')[1:]) for a in d.xpath('//a[starts-with(@href,"#")]'))
orig=html.fromstring(src.read_bytes().decode('utf8'))
def ids(doc):return sorted(text(r[0]) for r in doc.xpath('//tr[td]') if text(r[0]).startswith('FR-'))
assert ids(orig)==ids(d)
out.write_bytes(b'<!doctype html>\n'+html.tostring(d,encoding='utf-8',method='html'))
print(out.resolve());print('canonical FR',len(base_rows),'TOC',len(nav.xpath('.//a')),'requirements',len(ids(d)))

