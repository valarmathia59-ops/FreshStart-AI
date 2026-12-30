const el=id=>document.getElementById(id);
function esc(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function loadJobs(){
 el("status").textContent="Searching…";
 const p=new URLSearchParams({q:el("q").value,location:el("location").value});
 try{
  const r=await fetch("/api/jobs?"+p), d=await r.json();
  el("status").textContent=d.message+" ("+d.jobs.length+" results; "+d.mode+")";
  el("jobs").innerHTML="";
  if(!d.jobs.length){el("jobs").textContent="No results. Try another keyword or location.";return;}
  d.jobs.forEach(j=>{
   const c=document.createElement("article");c.className="card";
   c.innerHTML=`<span class="tag">${esc(j.source)}</span><h2>${esc(j.role)}</h2><b>${esc(j.company)}</b><p>📍 ${esc(j.location)}</p><p>Salary: ${esc(j.salary)}</p><p>Experience: ${esc(j.experience)}</p><p>${esc(j.skills)}</p><p class="desc">${esc(j.description)}</p>${j.apply_link?`<a target="_blank" rel="noopener noreferrer" href="${esc(j.apply_link)}">Open original listing ↗</a>`:"<span class='muted'>No apply link supplied</span>"}`;
   el("jobs").appendChild(c);
  });
 }catch(e){el("status").textContent="Could not load jobs. Check Flask is running.";}
}
el("search").addEventListener("click",loadJobs);
el("q").addEventListener("keydown",e=>{if(e.key==="Enter")loadJobs();});
el("location").addEventListener("keydown",e=>{if(e.key==="Enter")loadJobs();});
el("askAI").addEventListener("click",async()=>{
 el("advice").textContent="Getting AI guidance…";
 try{
  const r=await fetch("/api/ai-advice",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({role:el("role").value,skills:el("skills").value,description:el("description").value})});
  const d=await r.json();el("advice").textContent=d.advice||d.error||"No response.";
 }catch(e){el("advice").textContent="Could not connect to AI service.";}
});
loadJobs();
