from inspect_sources import *
from html import escape as H
from copy import deepcopy
from lxml import etree
import math
from functools import lru_cache
M=json.loads((base/'mdhtml.json').read_text(encoding='utf8'))
B=json.loads((base/'book3.json').read_text(encoding='utf8'))
W=json.loads((base/'book2.json').read_text(encoding='utf8'))
def res(s):return html.fragment_fromstring(s or '<i></i>',create_parent='div')
def content(e):return (H(e.text) if e.text else '')+''.join(html.tostring(c,encoding='unicode',method='html') for c in e)
def val(e):return norm(e.text_content())
def txt(e,s):
    for c in list(e):e.remove(c)
    e.text=s
def tbl(headers,rows,cls=''):
    return '<div class="tblwrap"><table class="'+cls+'"><thead><tr>'+''.join('<th>'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in vs)+'</tr>' for vs in rows)+'</tbody></table></div>'
def note(title,s,kind=''):
    return '<aside class="note '+kind+'"><b>'+title+'</b><div>'+s+'</div></aside>'
def sub(s):return '<h5 class="minor">'+s+'</h5>'
def box(s,child):return '<details class="refdetail"><summary>'+s+'</summary>'+child+'</details>'
def cols(z):return {int(k):v for x in z for k,v in [x.split(':',1)]}
def tablecells(htmlstr):
    return [r.xpath('./td') for r in res(htmlstr).xpath('.//tbody/tr') if r.xpath('./td')]
def section(n):return tree.xpath('//*[@id="s%d"]/..'%n)[0]
def textreplace(root,trans):
    for k in root.iter():
        if not isinstance(k.tag,str):continue
        for a in ['text','tail']:
            s=getattr(k,a)
            if s:
                for old,new in trans:s=s.replace(old,new)
                setattr(k,a,s)
def external(n,groups=None,old='',new='',level=5):
    sec=section(n); out=html.Element('div'); idx=0
    for e in sec:
        if not isinstance(e.tag,str) or e.tag=='h2': continue
        if e.tag=='h3':idx+=1
        if groups is not None and idx not in groups:continue
        z=deepcopy(e)
        if z.tag=='h3':
            z.tag='h'+str(level); tt=val(z); num=re.match(r'^([\d.]+)\s+(.*)$',tt)
            if num:
                text=num[2].replace('（最终版）','').replace('已定型，能力边界如下','模组验收目标').replace('（Markdown／Mermaid）','')
                if n==7: text=f'{new}.{idx}　'+text
                txt(z,text)
            z.set('class','minor')
        elif z.tag=='h4':
            z.tag='h6';txt(z,re.sub(r'^\d+(?:\.\d+)+\s*','',val(z)))
        out.append(z)
    return out
def frmd(z):
    for t in z.xpath('.//table'):
        th=t.xpath('./thead/tr/th')
        if not th or val(th[0])!='需求 ID':continue
        headers=[val(c) for c in th];pidx=next((i for i,x in enumerate(headers) if '优先级' in x),None)
        rt=t.xpath('./thead/tr')[0];txt(rt,'')
        for s in ['ID','需求描述','优先级','验收标准及证据']:etree.SubElement(rt,'th').text=s
        for row in t.xpath('./tbody/tr'):
            cells=row.xpath('./td')
            orig=val(cells[0]);m=re.match(r'^(.*?)(?:\s+)([^\s].*)$',orig)
            id_,name=(m[1],m[2]) if m else (orig,'')
            desc=deepcopy(cells[pidx+1 if pidx is not None else 1]);crit=deepcopy(cells[-1])
            label=etree.Element('strong');label.text=name;label.tail='　'+(desc.text or '');desc.text=None;desc.insert(0,label)
            pri=deepcopy(cells[pidx]) if pidx is not None else etree.Element('td')
            if pidx is None:pri.text='P0' if ('FR-ENERGY' in id_ or 'FR-SKU2' in id_ or 'P0' in val(z).split('需求 ID')[0]) else '待评审'
            txt(row,'');etree.SubElement(row,'td').text=id_;row.append(desc);row.append(pri);row.append(crit)
        t.set('class','frtable')
def mdpart(i):
    z=res(M.get(str(i),''));frmd(z)
    return content(z)
def cod(x):return '<code>'+H(x)+'</code>'
def libr(id):return 'https://chatgpt.com/library?file_id='+id+'&amp;account_id=personal'
def boms():
    keys={2:('成品','SKU2 分表的成品编码。与市场型号及铭牌分别核对。'),3:('电池座','与 CR2450 组合验证换电和振动接触。'),4:('一次电池','标称电压与容量用于预算。USB 或 OPV 只允许给可充储能支路补能。'),21:('主储能','3.8 V 是器件额定值；72 h／1 µA 是物料表条件。整机可用能量按工作电压窗口计算。'),22:('BLE 主控','核对深睡 GPIO 唤醒、实际可用 Flash 与 OTA 分区。'),28:('24 GHz 雷达','31 µA 的测试模式待查。获取首帧时间和完整扫描电荷；82 mA 用于瞬态供电校核。'),37:('电源变换','实装 3.3 V 供电输出按带载、低温及瞬态验证。'),38:('PIR','4.3 µA @ 3.3 V。持续值守及 SoC 独立唤醒见 TC-66。'),39:('菲涅尔透镜','120° 为透镜标称视场。整机有效触发角与雷达维持角分别验证。'),40:('采能管理','BOM 标注 OVP 3.58 V、UV 2.6 V。整机切换点、恢复回差与反灌隔离见 TC-74。'),41:('USB 接口','6P 母座证明接口装配；充电、直供与工装通信分别验证。'),45:('运输开关','双刀双掷、两档。开关哪一极切换哪条电源支路由图纸和实测确定。'),46:('OPV 采能','200 lx 单点数据；依安装的光谱、方向及有效光时验证。'),47:('背胶铁片','φ30 mm、厚 0.5 mm 为铁片尺寸，胶层另按工艺确认。'),48:('安装磁柱','与 M4 连接和支架一起验收。'),49:('Type-C 保护塞','工作状态防护等级必须由整机试验确认。'),50:('可调支架','样机为背胶圆盘；吸顶固定需单独完成承载验证。'),51:('面壳','白色 ABS；物料的 V0 标注与整机防火验证分别归档。'),52:('底壳','M4 铜螺母，供固定和拆装验证。'),53:('铭牌镜片','0.5 mm PC 丝印；核验透光、扫描和识别。'),59:('主 PCB','4.55 × 7.22 cm 是 PCB 外形；整机外廓由结构确认。')}
    data=B['PIR+24G传感器'];rows=[]
    for i,z in data:
        if i not in keys:continue
        d=cols(z);k,n=keys[i];rows.append([H(k),cod(d[1]),H(d[2]),H(d.get(3,'—')),str(d.get(5,'—')),H(n),str(i)])
    return tbl(['项目','物料编码','BOM 规格原文','位号','数量','产品口径与验证','BOM 行'],rows,'bomtable')
def packing():
    return tbl(['物料','BOM 说明','物料编码','数量','分表行'],[[s,H(cols(z)[2]),cod(cols(z)[1]),cols(z)[5],str(i)] for (i,z),s in zip([(i,z) for i,z in B['PIR+24G传感器'] if 54<=i<=58],['内包装盒','EPE 袋','CPE 袋','包装贴纸','合格证'])])
def wiretable():
    rows=[];sr=''
    for ix,v in W['多合一传感器']:
        d=cols(v)
        if 1 in d:
            sr=d[1].upper().replace('0X','0x')
            if ix==75:sr='0x8389'
            continue
        if not d.get(4) or not d.get(3) or sr=='0x8402' or ix in [23,24,30,31,37]:continue
        scope='设备与固件'
        if ix in [4,10,38,76,77]:scope='工装 / 授权维护'
        elif ix==29 or ix==40:scope='配套 App；按支持版本'
        elif ix==22 or ix==36:scope='照度装配与标定后开放'
        elif ix in [44,45]:scope='雷达模组；按机型解析'
        elif ix==25:scope='融合阶段状态；有效性另传'
        elif ix==26:scope='mV；测量节点须联调确认'
        elif ix==33:scope='旧掩码 6 的含义为雷达 + PIR；新增照度能力须登记'
        elif ix in [39,41]:scope='授权网络配置'
        s='；'.join([d[k] for k in (7,8) if d.get(k)])
        rows.append([cod(sr+' / '+d[3]),H(d[4]),cod(d[5]),cod(d[6]),H(s or '原表未给取值范围'),H(scope),str(ix)])
    return tbl(['SIID / CIID','名称（V4.68）','类型','权限','单位、范围、默认或说明','SKU2 使用条件','行'],rows,'wiretable')
def propmodel():
    raw=section(6).xpath('.//table')[1];rows=[];group=''
    related={'presenceState':'8235/6204（融合 0/1）＋6207（雷达 0/1）。多态与有效性另登记。','tRadarDelay':'扩展；与 8237/6209 的 PIR 复查及 8236/6202 的唤醒分别配置。','tScan':'雷达标定读值；8388/6630 结构需协议确认。','wVerify':'新增融合参数；PIR 脉冲窗沿用 8237/6208。','pirSens':'8237/6205 为 1–254 的 PIR 触发阈值；应用档位须映射校准。','powerSource':'8235/6206 已定义超容、电池和 USB。充电进行中另需可观测信号。','soc':'8235/6205 是 mV 读值。SOC、超容专用电压及采能功率需单独登记。','vbat':'复用电压前确认 8235/6205 的测点；寿命和切入态另登记。','lux':'8235/6201 GET，uint16，lx；历史 8235/620A。日均值及统计口径另登记。','daylightMode':'8236/620B 是单个照度阈值；门控模式和独立阈值需配置扩展。','wWake':'8236/6202 是秒级唤醒配置，毫秒窗口须另登记。','reportCycle':'父节点旧服务 7002/7003/7005/7007 按原语义；新事件逐项配置见本章。','factoryId':'8203/6103 是设备类型。产线身份单独登记并校验。'}
    for row in raw.xpath('.//tbody/tr'):
        x=row.xpath('./td')
        if len(x)==1:group=val(x[0]);continue
        name,typ,perm,tempo,expl=[val(c) for c in x]
        first=name.split(' / ')[0];ex=related.get(first,'应用层扩展；D-03 登记接口与版本。')
        if first=='presenceState':expl='业务展示可含无人、疑似有人、有人、微动；另表达待判离、未知与能力降级。保留原字段 0/1 的线编码。'
        if first=='capUv':expl='预警和保护状态；比较点由 D-07 实测冻结，U8 物料 UV 标注为 2.6 V。'
        if first=='whitelistState' or first=='locCode':ex='位置由授权安装角色提交；白名单结论由校验方产生。D-03 分别定义权限。'
        rows.append([group,cod(name),H(typ),perm,tempo,H(expl),H(ex)])
    return tbl(['业务分组','属性','建议类型','应用读写','更新时机','业务语义','V4.68 对应或登记状态'],rows,'propertytable')
def services():
    raw=section(6).xpath('.//table')[2];rows=[]
    for r in raw.xpath('.//tbody/tr'):
        c=[val(t) for t in r];rows.append([cod(c[0]),c[1],H(c[2]),'业务服务草案；协议层由 D-03 登记'])
    return tbl(['服务','优先级','入参 / 出参与回读','接口状态'],rows)

