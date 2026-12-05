# -*- coding: utf-8 -*-
"""Generic mermaid -> draw.io mxGraphModel converter with layered layout.

Supports: flowchart/graph (nodes, chains, labels, subgraphs, classDef/class),
stateDiagram-v2 (state aliases, [*] start/end), sequenceDiagram (participants,
messages, Note over).
"""
import re, math

FONT = 13
HGAP = 74
VGAP = 74
CJK = 0x2E80


def esc(s):
    s = s.replace("<br/>", "\n").replace("<br>", "\n")
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    return s.replace("\n", "&lt;br&gt;")


def twidth(text, fs=FONT):
    w = 0.0
    for ch in text:
        w += fs * 1.02 if ord(ch) > CJK else fs * 0.58
    return w


def measure(label, fs=FONT):
    lines = label.replace("<br/>", "\n").replace("<br>", "\n").split("\n")
    w = max(twidth(l, fs) for l in lines)
    return w, 22 + len(lines) * (fs + 6)


class G:
    def __init__(self, direction="LR", kind="flow"):
        self.dir = direction
        self.kind = kind
        self.nodes = {}      # id -> dict(label, shape, cls)
        self.order = []
        self.edges = []      # dict(src,dst,label,dashed,both)
        self.subs = []       # (label, [ids])
        self.classes = {}    # name -> dict(fill, stroke, color, width)

    def add(self, nid, label=None, shape="round"):
        if nid not in self.nodes:
            self.nodes[nid] = dict(label=label if label is not None else nid, shape=shape)
            self.order.append(nid)
        elif label:
            self.nodes[nid]["label"] = label
        return nid


# ---------------- parsing ----------------
NODE = re.compile(r'\s*([A-Za-z0-9_]+)\s*(?:\(\s*"([^"]*)"\s*\)|\{\s*"([^"]*)"\s*\}|\[\s*"([^"]*)"\s*\]|\(\[\s*"([^"]*)"\s*\]\))?')
ARROW = re.compile(r'\s*(-\.->|==>|-->|---|<-->)\s*(?:\(\s*"?([^")]*)"?\s*\))?\s*(?:\|\s*"?([^"|]*)"?\s*\|)?')


def _node_shape(m):
    if m.group(3):
        return "diamond"
    if m.group(5):
        return "circle"
    if m.group(2):
        return "round"
    return "rect"


def parse_flow(lines):
    g = G("LR", "flow")
    stack = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("%%"):
            continue
        m = re.match(r'(graph|flowchart)\s+(LR|RL|TB|TD|BT)', line)
        if m:
            g.dir = m.group(2)
            continue
        m = re.match(r'subgraph\s+(\w+)\s*\["?([^"\]]*)"?\]?', line)
        if m:
            stack.append((m.group(2) or m.group(1), []))
            continue
        if line == "end":
            if stack:
                g.subs.append(stack.pop())
            continue
        if line.startswith("classDef"):
            mm = re.match(r'classDef\s+(\w+)\s+(.*)', line)
            if mm:
                spec = mm.group(2)
                d = {}
                for kv in spec.split(","):
                    if ":" in kv:
                        k, v = kv.split(":", 1)
                        d[k.strip()] = v.strip()
                g.classes[mm.group(1)] = d
            continue
        if line.startswith("class "):
            mm = re.match(r'class\s+([\w,\s]+?)\s+(\w+)$', line)
            if mm:
                for nid in mm.group(1).split(","):
                    nid = nid.strip()
                    if nid in g.nodes:
                        g.nodes[nid]["cls"] = mm.group(2)
            continue
        if line.startswith("style "):
            continue

        pos = 0
        prev = None
        while pos < len(line):
            mn = NODE.match(line, pos)
            if not mn:
                break
            nid = mn.group(1)
            label = mm_lab = mn.group(2) or mn.group(3) or mn.group(4) or mn.group(5)
            g.add(nid, label if label is not None else None, _node_shape(mn))
            if stack:
                stack[-1][1].append(nid)
            pos = mn.end()
            while True:
                ma = ARROW.match(line, pos)
                if not ma:
                    break
                arrow = ma.group(1)
                label = ma.group(3) if ma.group(3) is not None else (ma.group(2) or "")
                pos = ma.end()
                mn2 = NODE.match(line, pos)
                if not mn2:
                    pos = len(line)
                    break
                nid2 = mn2.group(1)
                lab2 = mn2.group(2) or mn2.group(3) or mn2.group(4) or mn2.group(5)
                g.add(nid2, lab2 if lab2 is not None else None, _node_shape(mn2))
                if stack:
                    stack[-1][1].append(nid2)
                pos = mn2.end()
                g.edges.append(dict(src=nid, dst=nid2, label=label or "",
                                    dashed=("-." in arrow), both=("<->" in arrow)))
                nid = nid2
    while stack:
        g.subs.append(stack.pop())
    return g


def parse_state(lines):
    g = G("TB", "state")
    alias = {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("stateDiagram"):
            continue
        m = re.match(r'state\s+"([^"]*)"\s+as\s+(\w+)', line)
        if m:
            alias[m.group(2)] = m.group(1)
            continue
        if "-->" in line:
            left, rest = line.split("-->", 1)
            lab = ""
            rest = rest.strip()
            if ":" in rest:
                rest, lab = rest.split(":", 1)
                lab = lab.strip()
            a = left.strip()
            b = rest.strip()
            aid = "_s" if a == "[*]" else a
            bid = "_e" if b == "[*]" else b
            g.add(aid, "", "start" if a == "[*]" else "round")
            g.add(bid, "", "end" if b == "[*]" else "round")
            g.nodes[aid]["shape"] = "start" if a == "[*]" else g.nodes[aid]["shape"]
            g.nodes[bid]["shape"] = "end" if b == "[*]" else g.nodes[bid]["shape"]
            g.edges.append(dict(src=aid, dst=bid, label=lab, dashed=False, both=False))
            continue
        if re.fullmatch(r'[A-Za-z0-9_]+', line):
            g.add(line, "")
    for k, v in alias.items():
        if k in g.nodes:
            g.nodes[k]["label"] = v
    for nid, nd in g.nodes.items():
        if nd["shape"] in ("start", "end"):
            nd["label"] = ""
    return g


def parse_seq(lines):
    parts, msgs, notes = [], [], []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("sequenceDiagram"):
            continue
        m = re.match(r'participant\s+(\w+)\s+as\s+(.+)', line)
        if m:
            parts.append((m.group(1), m.group(2).strip()))
            continue
        m = re.match(r'Note\s+(?:over|left of|right of)\s+(\w+)(?:\s*,\s*(\w+))?\s*:\s*(.+)', line)
        if m:
            notes.append(dict(a=m.group(1), b=m.group(2), text=m.group(3).strip()))
            continue
        m = re.match(r'(\w+)\s*(-->>|->>|->|--\)|->\))\s*(\w+)\s*:\s*(.+)', line)
        if m:
            msgs.append(dict(src=m.group(1), dst=m.group(3), text=m.group(4).strip(),
                             ret="--" in m.group(2)))
    return parts, msgs, notes


# ---------------- layout ----------------
def layout(g, dir_override=None):
    ids = [n for n in g.order if g.nodes[n]["shape"] not in ("start", "end")]
    edges = [e for e in g.edges if e["src"] in g.nodes and e["dst"] in g.nodes]
    adj = {n: [] for n in g.nodes}
    for i, e in enumerate(edges):
        adj[e["src"]].append((i, e["dst"]))
    st = {n: 0 for n in g.nodes}
    back = set()

    def dfs(u):
        st[u] = 1
        for i, v in adj[u]:
            if st.get(v) == 1:
                back.add(i)
            elif st.get(v) == 0:
                dfs(v)
        st[u] = 2

    for n in list(g.nodes):
        if st[n] == 0:
            dfs(n)
    fwd = [(i, e) for i, e in enumerate(edges) if i not in back]
    layer = {n: 0 for n in g.nodes}
    for _ in range(len(g.nodes) + 2):
        ch = False
        for i, e in fwd:
            if layer[e["dst"]] < layer[e["src"]] + 1:
                layer[e["dst"]] = layer[e["src"]] + 1
                ch = True
        if not ch:
            break
    layers = {}
    for n in g.order:
        layers.setdefault(layer[n], []).append(n)
    for n in g.nodes:
        if n not in g.order:
            layers.setdefault(layer[n], []).append(n)
    preds = {n: [] for n in g.nodes}
    for i, e in fwd:
        preds[e["dst"]].append(e["src"])
    for sweep in range(3):
        keys = sorted(layers)
        for L in (keys[1:] if sweep % 2 == 0 else list(reversed(keys[:-1]))):
            idx = {n: k for n, lst in layers.items() for k, n in enumerate(lst)}

            def bc(n):
                ps = [idx[p] for p in preds[n] if p in idx]
                return sum(ps) / len(ps) if ps else idx[n]
            layers[L].sort(key=bc)

    size = {}
    for n, nd in g.nodes.items():
        if nd["shape"] in ("start", "end"):
            size[n] = (16, 16)
        elif nd["shape"] == "diamond":
            w, h = measure(nd["label"], 12)
            size[n] = (max(150, w + 44), max(76, h + 18))
        elif nd["shape"] == "circle":
            w, h = measure(nd["label"])
            d = max(w + 30, h)
            size[n] = (d, d)
        else:
            w, h = measure(nd["label"])
            size[n] = (max(110, min(280, w + 36)), max(44, h))

    d = dir_override or g.dir
    LR = d in ("LR", "RL")
    gap = HGAP if LR else VGAP
    pos = {}
    span = 0.0
    for L, lst in layers.items():
        if LR:
            depth = max(size[n][0] for n in lst)
            extent = sum(size[n][1] for n in lst) + gap * (len(lst) - 1)
        else:
            depth = max(size[n][1] for n in lst)
            extent = sum(size[n][0] for n in lst) + gap * (len(lst) - 1)
        span = max(span, extent)
        pos[L] = dict(depth=depth, extent=extent, lst=lst)

    # 相邻层之间需要多宽：取决于跨该层的边标签宽度
    need = {}
    if LR:
        for i, e in enumerate(edges):
            if i in back:
                continue
            la, lb = layer[e["src"]], layer[e["dst"]]
            if lb == la + 1 and e["label"]:
                _ls = e["label"].replace("<br/>", "\n").replace("<br>", "\n").split("\n")
                need[la] = max(need.get(la, 0), max(twidth(x, 11) for x in _ls))

    xy = {}
    cur = 0.0
    for L in sorted(layers):
        p = pos[L]
        if LR:
            x0 = cur
            y = (span - p["extent"]) / 2
            for n in p["lst"]:
                xy[n] = (x0, y, size[n][0], size[n][1])
                y += size[n][1] + gap
            cur = x0 + p["depth"] + max(need.get(L, 0), 0) * 0.9 + (HGAP + 26)
        else:
            y0 = cur
            x = (span - p["extent"]) / 2
            for n in p["lst"]:
                xy[n] = (x, y0, size[n][0], size[n][1])
                x += size[n][0] + gap
            cur = y0 + p["depth"] + VGAP

    for n, nd in g.nodes.items():
        if nd["shape"] == "start":
            tg = [e["dst"] for e in g.edges if e["src"] == n]
            if tg and tg[0] in xy:
                tx, ty, tw, th = xy[tg[0]]
                xy[n] = (tx + tw / 2 - 8, ty - 58, 16, 16) if not LR else (tx - 58, ty + th / 2 - 8, 16, 16)
        if nd["shape"] == "end":
            sr = [e["src"] for e in g.edges if e["dst"] == n]
            if sr and sr[0] in xy:
                sx, sy, sw, sh = xy[sr[0]]
                xy[n] = (sx + sw / 2 - 8, sy + sh + 40, 16, 16) if not LR else (sx + sw + 40, sy + sh / 2 - 8, 16, 16)

    minx = min(v[0] for v in xy.values()) - 40
    miny = min(v[1] for v in xy.values()) - 40
    xy = {n: (v[0] - minx, v[1] - miny, v[2], v[3]) for n, v in xy.items()}
    return xy, layers, back, edges, LR


DEFAULT_STYLE = {
    "round": "rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#F1F5F9;strokeColor=#94A3B8;fontColor=#0F172A;fontSize=13;",
    "rect": "rounded=0;whiteSpace=wrap;html=1;fillColor=#F1F5F9;strokeColor=#94A3B8;fontColor=#0F172A;fontSize=13;",
    "diamond": "rhombus;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#D97706;fontColor=#0F172A;fontSize=12;",
    "circle": "ellipse;whiteSpace=wrap;html=1;fillColor=#F1F5F9;strokeColor=#94A3B8;fontColor=#0F172A;fontSize=13;",
    "start": "ellipse;html=1;fillColor=#0F172A;strokeColor=#0F172A;",
    "end": "ellipse;html=1;fillColor=#FFFFFF;strokeColor=#0F172A;strokeWidth=2;",
}


def node_style(g, nid):
    nd = g.nodes[nid]
    base = DEFAULT_STYLE[nd["shape"]].rstrip(";")
    cls = nd.get("cls")
    if cls and cls in g.classes:
        spec = g.classes[cls]
        fill = spec.get("fill")
        stroke = spec.get("stroke")
        color = spec.get("color")
        if fill:
            base = re.sub(r'fillColor=[^;]*', f'fillColor={fill}', base)
        if stroke:
            base = re.sub(r'strokeColor=[^;]*', f'strokeColor={stroke}', base)
        if color:
            base = re.sub(r'fontColor=[^;]*', f'fontColor={color}', base)
        if spec.get("stroke-width"):
            base += f";strokeWidth={spec['stroke-width']}"
    return base + ";"


def emit_graph(g, title, dir_override=None):
    xy, layers, back, edges, LR = layout(g, dir_override)
    layer = {n: L for L, lst in layers.items() for n in lst}
    cells = []
    for si, (sname, ids) in enumerate(g.subs):
        pts = [xy[i] for i in ids if i in xy]
        if not pts:
            continue
        x0 = min(p[0] for p in pts) - 24
        y0 = min(p[1] for p in pts) - 34
        x1 = max(p[0] + p[2] for p in pts) + 24
        y1 = max(p[1] + p[3] for p in pts) + 22
        style = ("rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#94A3B8;dashed=1;"
                 "dashPattern=6 4;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;"
                 "fontColor=#475569;fontSize=12;")
        cells.append(f'<mxCell id="sub_{si}" value="{esc(sname)}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x0:g}" y="{y0:g}" width="{x1-x0:g}" height="{y1-y0:g}" as="geometry"/></mxCell>')
    for n in g.order + [x for x in g.nodes if x not in g.order]:
        if n not in xy:
            continue
        nd = g.nodes[n]
        lab = "" if nd["shape"] in ("start", "end") else esc(nd["label"])
        x, y, w, h = xy[n]
        cells.append(f'<mxCell id="{n}" value="{lab}" style="{node_style(g, n)}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" as="geometry"/></mxCell>')

    # ---- 每对节点分车道，计算标签位置并做碰撞消解 ----
    pair_total, pair_seen = {}, {}
    for e in edges:
        key = tuple(sorted((e["src"], e["dst"])))
        pair_total[key] = pair_total.get(key, 0) + 1

    def lane(key):
        i = pair_seen.get(key, 0)
        pair_seen[key] = i + 1
        if pair_total[key] > 1:
            return 0.32 if i == 0 else (0.68 if i == 1 else 0.5)
        return 0.5

    def anchors(a, b, frac):
        ax, ay, aw, ah = xy[a]
        bx, by, bw, bh = xy[b]
        ra, rb = layer.get(a, 0), layer.get(b, 0)
        if LR:
            if rb > ra:
                return (ax + aw, ay + ah * frac), (bx, by + bh * frac)
            return (ax, ay + ah * frac), (bx + bw, by + bh * frac)
        if rb > ra:
            return (ax + aw * frac, ay + ah), (bx + bw * frac, by)
        return (ax + aw * frac, ay), (bx + bw * frac, by + bh)

    plans = []
    for k, e in enumerate(edges):
        a, b = e["src"], e["dst"]
        if a not in xy or b not in xy:
            continue
        frac = lane(tuple(sorted((a, b)))) if a != b else 0.5
        if a == b:
            ax, ay, aw, ah = xy[a]
            base = (ax + aw + 78, ay + ah * 0.5)
        else:
            pa, pb = anchors(a, b, frac)
            base = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        plans.append(dict(e=e, a=a, b=b, frac=frac, base=base, k=k))

    boxes = [(x + 3, y + 3, w - 6, h - 6) for (x, y, w, h) in xy.values()]
    placed = []

    def hit(r):
        x, y, w, h = r
        for bx in boxes:
            if x < bx[0] + bx[2] and x + w > bx[0] and y < bx[1] + bx[3] and y + h > bx[1]:
                return True
        for pl in placed:
            if x < pl[0] + pl[2] and x + w > pl[0] and y < pl[1] + pl[3] and y + h > pl[1]:
                return True
        return False

    offs = [(0, 0)]
    for d in (18, 36, 56, 80, 110, 145, 185):
        offs += [(0, -d), (0, d), (d, 0), (-d, 0), (d, -d), (-d, d), (d, d), (-d, -d)]

    for pl in plans:
        lab = pl["e"]["label"]
        if not lab:
            pl["off"] = (0, 0)
            continue
        ls = lab.replace("<br/>", "\n").replace("<br>", "\n").split("\n")
        lw = max(twidth(x, 11) for x in ls) + 16
        lh = len(ls) * 15 + 8
        chosen = offs[0]
        for dx, dy in offs:
            cx, cy = pl["base"][0] + dx, pl["base"][1] + dy
            if not hit((cx - lw / 2, cy - lh / 2, lw, lh)):
                chosen = (dx, dy)
                break
        pl["off"] = chosen
        cx, cy = pl["base"][0] + chosen[0], pl["base"][1] + chosen[1]
        placed.append((cx - lw / 2, cy - lh / 2, lw, lh))

    cells_local = []
    for pl in plans:
        e, a, b, frac, k = pl["e"], pl["a"], pl["b"], pl["frac"], pl["k"]
        parts = ["edgeStyle=orthogonalEdgeStyle", "rounded=1", "html=1", "strokeColor=#64748B",
                 "strokeWidth=1", "endArrow=block", "endFill=1", "fontSize=11", "fontColor=#334155",
                 "labelBackgroundColor=#FFFFFF", "verticalAlign=middle", "align=center"]
        if e["dashed"]:
            parts += ["dashed=1", "dashPattern=6 4"]
        if e["both"]:
            parts += ["startArrow=block", "startFill=1"]
        extra = ""
        if a == b:
            ax, ay, aw, ah = xy[a]
            parts += ["exitX=1", f"exitY={0.3:g}", "entryX=1", f"entryY={0.72:g}"]
            extra = (f'<Array as="points"><mxPoint x="{ax+aw+44:g}" y="{ay+ah*0.3:g}"/>'
                     f'<mxPoint x="{ax+aw+44:g}" y="{ay+ah*0.72:g}"/></Array>')
        else:
            ra, rb = layer.get(a, 0), layer.get(b, 0)
            if LR:
                if rb > ra:
                    parts += ["exitX=1", f"exitY={frac:g}", "entryX=0", f"entryY={frac:g}"]
                else:
                    parts += ["exitX=0", f"exitY={frac:g}", "entryX=1", f"entryY={frac:g}"]
            else:
                if rb > ra:
                    parts += [f"exitX={frac:g}", "exitY=1", f"entryX={frac:g}", "entryY=0"]
                else:
                    parts += [f"exitX={frac:g}", "exitY=0", f"entryX={frac:g}", "entryY=1"]
        dx, dy = pl["off"]
        geom = (f'<mxGeometry relative="1" as="geometry">'
                f'<mxPoint x="{dx:g}" y="{dy:g}" as="offset"/>{extra}</mxGeometry>')
        cells_local.append(f'<mxCell id="e{k}" value="{esc(e["label"])}" style="{";".join(parts)};" edge="1" '
                           f'parent="1" source="{a}" target="{b}">{geom}</mxCell>')
    cells.extend(cells_local)

    W = max(p[0] + p[2] for p in xy.values()) + 44
    H = max(p[1] + p[3] for p in xy.values()) + 44
    if placed:
        W = max(W, max(pl[0] + pl[2] for pl in placed) + 40)
        H = max(H, max(pl[1] + pl[3] for pl in placed) + 40)
        # 若标签落到左侧/上方负坐标，整体平移
        minx = min(min(pl[0] for pl in placed), min(p[0] for p in xy.values()))
        miny = min(min(pl[1] for pl in placed), min(p[1] for p in xy.values()))
        if minx < 0 or miny < 0:
            dxoff, dyoff = max(0, -minx + 20), max(0, -miny + 20)
            W += dxoff; H += dyoff
            return _wrap(title, _shift_cells(cells, dxoff, dyoff), W, H), W, H
    return _wrap(title, cells, W, H), W, H


def emit_seq(title, parts, msgs, notes):
    widths = {p[0]: max(110, twidth(p[1], 13) + 40) for p in parts}
    labels = dict(parts)
    order = [p[0] for p in parts]
    gap, top, headh, step = 96, 30, 46, 58
    xs, x = {}, 40
    for pid in order:
        xs[pid] = x + widths[pid] / 2
        x += widths[pid] + gap
    items = []
    y = top + headh + 76
    for m in msgs:
        items.append(("msg", m, y))
        y += step
    for n in notes:
        items.append(("note", n, y))
        y += 56
    items.sort(key=lambda t: t[2])
    selfw, selfoff = 44, 54
    right_edge = max(xs[p] + widths[p] / 2 for p in order)
    x1_all = right_edge + 22
    W = x1_all + 30
    for m in msgs:
        if m["src"] == m["dst"]:
            W = max(W, xs[m["src"]] + selfw + selfoff + twidth(m["text"], 11) + 36)
    bottom = y + 10
    cells = []
    for pid in order:
        cx = xs[pid]
        cells.append(f'<mxCell id="ll_{pid}" style="endArrow=none;dashed=1;html=1;strokeColor=#CBD5E1;'
                     f'dashPattern=6 4;" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{cx:g}" y="{top+headh:g}" as="sourcePoint"/>'
                     f'<mxPoint x="{cx:g}" y="{bottom:g}" as="targetPoint"/></mxGeometry></mxCell>')
        w = widths[pid]
        cells.append(f'<mxCell id="p_{pid}" value="{esc(labels[pid])}" style="rounded=0;whiteSpace=wrap;'
                     f'html=1;fillColor=#E8EEF7;strokeColor=#94A3B8;fontColor=#0F172A;fontSize=13;fontStyle=1;"'
                     f' vertex="1" parent="1"><mxGeometry x="{cx-w/2:g}" y="{top:g}" width="{w:g}" '
                     f'height="{headh:g}" as="geometry"/></mxCell>')
    i = 0
    for kind, obj, yy in items:
        if kind == "note":
            ids = [obj["a"]] + ([obj["b"]] if obj["b"] else [])
            x_from = min(xs[t] for t in ids) - 40
            x_to = max(xs[t] for t in ids) + 40
            cells.append(f'<mxCell id="n{i}" value="{esc(obj["text"])}" style="shape=note;whiteSpace=wrap;'
                         f'html=1;size=14;fillColor=#FFFBEA;strokeColor=#D97706;fontColor=#7C4A03;fontSize=11;'
                         f'align=left;spacingLeft=8;" vertex="1" parent="1">'
                         f'<mxGeometry x="{x_from:g}" y="{yy-20:g}" width="{x_to-x_from:g}" height="40" as="geometry"/></mxCell>')
            i += 1
            continue
        m = obj
        if m["src"] == m["dst"]:
            cx = xs[m["src"]]
            style = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#475569;"
                     + ("dashed=1;dashPattern=6 4;" if m["ret"] else "")
                     + "endArrow=block;endFill=1;fontSize=11;fontColor=#334155;labelBackgroundColor=#FFFFFF;"
                       "align=left;verticalAlign=middle;exitX=0.55;exitY=0;entryX=0.55;entryY=0;")
            cells.append(f'<mxCell id="m{i}" value="{esc(m["text"])}" style="{style}" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry"><mxPoint x="{selfoff:g}" y="0" as="offset"/>'
                         f'<mxPoint x="{cx:g}" y="{yy:g}" as="sourcePoint"/>'
                         f'<mxPoint x="{cx:g}" y="{yy+30:g}" as="targetPoint"/>'
                         f'<Array as="points"><mxPoint x="{cx+selfw:g}" y="{yy:g}"/>'
                         f'<mxPoint x="{cx+selfw:g}" y="{yy+30:g}"/></Array></mxGeometry></mxCell>')
        else:
            sx, dx = xs[m["src"]], xs[m["dst"]]
            style = ("html=1;strokeColor=#475569;strokeWidth=1;"
                     + ("dashed=1;dashPattern=6 4;endArrow=open;endFill=0;" if m["ret"] else "endArrow=block;endFill=1;")
                     + "fontSize=11;fontColor=#334155;labelBackgroundColor=#FFFFFF;verticalAlign=bottom;")
            cells.append(f'<mxCell id="m{i}" value="{esc(m["text"])}" style="{style}" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry"><mxPoint x="{sx:g}" y="{yy:g}" as="sourcePoint"/>'
                         f'<mxPoint x="{dx:g}" y="{yy:g}" as="targetPoint"/></mxGeometry></mxCell>')
        i += 1
    return _wrap(title, cells, W, bottom + 20)


def _shift_cells(cells, dx, dy):
    out = []
    for c in cells:
        c = re.sub(r'<mxGeometry x="(-?[\d.]+)" y="(-?[\d.]+)"', lambda m: '<mxGeometry x="%g" y="%g"' % (float(m.group(1)) + dx, float(m.group(2)) + dy), c)
        c = re.sub(r'<mxPoint x="(-?[\d.]+)" y="(-?[\d.]+)"', lambda m: '<mxPoint x="%g" y="%g"' % (float(m.group(1)) + dx, float(m.group(2)) + dy), c)
        out.append(c)
    return out


def _wrap(title, cells, W, H):
    return ('<mxfile host="draw.io" version="24"><diagram id="d1" name="' + esc(title) + '">'
            f'<mxGraphModel dx="1200" dy="900" grid="0" gridSize="10" guides="1" tooltips="1" connect="1"'
            f' arrows="1" fold="1" page="1" pageScale="1" pageWidth="{math.ceil(W)}" pageHeight="{math.ceil(H)}"'
            ' math="0" shadow="0" background="#FFFFFF"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')


def convert(block_lines, title):
    head = block_lines[0].strip() if block_lines else ""
    if head.startswith("stateDiagram"):
        g = parse_state(block_lines)
    elif head.startswith("sequenceDiagram"):
        parts, msgs, notes = parse_seq(block_lines)
        return emit_seq(title, parts, msgs, notes)
    else:
        g = parse_flow(block_lines)
    # 两种方向各排一次，取长宽比更接近纸面的那一种
    cands = []
    for d in ({g.dir, "TB" if g.dir in ("LR", "RL") else "LR"}):
        try:
            xml, W, H = emit_graph(g, title, d)
            cands.append((abs(math.log(max(W / H, 1e-6) / 0.95)), d, xml, W, H))
        except Exception:
            continue
    if not cands:
        raise RuntimeError("layout failed")
    cands.sort(key=lambda t: t[0])
    return cands[0][2]
