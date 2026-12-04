from build import *
from supplements import trace, legacyopts, walked
from pathlib import Path
import itertools
OUTNAME='澜潮_SKU2_双鉴存在传感器_PRD_V2.2.html'
path=base.parent/'多合一'/'out'/OUTNAME
def shell():
    return '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SKU2 双鉴存在传感器 · 产品需求文档 V2.2</title><meta name="description" content="澜潮 SKU2 双鉴存在传感器产品需求文档。硬件、感知、事件、物模型与验收。">
<style>'''+(base/'design.css').read_text(encoding='utf8')+'''</style></head><body data-filename="'''+OUTNAME+'''"><header class="top"><div class="brand"><button id="menuBtn" type="button" aria-controls="sidebar" aria-expanded="false">目录</button>澜潮科技<small>产品研发文档</small></div><div class="tools"><span class="status" id="status" role="status">阅读模式</span><button type="button" id="rowBtn" hidden disabled>在下方增行</button><button type="button" id="printBtn">打印</button><button type="button" id="editBtn" aria-pressed="false">编辑正文</button><button type="button" id="saveBtn" class="save">保存 HTML</button></div></header>
<div class="edithelp">可直接修改标题、段落和表格。选中表格单元可在下方增行，点击图中文字可改标签。按 Ctrl+S 或「保存 HTML」导出修改后的完整文件。</div>
<div class="shell"><aside class="sidebar" id="sidebar" aria-label="文档目录"><div class="navtitle">文档目录</div><nav id="nav"></nav><div class="navshort"><a href="#sec-4-2-1">V4.68 协议字段</a><a href="#matrix54">54 条事件主矩阵</a><a href="#sec-6-1">测试与验收</a></div></aside><main class="main"><header class="hero editroot" id="cover"><div class="metaLine"><span class="pill">SKU 2</span><span>PRD V2.2</span><span>2026-11-18</span><span class="pill review">待评审</span></div><h1>双鉴存在传感器<small>产品需求文档</small></h1><p class="lede">PIR 发现人员进入，24 GHz 雷达复核人员是否仍在。安装点照度用于估算微光补能，并给灯具提供联动依据。</p><div class="facts"><div><span>备用一次电池</span><strong>CR2450 · 3 V / 600 mAh</strong></div><div><span>主储能</span><strong>超级电容 · 20 F / 3.8 V</strong></div><div><span>室内光伏标称输出</span><strong>214 µW @ 200 lx</strong></div></div><div class="productline"><span>型号　LC-S-MTS03-PR24-11-001</span><span>市场　中国大陆 · 中国香港</span><span>照度小板装配待核实</span></div></header>'''
titles={124:'使用场景与业务逻辑',50:'现场痛点',58:'产品定位',62:'用户价值',70:'产品定义',76:'产品基线与适用范围',398:'4.2.3 事件定义与上报配置体系（逐事件定义与配置表）',830:'9.4 20 F 超容与 600 mAh 纽扣电池的工程预算及五年预测',887:'9.5 双鉴、能源及生态协同流程图'}
def tidyfragment(s):
    if not s:return ''
    z=res(s)
    for t in list(z.xpath('.//table')):
        if t.getparent().get('class')=='tblwrap':continue
        w=html.Element('div',attrib={'class':'tblwrap'});t.getparent().replace(t,w);w.append(t)
    for t in z.xpath('.//table'):
        hr=t.xpath('.//tr')[0];hdr=[val(c) for c in hr]
        if hdr and '验收 ID'==hdr[0]:t.set('class','tcgrid')
        for th in t.xpath('.//th'):
            th.set('scope','col')
            if 'style' in th.attrib:del th.attrib['style']
        for td in t.xpath('.//td[@style]'):
            del td.attrib['style']
    for tag in z.xpath('.//a[@href]'):
        url=tag.get('href')
        if url.startswith('https:') or url.startswith('http:'):tag.set('target','_blank');tag.set('rel','noopener noreferrer')
    for e in z.xpath('.//h5'):
        if val(e).startswith('4.2.3.6'):e.set('id','matrix54');e.set('data-nav','1')
    for row in z.xpath('.//tr[td]'):
        first=val(row[0])
        if re.fullmatch(r'TC-\d{2}|D-\d{2}|R\d+',first) or re.fullmatch(r'FR-\d{3}[abc]?',first):
            row.set('id','row-'+first)
    for k in z.xpath('.//style|.//script'):k.getparent().remove(k)
    return content(z)
def emit():
    chunks=[shell()];heads=[(i+1,l) for i,l in enumerate(md) if re.match(r'^#{1,5}\s+',l)]
    opened=False
    for i,l in heads:
        if i==1:continue
        k,title=l.split(' ',1);d=len(k);title=titles.get(i,title).rstrip('： ')
        if d==2:
            if opened:chunks.append('</section>')
            n=re.match(r'^(\d+)',l[3:])[1];name=re.sub(r'^\d+\.\s*','',title)
            chunks.append(f'<section class="chapter editroot" id="ch-{n}"><h2><span class="chapnum">{int(n):02d}</span><span>{H(name)}</span></h2>');opened=True
        else:
            num=re.match(r'^(\d+(?:\.\d+)+)\s+',title)
            aid='sec-'+num[1].replace('.','-') if num else 'part-'+str(i)
            dx=' data-nav="1"' if i in (349,398,494,169,323) else ''
            chunks.append(f'<h{d} id="{aid}"{dx}>{H(title)}</h{d}>')
        body=getbody(i)
        if i==153:body+=sub('会议室案例：快开、双鉴确认与判离')+walked()
        if i==398:body+=box('MD 各事件的独立配置、统计窗口与报文格式（对照）',legacyopts())
        if i==771:
            inherited=[('S-04','低功耗传感器节点 · 产品研发目标与确认清单 v1.2','libfile_be365a5081cc8191987c922f92afee92'),('S-07','澜潮物联网云平台网关通信协议 V1.5','libfile_05a9ceace75c81918729881d22eeb836'),('硬件附件','LC-PIR01-BL-C3 主板原理图','libfile_d8c7d534bfd08191a1d75ec5e5b33be3'),('硬件附件','top 小板 A1','libfile_8c3e110d2af08191aeafd70251bbb51c')]
            body+=sub('源稿引用的项目附件')+tbl(['索引','文件'],[[k,'<a href="'+libr(x)+'">'+n+'</a>'] for k,n,x in inherited])+box('参考 HTML 十五章在本版的位置',trace())
        chunks.append(tidyfragment(body))
    chunks.append('</section><footer class="end">澜潮科技　·　SKU2 双鉴存在传感器　·　产品需求文档 V2.2</footer></main></div><script>'+(base/'editor.js').read_text(encoding='utf8')+'</script></body></html>')
    result=''.join(chunks)
    page=html.fromstring(result)
    ids={}
    for node in page.xpath('//*[@id]'):
        id=node.get('id')
        if id in ids and id.startswith('row-'):del node.attrib['id']
        else:ids[id]=1
    # Include a static chapter index for viewers that do not execute scripts.
    nav=page.get_element_by_id('nav')
    for sec in page.xpath('//section[contains(@class,"chapter")]'):
        unit=etree.SubElement(nav,'div',attrib={'class':'navsection','data-section':sec.get('id')})
        a=etree.SubElement(unit,'a',href='#'+sec.get('id'))
        for child in sec.xpath('./h2/span'): etree.SubElement(a,'span').text=val(child)
    path.write_text('<!doctype html>\n'+html.tostring(page,encoding='unicode',method='html'),encoding='utf-8')
    print(path)
if __name__=='__main__':emit()

