(() => {
"use strict";
const $=sel=>document.querySelector(sel);
const all=sel=>Array.from(document.querySelectorAll(sel));
const roots=all(".editroot"), edit=$("#editBtn"), save=$("#saveBtn"), status=$("#status"), rowBtn=$("#rowBtn"), menu=$("#menuBtn");
let editing=false,dirty=false,activeRow=null,visibleChapter="";
const nav=$("#nav");
function rebuildNav(){
  nav.replaceChildren();
  for (const s of all(".chapter")){
    const head=s.querySelector("h2"), unit=document.createElement("div"), link=document.createElement("a"), sub=document.createElement("div");
    unit.className="navsection";unit.dataset.section=s.id;link.href="#"+s.id;
    for(const child of head.children){const label=document.createElement("span");label.textContent=child.textContent;link.append(label);}
    if(!link.textContent)link.textContent=head.textContent;
    unit.append(link);sub.className="subnav";
    for(const h of s.querySelectorAll("h3[id],h4[data-nav],h5[data-nav]")){
      const a=document.createElement("a");a.href="#"+h.id;a.textContent=h.textContent;sub.append(a);
    }
    unit.append(sub);nav.append(unit);
  }
}
function updateNav(){
 const chapters=all(".chapter");let current=chapters[0];for (const s of chapters){if(s.getBoundingClientRect().top<143)current=s;else break;}
 if(!current)return;
 if(current.id!==visibleChapter){visibleChapter=current.id;for(const e of all(".navsection"))e.classList.toggle("active",e.dataset.section===current.id);}
 let sub=null;for(const h of current.querySelectorAll("h3[id],h4[data-nav],h5[data-nav]")){if(h.getBoundingClientRect().top<146)sub=h;else break;}
 for(const a of all(".navsection.active .subnav a"))a.classList.toggle("current",sub && a.hash==="#"+sub.id);
}
function setDirty(){dirty=true;status.textContent="有修改待导出";}
function setEdit(on){
 editing=on;document.body.classList.toggle("editing",on);
 for(const r of roots){if(on){r.contentEditable="true";r.spellcheck=false;}else{r.removeAttribute("contenteditable");r.removeAttribute("spellcheck");}}
 edit.textContent=on?"完成编辑":"编辑正文";edit.setAttribute("aria-pressed",String(on));rowBtn.hidden=!on;activeRow=null;rowBtn.disabled=true;
 if(!on){rebuildNav();visibleChapter="";updateNav();}
 status.textContent=dirty?"有修改待导出":on?"编辑中":"阅读模式";
}
edit.addEventListener("click",()=>setEdit(!editing));for(const r of roots){
 r.addEventListener("input",setDirty);
 r.addEventListener("paste",e=>{
   if(!editing || !e.clipboardData)return;e.preventDefault();const t=e.clipboardData.getData("text/plain");if(t)document.execCommand("insertText",false,t);
 });
}
document.addEventListener("selectionchange",()=>{
 if(!editing)return;const s=getSelection();const n=s.anchorNode;const el=n && (n.nodeType===1?n:n.parentElement);const td=el && el.closest("td");
 if(td && td.closest(".editroot") && !td.hasAttribute("colspan")){activeRow=td.closest("tr");rowBtn.disabled=false;}
});
rowBtn.addEventListener("mousedown",e=>e.preventDefault());
rowBtn.addEventListener("click",()=>{
 if(!editing||!activeRow||!activeRow.isConnected)return;const r=document.createElement("tr");for(const cell of activeRow.cells){const td=document.createElement("td");td.append(document.createElement("br"));r.append(td);}
 activeRow.after(r);activeRow=r;const selection=getSelection(),range=document.createRange();range.selectNodeContents(r.cells[0]);range.collapse(true);selection.removeAllRanges();selection.addRange(range);setDirty();
});
document.addEventListener("click",e=>{
 const t=e.target.closest && e.target.closest(".editroot svg text");if(editing&&t&&t.children.length===0){const v=window.prompt("编辑图中文字",t.textContent);if(v!==null&&v!==t.textContent){t.textContent=v;setDirty();}}
 if(e.target.closest && e.target.closest(".sidebar a")){document.body.classList.remove("navopen");menu.setAttribute("aria-expanded","false");}
});
async function exportHTML(){
 const clone=document.documentElement.cloneNode(true);
 clone.querySelector("body").classList.remove("editing","navopen");
 for(const e of clone.querySelectorAll("[contenteditable],[spellcheck]")){e.removeAttribute("contenteditable");e.removeAttribute("spellcheck");}
 clone.querySelector("#editBtn").textContent="编辑正文";clone.querySelector("#editBtn").setAttribute("aria-pressed","false");
 clone.querySelector("#rowBtn").hidden=true;clone.querySelector("#rowBtn").disabled=true;clone.querySelector("#status").textContent="阅读模式";clone.querySelector("#menuBtn").setAttribute("aria-expanded","false");
 const nm=document.body.dataset.filename;const blob=new Blob(["<!doctype html>\n",clone.outerHTML],{type:"text/html;charset=utf-8"});
 if(typeof window.showSaveFilePicker==="function" && window.top===window.self){
   try{
     const handle=await window.showSaveFilePicker({suggestedName:nm,types:[{description:"可编辑 HTML 文档",accept:{"text/html":[".html"]}}]});
     const writer=await handle.createWritable();await writer.write(blob);await writer.close();
     dirty=false;status.textContent="已保存 HTML";return;
   }catch(err){
     if(err && err.name==="AbortError"){status.textContent=dirty?"已取消，有修改待保存":"已取消保存";return;}
   }
 }
 const url=URL.createObjectURL(blob);
 const a=document.createElement("a");a.href=url;a.download=nm;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),6000);
 dirty=false;status.textContent="已请求下载 HTML";
}
save.addEventListener("click",exportHTML);
window.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();exportHTML();} if(e.key==="Escape"){document.body.classList.remove("navopen");menu.setAttribute("aria-expanded","false");}});
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue="";}});
menu.addEventListener("click",()=>{const open=document.body.classList.toggle("navopen");menu.setAttribute("aria-expanded",String(open));});
$("#printBtn").addEventListener("click",()=>window.print());
let openedForPrint=[];window.addEventListener("beforeprint",()=>{openedForPrint=all("details:not([open])");for(const d of openedForPrint)d.open=true;});window.addEventListener("afterprint",()=>{for(const d of openedForPrint)d.open=false;openedForPrint=[];});
let frame=0;window.addEventListener("scroll",()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;updateNav();});},{passive:true});
rebuildNav();updateNav();
})();
