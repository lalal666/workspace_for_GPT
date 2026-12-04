from util import *
def diagram(name,desc,nodes,lines,w=860,h=275):
    marker='arr-'+name
    parts=[f'<figure class="flow"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{H(desc)}"><title>{H(desc)}</title><defs><marker id="{marker}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L9 5 L0 10 z" fill="#688a91"/></marker></defs>']
    for points,lab,x,y,style in lines:
        parts.append(f'<polyline points="{points}" fill="none" stroke="#688a91" stroke-width="1.7" marker-end="url(#{marker})" '+('stroke-dasharray="5 4"' if style else '')+'/>')
        if lab:parts.append(f'<text x="{x}" y="{y}" class="edgeLabel" text-anchor="middle" fill="#4c636b" font-size="12">{H(lab)}</text>')
    palette={'a':('#e9f6f2','#2f796b'),'b':('#eef3f9','#436784'),'c':('#fcf3df','#9e7628')}
    for x,y,ww,ss,small,color in nodes:
        fill,stroke=palette[color];parts.append(f'<rect x="{x}" y="{y}" width="{ww}" height="55" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/><text x="{x+ww/2}" y="{y+23}" text-anchor="middle" font-size="15" font-weight="650" fill="#153a42">{H(ss)}</text><text x="{x+ww/2}" y="{y+42}" text-anchor="middle" font-size="11.6" fill="#4e656b">{H(small)}</text>')
    return ''.join(parts)+'</svg><figcaption>'+H(desc)+'</figcaption></figure>'
def topo():
    ns=[(15,74,152,'SKU2 传感器','PIR · 24 GHz · 照度','a'),(245,8,156,'同组执行端','灯具 / 空调控制器','a'),(245,151,156,'常电父节点','缓存 · 短 ACK','b'),(463,151,155,'集中器 / 网关','汇聚 · 协议转换','b'),(678,151,156,'澜潮云平台','规则 · 事件 · 点位','b'),(678,8,156,'澜潮智联小程序','安装 · 近场调试','c')]
    es=[('167,90 201,90 201,36 243,36','本地直达',191,22,False),('167,114 198,114 198,180 243,180','BLE',200,157,False),('401,179 461,179','一级网络',430,168,False),('618,179 676,179','上云',648,169,False),('756,150 756,65','项目状态',789,111,False),('677,35 540,35 540,101 169,101','授权近场调试',483,91,True)]
    return diagram('topology','本地动作直接到同组执行端。父节点负责上行缓存和下行投递，小程序经授权可近场读回。',ns,es,h=222)
def energyfig():
    ns=[(14,8,153,'室内 OPV','214 µW @ 200 lx','a'),(14,89,153,'超级电容','20 F / 3.8 V','a'),(14,170,153,'备用一次电池','CR2450 · 3 V / 600 mAh','c'),(263,91,176,'能量管理','U8 · LS8J10021T','b'),(540,91,154,'DC/DC 稳压','U1 · SSP8099-33YT','b'),(539,4,155,'USB Type-C','5 V 外供 / 维护目标','c'),(734,91,111,'系统负载','SoC + 感知','a')]
    es=[('167,35 213,35 213,105 261,105','',0,0,0),('167,117 261,117','',0,0,0),('167,197 212,197 212,133 261,133','',0,0,0),('439,118 538,118','经运输开关',488,107,False),('694,118 732,118','',0,0,0),('617,60 617,89','',0,0,True),('540,30 365,30 365,65 197,65 197,97 169,97','补能支路待验证',363,54,True)]
    return diagram('supply','供能功能图。实线为供能关系，USB 虚线为待 TC-71／TC-74 验证的直供与超容补能路径。',ns,es,h=238)
def operations():
    a=diagram('occupancy','首次双鉴、静止维持与有效判离。雷达停测、证据过期均触发能力更新。',[(12,32,158,'无人态','PIR 值守，雷达静默','a'),(222,32,158,'临时进入 E101','触发后开雷达校验','c'),(430,32,158,'双鉴确认 E201','有效证据满足 W_verify','a'),(671,32,173,'保持 / 待判离','PIR 重置，静默到期复查','a'),(432,151,157,'撤销 E112','仅有有效否证时回滚','b'),(674,151,170,'判离 E105','连续有效空判 + 延时','b'),(62,151,155,'UNKNOWN','缺少证据，冻结无人动作','c')],[('170,58 220,58','PIR',195,48,False),('380,58 428,58','命中',406,48,False),('588,58 668,58','计时',629,48,False),('305,88 305,179 430,179','有效否证',363,169,False),('758,88 758,149','',0,0,False),('250,88 250,123 140,123 140,150','失效 / 超时',190,114,True)],h=222)
    b=diagram('protect','供电预测与保电交接。硬件欠压可抢占软件流程，恢复后以新样本重建占用状态。',[(13,12,169,'采能与负载预测','近 1 h / 24 h / 7 天','b'),(226,12,173,'预计完整服务 <12 h','核对有效数据与场景','c'),(442,12,169,'保电准备 E-45','通知父节点 + 限次 ACK','c'),(668,12,174,'场景同意暂停','本地替代规则已交接','b'),(669,133,174,'保电生效 E-46','停测时占用为 UNKNOWN','c'),(416,133,170,'恢复 E-47','能源回升 + 自检 + 新样本','a'),(32,133,188,'维持可信检测','调整扫描窗口 / 生成维护工单','a')],[('182,39 224,39','',0,0,False),('399,39 440,39','',0,0,False),('611,39 666,39','',0,0,False),('755,69 755,131','允许',780,104,False),('669,161 588,161','通过复核',628,150,False),('310,68 310,161 222,161','续航足或未授权暂停',315,104,True)],h=209)
    return a+b

