const API = "http://127.0.0.1:8000";
let audits = [];

async function loadData(){
  try{
    const [ev, dec, au] = await Promise.all([
      fetch(API+"/events").then(r=>r.json()),
      fetch(API+"/decisions").then(r=>r.json()),
      fetch(API+"/audit").then(r=>r.json())
    ]);
    audits = au;
    document.getElementById("status").textContent = "● API online";
    document.getElementById("status").style.color = "#66e3a4";
    document.getElementById("events").textContent = ev.length;
    const conflicts = dec.filter(x=>x.conflict_type!=="none" && x.conflict_type!=="missing_author").length;
    document.getElementById("conflicts").textContent = conflicts;
    document.getElementById("resolved").textContent = dec.filter(x=>x.resolved_author).length;
    document.getElementById("unresolved").textContent = dec.filter(x=>!x.resolved_author).length;
    const box = document.getElementById("decisions");
    box.innerHTML = dec.length ? "" : "No decisions yet.";
    dec.forEach((d,i)=>{
      const div=document.createElement("div"); div.className="item";
      div.innerHTML=`<strong>${d.document_id}</strong>
      <span class="badge">${d.conflict_type}</span>
      <div class="meta">Author: ${d.resolved_author || "Unresolved"} · Confidence: ${(d.confidence_score*100).toFixed(0)}%</div>
      <div class="meta">${d.resolution_reason}</div>`;
      div.onclick=()=>document.getElementById("audit").textContent=JSON.stringify(audits.find(a=>a.audit_id===d.audit_id)||audits[i],null,2);
      box.appendChild(div);
    });
  }catch(e){
    document.getElementById("status").textContent="● API offline";
  }
}

document.getElementById("file").addEventListener("change", async (e)=>{
  const file=e.target.files[0]; if(!file)return;
  const fd=new FormData(); fd.append("file",file);
  const res=await fetch(API+"/upload",{method:"POST",body:fd});
  const data=await res.json();
  if(!res.ok){alert(data.detail||"Upload failed");return;}
  await loadData();
});

loadData();
