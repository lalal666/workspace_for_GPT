from synthesis import *
from evt import *
from visuals import *
def source_list():
    refs=[('SKU2 主稿','多合一存在传感器-SKU2-双鉴存在传感器-V2.1-02.md','libfile_c60ec72beb5c8191996fc86d4fc1cddb','九章顺序、SKU 专项需求、TC 和 D 编号、能源预测与运维。'),('功能与事件','澜潮_微能量双鉴存在传感器_产品需求文档_PRD_v2.0.html','libfile_6a66599fbeec8191bac69a986d785f78','功能及性能矩阵、第七章 54 条主事件、六套模板和回滚规则。'),('实装物料','LC-PIR01-BL-C3-2_matched.xlsx','libfile_3ef3576099a08191b929d76849d87048','工作表「PIR+24G传感器」。器件额定值、位号、成品与包材编码。'),('线协议','LC物模型定义总表V4.68(1).xlsx','libfile_dac11421a3288191bec5a2c014dff7ce','「多合一传感器」「物模型事件上报」「事件上报」「类型」「变更说明」。')]
    return tbl(['依据','受控来源','本版使用范围'],[[a,'<a href="'+libr(id)+'">'+H(n)+'</a>',t] for a,n,id,t in refs])
def conflict():
    return tbl(['评审项','本版执行口径','签核 / 证据'],[
      ['备电、储能与采光','CR2450 3 V／600 mAh，20 F／3.8 V，OPV 标称 214 µW @ 200 lx。以受载电压窗口、漏电和转换效率推算可用能量。','BOM R4／21／46；D-07、TC-67／74'],
      ['照度与防拆','照度是 SKU2 必需能力，分表缺独立照度件，四项用途待装配和标定。防拆能力缺实装依据，E407 保留并按能力开放。','D-01／09；TC-11～13、TC-64'],
      ['进入和离开','快开模板的 E101 是临时进入；E201 记录双鉴确认；E105 需要有效空判和离开延时。确认后开灯模板仍可选。','FR-103～108、FR-SKU2-03；TC-73／75'],
      ['心跳与聚合','事件主表 H 档随 300–1800 s 心跳。MD 的 2 h 为低功耗保活候选，需另定工作配置；1/5 min 可作端内统计窗，CL 的 A 档最快 15 min。','D-02／05；实现返回实际值及版本'],
      ['配置生效与审计','事务成功或拒绝均应回执并可读回。E504 是成功审计事件，默认 P2 / A / 1 h / 可禁用；E505 为不可禁用的实时拒绝事件。','§4.2.2、§4.2.3；TC-44／70'],
      ['部署数量与用时','同区连续批量作业以 >400 点位／人日为目标；单点从开箱到入网的平均 ≤8 min 另计。分别记录批量节拍、异常返工和端到端工时。','D-02／13；FAE、TE'],
      ['外壳与使用边界','IP30 是设计目标，IP20 作为基础验证项。操作、运输、长期储存按整机与器件许可条件签核；披露经试验覆盖的工况。','D-09／12；TC-38～42／64／65'],
      ['三种电流口径','雷达 BOM 的 31 µA、峰值 82 mA @3.3 V、扫描窗 ≤150 µA 目标按各自工况记录。整机、模组和瞬态应分别测量。','D-07／15；TC-20／23／69／74']])
def model_summary():
    t=section(6).xpath('.//table')[1];fieldkeys=[v for r in t.xpath('.//tbody/tr') if len(r.xpath('./td'))==5 for v in val(r[0]).split(' / ')]
    return tbl(['对象','接口依据','实现与评审范围'],[
      ['协议属性','V4.68 的 SIID / CIID、类型、GET / PUT、单位和枚举','下表逐行列出适用项；按 SKU 能力和协议版本开放。'],
      ['业务属性','HTML 逐项属性表及 SKU2 补充','HTML 汇总写 40 项。按其明细拆开复合字段为 '+str(len(fieldkeys))+' 个具名字段；按下面的逐行权限评审。模型发布清单由 D-03 冻结。'],
      ['业务事件','§4.2.3 六类 54 条主事件','表内 24 条不可禁用，30 条可禁用；SKU2 增补语义单列。E 编号为业务标识。'],
      ['业务服务','HTML 的 11 项服务及 MD 补充','校准、能源、融合、运维和配置服务需要权限、输入输出及错误码；新增线编码由 D-03 登记。']])
def wireextra():
    return note('同号字段按服务和版本解码','8235/6204 为融合阶段 GET 枚举，8389/6513 为工装读取的实时 PIR。8235/6205 用 mV，代理快照 battery 以 0.1 V 为单位。8236/6202 用秒，不能直接承载 wWake 的毫秒值。')+note('SKU 裁剪','V4.68 的温度、湿度、温湿历史、温变阈值与 8402 红外服务归相关 SKU；SKU2 复用既有代理时按规定填入无效标记。8009/6104 在该表仅有编号，预留待定义。')
def md_event_notes():
    z=res(mdpart(398));selected=[]
    for e in z:
        if e.tag=='p':
            s=val(e)
            if s.startswith(('人体存在的发生时间','各级告警','低电候选','E-34～','E-11 依赖','USB维护事件映射','E-03、E-04')):
                selected.append(html.tostring(e,encoding='unicode'))
        if e.tag=='table' and '定义依据' in val(e.xpath('.//tr')[0]):
            selected.append(html.tostring(e,encoding='unicode'))
    return ''.join(selected)
def rankedmd(i):
    s=mdpart(i)
    if i==9:
        z=res(s)
        for r in z.xpath('.//tr[td]'):
            cs=r.xpath('./td')
            if val(cs[0])=='PXX':txt(cs[1],'第 XX 百分位数。例如 P95 时延为 95% 样本不超过的时延值。')
            if val(cs[0])=='父节点':txt(cs[1],'承担子节点暂存、确认和投递的兼容常电节点。可承载机型与容量按 D-02 验证。')
        s=content(z)
    s=s.replace('正常2h心跳','低功耗候选配置的 2 h 保活').replace('正常心跳采用 2 h 作为待联调基线','低功耗保活 2 h 作为独立候选配置；标准 H 档 300–1800 s').replace('空闲满2h独立发心跳','低功耗候选保活为 2 h，独立于 PIR 唤醒').replace('正常心跳E-15','候选保活E-15').replace('空闲达到2h','低功耗保活候选2h')
    s=s.replace('E-01～E-36，扩展E-37～E-47','原有业务编号与 E-37～E-47 的扩展；三通道主矩阵见 §4.2.3').replace('§4.2已有原有','§4.2 保留原有')
    s=s.replace('旧S-04在L3直接关闭雷达的建议，本版被“优先收紧窗口、＜12h才进入保电决策”的新要求取代','L3 首先调整通信和雷达窗口；受控暂停须通过＜12 h 保电准入')
    s=s.replace('项目 MRD、最新 BLE 协议、结构及原理图和测试报告','项目 MRD、签核的 BLE 协议、量产结构及原理图和测试报告')
    s=s.replace('原表待补','待补').replace('NULL（原文待补）','待确认').replace('剩余正常续航＜12h才进入保电决策','预计完整检测剩余续航＜12 h 且场景允许时进入保电决策')
    return s
def keyhw():
    return sub('电源路径与供电验证')+energyfig()+tbl(['路径','需求','实装验证'],[
    ['微光主供电','OPV 经管理电路向储能补给；超容承担主供电，备用电池按带载条件切入。','记录 U8、J1、U1 的输入/输出、开关位置、切换回差及雷达脉冲压降。'],
    ['USB 补超容','维护或产线可给 20 F 超容补能。输入限流目标 ≤300 mA。','同时记录 VBUS、超容和一次电池支流；确认充电路径、反向隔离和边充边检。'],
    ['USB 持续外供','5 V 作为弱光点位的外供方案。运输档旁路与工装写入是待验证设计。','TC-71/74 分别测 ON/OFF、插拔、充满/未满拔出；写入功能按实际工装端口签核。']])+adjusted(3,{3,4,5})+sub('接口与结构设计目标')+tbl(['对象','验证目标及边界'],[
    ['电源管理与替代','早期方案提出 MPPT 冷启动 <300 mV、低静态电流和二供。SKU2 以 LS8J10021T（VIN≥2 V，OVP 3.58 V、UV 2.6 V）实装为基线；低压冷启动能力以供应商资料和波形决定。'],
    ['Type-C 与开关','接头插拔 ≥500 次、开关 ≥5000 次为目标。开关接触电阻初始 ≤100 mΩ、老化后 ≤300 mΩ 为验证输入。J1 的双档不能直接推导出四个独立编码。'],
    ['结构、光学与安装','透镜标称 120°。有效保持角 ≥150° 为探测测试目标。整机外廓曾有 Φ62 × 26 mm 与 Φ90 × 32 mm 方案；现板 45.5 × 72.2 mm，等最终结构图签核。质量 ≤100 g 为设计参考。'],
    ['BLE、雷达及照度','2.4 GHz BLE；24 GHz 雷达。24.0–24.25 GHz 为候选验证窗口，天线、频谱、角度、光照窗与量程以整机测试为准。']])
def powerbudget():
    return sub('三态功耗与部署剖面')+tbl(['状态或场景','需实测的负载','旧 HTML 消耗目标 / 新基线核算'],[
    ['无人','PIR 持续值守，雷达静默，SoC 休眠、照度采样和保活。','整机 ≤11 µA 目标。BOM PIR 4.3 µA @3.3 V；E1 漏电按电压、温区与老化积分。'],
    ['有人活跃','首次校验后每次有效 PIR 重置保持计时器。','整机 ≤12 µA 目标；有新动作、BLE 和初次校验分别计费。'],
    ['有人静止','T_radar_delay 到期后扫一次；积分上电、首个有效样本至关断。','目标 ≤17 µA；2 s / 60 s = 3.33% 为占空示例，USB 2 s / 15 s = 13.33%。'],
    ['办公 / 会议 / 走廊 / 地库','旧模型假设分别约 288 / 190 / 110 / 330 µAh/日。按实测计入静坐与事件负载。','长期低光优先核对外供条件；逐点比较采能与负载，单个照度值无法给出平衡光照或五年结论。'],
    ['暗储与仓储','仅超容无光时长按 E可用 ÷ P负载，运输态按 ΔV = I漏 × t / C。','20 F、3.5→2.6 V、10 µA @3.3 V 理想 19.3 天。180 天压降 <1 V 要求总平均漏电 <1.29 µA。出厂预充、库龄、补能阈值需实测后冻结。'],
    ['一次电池和 USB','分别量测电池支出和 USB 补能后的完整检测时长。','600 mAh × 3 V = 1.8 Wh 标称。折算时显式列出温度/脉冲折减和转换效率。']])+sub('能量档与检测保电')+note('两道门槛','L1–L5 调节任务节奏。预测完整检测剩余正常续航＜12 h 且场景允许时才进入软件保电决策；硬件欠压自保护可以抢占。')+content(external(9,{4})).split('<div class="callout')[0].replace('（电池已切入）','（实际供电源单独测量）')+note('判离上限','若低电档 N_leave=6、延迟 300 s，判离可能约 30 min。灯具的最大点亮时间可作为独立策略交由项目签核；对 UNKNOWN 状态禁止使用无人自动关灯规则。')
def getbody(i):
    s=rankedmd(i)
    if i==9:return s+box('融合、能量与通信用语',adjusted(15,{2}))
    if i==28:
        z=res(s);tb=z.xpath('.//tbody')[0];row=etree.SubElement(tb,'tr')
        for q in ('2026-11-18','V2.2','合并评审稿','保留九章，BOM 校订实装，V4.68 逐字段复用；功能、非功能及事件以 HTML 的矩阵为主。','SKU2、54 条主事件、协议适配、能量预测与验证。'):etree.SubElement(row,'td').text=q
        return content(z)
    if i==36:return s.replace('V2.1-02','V2.2')
    if i==42:return source_list()+sub('本轮参数与差异处理')+conflict()+'<p>MRD、PPR 的正式版本与签核记录待产品负责人补充。</p>'
    if i==76:return s+adjusted(1,{1,2,3})
    if i==96:return s+note('出厂身份','SKU2 BOM 的成品编码为 2439030101000226。机身码、产线写入值、设备实际上报的 6 字节出厂通信地址逐项核验，并独立保存型号与硬件版。')
    if i==104:return s+adjusted(2,{1})
    if i==126:
        z=res(s);pre=z.xpath('.//pre')[0];d=html.fragment_fromstring(box('拓扑图可编辑源文',html.tostring(pre,encoding='unicode')));pre.getparent().replace(pre,d)
        return topo()+content(z)+adjusted(4)
    if i==153:return s+adjusted(2,{2})+sub('安装、扫码与点位验收')+note('现场执行','FAE 开箱检查、设备通电，用微信「澜潮智联」扫码安装，核对机身 MAC、设备名称、所属项目、设备类型、设备型号及位置。项目、类型与型号取授权下拉选项。装好后验证 PIR 首触发、雷达静坐保持、安装点照度、同组执行端和云端记录。')+adjusted(11)
    if i==167:return note('需求与验证','主表按 ID、需求描述、优先级、验收标准列项。带小数点或 FR-ENERGY、FR-SKU2 的条目追踪专项条件、责任与 TC；实现与放行以适用 SKU 的实测证据为准。')
    if i in (171,213,257,281,301,323):
        g={171:3,213:4,257:6,281:5,301:2,323:1}[i]
        return adjusted(5,{g})+sub('SKU2 实现条件与验收追踪')+s
    if i==349:return model_summary()+sub('V4.68 协议字段 · 多合一传感器')+wiretable()+wireextra()+sub('业务属性 · 复用与待登记项')+propmodel()+sub('业务服务 · 接口与权限')+services()+sub('生产、消费与事件封装')+note('统计窗口与报送档位','M0–M5 表示内部统计、按需读取及抑制语义。CL 仅用 §4.2.3 的 I / A / H / L；M1 的 1/5 min 可用于内部统计，A 档最短 15 min。D/A 表示直接／汇聚报文格式。')+s
    if i==380:return note('配置成功有两条证据','设备在当前请求上返回成功、拒绝或失败，带请求 ID、配置版本和实际执行值。随后 E504 或 E505 按主表策略形成审计事件。关闭可选的 E504 云端审计仍需完成事务回执。')+s
    if i==398:return event_system()+sub('4.2.3.12　SKU2 旧编号、补充事件与载荷映射')+note('如何读此表','E-xx 保留 MD 的条件、字段和测试来源。已有同义事件使用 E101–E606 主表默认值；仅有相关性的事件按触发阶段分别处理。下表“关 / ACK / I”等依次为本地广播、父节点上行、云端方式。新增行是登记候选。')+eventsupp()+box('各类载荷的来源与适用条件',md_event_notes())
    if i==545:return ''
    if i==547:return sub('SKU2 专用 BOM · 关键物料')+boms()+sub('整机装配与工程样机')+s+keyhw()
    if i==568:return sub('性能指标与验收方法')+note('填表口径','目标值用于本轮评审。验收报告须记录样机版本、供电状态、安装姿态、负载、样本数和实测值。器件额定值见 §5.1。')+adjusted(8)+sub('可靠性、供电与隐私要求')+adjusted(12)+sub('SKU2 非功能需求与测试索引')+s
    if i==630:return '<p>主测范围与扩展工况见 §5.2 可靠性表。以 −10、25、+45 ℃ 测运行与恢复，必要时评估 +55 ℃ 扩展目标。存储、运输及湿度按物料边界、是否通电、驻留时间和样本数签核；复核点位 TC-38、TC-41。</p>'
    if i==638:return s.replace('沿用 <strong>IP20 候选目标</strong>','以 <strong>IP30 为设计目标，IP20 为基础验证项</strong>')
    if i==644:return adjusted(13)+sub('SKU2 验收用例与证据')+s
    if i==720:return note('计划采用相对周','T0 为项目批准的启动日，评审时补入实际日期及责任人。')+adjusted(14,{1})+s
    if i==730:return adjusted(14,{2,3})+sub('SKU2 待决事项、责任与关闭证据')+s
    if i==752:return sub('SKU2 当前包装物料')+packing()+s
    if i==771:
        ss=adjusted(15,{1}).replace('可读写属性仅 tRadarDelay、daylightMode、wWake','权限逐字段对照 V4.68；应用扩展以 D-03 登记与角色授权为准。').replace('40 项属性','具名属性及 SKU2 扩展').replace('§4.2.3 7.6','§4.2.3.6').replace('与 7.5','与 §4.2.3.5')
        return s+sub('协议交付要求')+ss
    if i==812:return s+sub('雷达延迟确认、门控时序与残余风险')+adjusted(10)
    if i==830:return s+powerbudget()
    if i==887:
        z=res(s);pre=z.xpath('.//pre')[0];last=z.xpath('./p')[-1]
        return operations()+box('完整流程图可编辑源文（Mermaid）',html.tostring(pre,encoding='unicode'))+html.tostring(last,encoding='unicode')
    return s

