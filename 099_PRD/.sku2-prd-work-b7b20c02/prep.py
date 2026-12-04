from inspect_sources import *
heads=[(i,x) for i,x in enumerate(md,1) if re.match(r'^#{1,5}\s',x)]
parts={}
for j,(i,name) in enumerate(heads):
    stop=heads[j+1][0]-1 if j+1<len(heads) else len(md)
    raw=md[i:stop]; out=[]; k=0
    while k<len(raw):
        line=raw[k].rstrip()
        if line.startswith("|"):
            while not line.endswith("|") and k+1<len(raw) and raw[k+1].strip() and not raw[k+1].startswith("|"):
                k+=1;line+="<br>"+raw[k].strip()
            line=re.sub(r'[ \t]{2,}', ' ',line)
        if line.startswith(r"\[") and k+2<len(raw) and raw[k+2].startswith(r"\]"):
            line='<div class="formula">E₀ = ½ × 20 F × (3.5² − 2.6²) V² = <strong>54.9 J</strong></div>'; k+=2
        out.append(line);k+=1
    parts[i]="\n".join(out)
(base/"mdparts.json").write_text(json.dumps(parts,ensure_ascii=False),encoding="utf8")
