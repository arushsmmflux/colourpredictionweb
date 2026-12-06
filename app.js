const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const views = ["authView","homeView","gameView","profileView"];
let userName = "Demo User", seconds = 30, remaining = 30, period = 1, timerId = null;
let selected = null, activeHistory = "game";
let results = [];
let mySelections = [];
const palette = {Green:"#16a96f",Red:"#e94a3e",Violet:"#9857c9"};
function showView(id){
  views.forEach(v=>$("#"+v).classList.toggle("hidden",v!==id));
  $("#bottomNav").classList.toggle("hidden",id==="authView");
  $$(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.view===id));
  $("#backBtn").style.visibility=id==="authView"?"hidden":"visible";
  if(id==="gameView"){renderHistory();startTimer();}
  if(id==="profileView"){$("#profileName").textContent=userName;$("#profileName").previousElementSibling?.replaceChildren(document.createTextNode(userName));}
}
function toast(msg){const t=$("#toast");t.textContent=msg;t.classList.remove("hidden");setTimeout(()=>t.classList.add("hidden"),2200)}
function setAuth(mode){
  $$(".auth-tabs .tab").forEach(b=>b.classList.toggle("active",b.dataset.auth===mode));
  $("#authTitle").textContent=mode==="login"?"Log in":"Register";
  $("#authDescription").textContent=mode==="login"?"Welcome to the BDG-style demo. Use a nickname to enter.":"Create a local demo profile with a nickname.";
  $("#enterBtn").textContent=mode==="login"?"Enter demo":"Create demo profile";
}
$$("[data-auth]").forEach(b=>b.addEventListener("click",()=>setAuth(b.dataset.auth)));
$("#enterBtn").addEventListener("click",()=>{
  const n=$("#nickname").value.trim();
  if(n.length<2){toast("Please enter at least 2 characters.");return;}
  userName=n;$("#profileName").textContent=n;$("#profileName").previousElementSibling?.replaceChildren(document.createTextNode(n));
  $("#avatar")?.replaceChildren(document.createTextNode(n[0].toUpperCase()));
  showView("homeView");
});
$$("[data-view]").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.view)));
$$("[data-open-game]").forEach(b=>b.addEventListener("click",()=>showView("gameView")));
$$("[data-open-profile]").forEach(b=>b.addEventListener("click",()=>showView("profileView")));
$$("[data-open-history]").forEach(b=>b.addEventListener("click",()=>{showView("gameView");setHistory("game")}));
$("#backBtn").addEventListener("click",()=>showView("homeView"));
$("#logoutBtn").addEventListener("click",()=>{stopTimer();$("#nickname").value="";showView("authView")});
$("#helpBtn").addEventListener("click",()=>toast("Choose a colour or number to explore a random demo result."));
$("#profileHelp").addEventListener("click",()=>toast("Demo only: no money, stakes, deposits or withdrawals."));
function startTimer(){stopTimer();$("#timer").textContent=format(remaining);timerId=setInterval(()=>{remaining--;$("#timer").textContent=format(remaining);if(remaining<=0){completeRound();}},1000)}
function stopTimer(){if(timerId)clearInterval(timerId);timerId=null}
function format(n){return `00:${String(n).padStart(2,"0")}`}
function setPeriod(s,btn){seconds=Number(s);remaining=seconds;$$(".period").forEach(x=>x.classList.toggle("active",x===btn));$("#timer").textContent=format(remaining);startTimer()}
$$(".period").forEach(b=>b.addEventListener("click",()=>setPeriod(b.dataset.seconds,b)));
function colourFor(n){if(n===0||n===5)return "Violet";return n%2===1?"Green":"Red"}
function completeRound(){
  stopTimer();
  const n=Math.floor(Math.random()*10), colour=colourFor(n), size=n>=5?"Big":"Small";
  const item={period:`DEMO-${String(period).padStart(5,"0")}`,number:n,colour,size,time:new Date().toLocaleTimeString()};
  results.unshift(item);results=results.slice(0,20);
  $("#periodId").textContent=`DEMO-${String(period+1).padStart(5,"0")}`;
  $("#lastResults").textContent=results.slice(0,5).map(x=>x.number).join(" · ");
  $("#resultNumber").textContent=n;$("#resultColor").textContent=colour.toUpperCase();$("#resultColor").style.color=palette[colour];
  $("#resultPeriod").textContent=item.period;
  $("#resultModal").classList.remove("hidden");
  period++;remaining=seconds;$("#timer").textContent=format(remaining);renderHistory();
}
$("#closeResult").addEventListener("click",()=>{$("#resultModal").classList.add("hidden");startTimer()});
$("#resultModal").addEventListener("click",e=>{if(e.target.id==="resultModal"){$("#resultModal").classList.add("hidden");startTimer()}});
function choose(label,kind,el){
  selected={label,kind};
  $$(".color-choice,.number-grid button").forEach(b=>b.classList.remove("selected"));
  el.classList.add("selected");
  $("#selectionStatus").textContent=`Demo selection: ${kind} ${label}. It is only a visual probability demo — no stake or payout.`;
  mySelections.unshift({label,kind,time:new Date().toLocaleTimeString()});
  mySelections=mySelections.slice(0,20);
}
$$(".color-choice").forEach(b=>b.addEventListener("click",()=>choose(b.dataset.choice,"Colour",b)));
$$("[data-number]").forEach(b=>b.addEventListener("click",()=>choose(b.dataset.number,"Number",b)));
function setHistory(tab){activeHistory=tab;$$("[data-history]").forEach(b=>b.classList.toggle("active",b.dataset.history===tab));renderHistory()}
$$("[data-history]").forEach(b=>b.addEventListener("click",()=>setHistory(b.dataset.history)));
function renderHistory(){
 const p=$("#historyPanel");
 if(activeHistory==="chart"){
  const counts={Green:0,Red:0,Violet:0};results.forEach(r=>counts[r.colour]++);
  p.innerHTML=`<div style="padding:16px"><b>Recent colour distribution</b><p class="muted">Based on the latest ${results.length} demo rounds.</p>${Object.entries(counts).map(([c,n])=>`<p>${c} <b style="float:right">${n}</b></p><div style="height:9px;background:#ffffff20;border-radius:9px;overflow:hidden"><div style="height:100%;width:${results.length?n/results.length*100:0}%;background:${palette[c]}"></div></div>`).join("")}</div>`;
 }else if(activeHistory==="mine"){
  p.innerHTML=mySelections.length?mySelections.map(x=>`<div class="history-row" style="grid-template-columns:1fr 1fr 1fr"><span>${x.kind}</span><b>${x.label}</b><span>${x.time}</span></div>`).join(""):'<p style="padding:18px" class="muted">No demo selections yet.</p>';
 }else{
  p.innerHTML=`<div class="history-head"><span>Period</span><span>Number</span><span>Size</span><span>Colour</span></div>`+(results.length?results.map(r=>`<div class="history-row"><span>${r.period}</span><b style="color:${palette[r.colour]}">${r.number}</b><span>${r.size}</span><span><i class="dot" style="background:${palette[r.colour]}"></i></span></div>`).join(""):'<p style="padding:18px" class="muted">The first random result will appear here when the timer ends.</p>');
 }
}
$("#periodId").textContent="DEMO-00001";renderHistory();showView("authView");
