(()=>{
const SHOP="https://t0zt25-ew.myshopify.com", FREE=499;
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
const fine=matchMedia("(pointer:fine)").matches;
const VP=window.VP={};

/* ---------- cart ---------- */
document.body.insertAdjacentHTML("beforeend",`<div class="scrim" id="scrim"></div><aside class="drawer" aria-label="Varukorg"><div class="dh"><h3>Varukorg</h3><button id="cClose" aria-label="Stäng">×</button></div><div class="dship" id="dship"></div><div class="items" id="items"></div><div class="up" id="up"><img src="https://cdn.shopify.com/s/files/1/0664/3754/6191/files/Scf49e95141d54661866a69ef1f922e20c.webp?width=200" alt=""><div><b>Slickmatta</b><small>Perfekt tillägg · 179 kr</small></div><button id="upAdd">Lägg till</button></div><div class="df"><div class="row"><span>Totalt</span><span id="tot">0 kr</span></div><a class="go" id="go" href="#">Till kassan</a><div class="paym" style="justify-content:center"><span>VISA</span><span>Mastercard</span><span>Klarna</span><span>Apple Pay</span><span>Google Pay</span></div></div></aside>`);
let cart=[];try{cart=JSON.parse(localStorage.getItem("vp_cart")||"[]")}catch(e){}
const save=()=>{try{localStorage.setItem("vp_cart",JSON.stringify(cart))}catch(e){}};
const total=()=>cart.reduce((s,i)=>s+i.p*i.q,0);
const shipTxt=t=>t>=FREE?"Du har <b>fri frakt</b>":`<b>${FREE-t} kr</b> kvar till fri frakt`;
function render(){
 const t=total(),c=cart.reduce((s,i)=>s+i.q,0);
 $$(".bag .n").forEach(n=>n.textContent=c);
 $("#dship").innerHTML=shipTxt(t)+`<div class="tr"><div class="fl" style="width:${Math.min(100,t/FREE*100)}%"></div></div>`;
 $("#items").innerHTML=cart.length?cart.map((i,k)=>`<div class="it"><div class="im"><img src="${i.img}" alt=""></div><div><h4>${i.title}</h4><small>${i.sub||""}</small><div class="qty"><button data-k="${k}" data-d="-1" aria-label="Minska">−</button><span>${i.q}</span><button data-k="${k}" data-d="1" aria-label="Öka">+</button></div></div><div class="p">${i.p*i.q} kr</div></div>`).join(""):`<div class="empty">Varukorgen är tom.</div>`;
 $("#tot").textContent=t+" kr";
 $("#up").style.display=cart.some(i=>i.vid==46646865395919)?"none":"grid";
 $("#go").href=cart.length?`${SHOP}/cart/${cart.map(i=>i.vid+":"+i.q).join(",")}`:"#";
}
VP.add=l=>{const f=cart.find(x=>x.vid==l.vid);if(f)f.q++;else cart.push({...l,q:1});save();render()};
VP.open=()=>document.body.classList.add("cartopen");
VP.close=()=>document.body.classList.remove("cartopen");
$("#items").addEventListener("click",e=>{const b=e.target.closest("button[data-k]");if(!b)return;const i=cart[+b.dataset.k];i.q+=+b.dataset.d;if(i.q<=0)cart.splice(+b.dataset.k,1);save();render()});
$("#scrim").onclick=VP.close;$("#cClose").onclick=VP.close;
$("#go").addEventListener("click",e=>{if(!cart.length)e.preventDefault()});
$("#upAdd").onclick=()=>VP.add({vid:46646865395919,title:"Slickmatta för hund",sub:"Gul",p:179,img:"https://cdn.shopify.com/s/files/1/0664/3754/6191/files/Scf49e95141d54661866a69ef1f922e20c.webp?width=200"});
$$(".bag").forEach(b=>b.addEventListener("click",VP.open));
addEventListener("keydown",e=>{if(e.key==="Escape")VP.close()});
addEventListener("storage",e=>{if(e.key==="vp_cart"){try{cart=JSON.parse(e.newValue||"[]")}catch(_){}render()}});
render();

VP.fly=(srcEl,then)=>{
 const bag=$(".bag");if(reduce||!srcEl||!bag){then();return}
 const from=srcEl.getBoundingClientRect(),to=bag.getBoundingClientRect();
 if(from.bottom<0||from.top>innerHeight){then();return}
 const f=document.createElement("img");f.src=srcEl.currentSrc||srcEl.src;f.className="flyer";
 if(srcEl.closest(".cut"))f.style.objectFit="contain",f.style.borderRadius="0";
 document.body.appendChild(f);
 const x0=from.left+from.width/2-55,y0=from.top+from.height/2-55,x2=to.left+to.width/2-55,y2=to.top+to.height/2-55,cx=(x0+x2)/2,cy=Math.min(y0,y2)-220,fr=[];
 for(let i=0;i<=24;i++){const t=i/24,u=1-t;fr.push({transform:`translate(${u*u*x0+2*u*t*cx+t*t*x2}px,${u*u*y0+2*u*t*cy+t*t*y2}px) scale(${1.6-1.4*t}) rotate(${-18*t}deg)`,opacity:t>.9?1-(t-.9)*10:1})}
 f.animate(fr,{duration:950,easing:"cubic-bezier(.45,0,.2,1)"}).onfinish=()=>{f.remove();bag.classList.add("bump");setTimeout(()=>bag.classList.remove("bump"),450);then()};
};

/* ---------- effects ---------- */
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("vis");io.unobserve(e.target)}}),{threshold:.12});
$$(".rv").forEach((el,i)=>{el.style.transitionDelay=(i%4)*80+"ms";io.observe(el)});
$$(".q button").forEach(b=>b.onclick=()=>b.parentElement.classList.toggle("on"));
if(fine&&!reduce){
 $$(".tilt").forEach(el=>{
  el.addEventListener("mousemove",e=>{const r=el.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;el.style.transform=`rotateY(${x*14}deg) rotateX(${-y*14}deg) translateZ(10px)`});
  el.addEventListener("mouseleave",()=>el.style.transform="");
 });
}
// scroll-linked 3D
const s3=$$(".s3d .inner");
if(s3.length&&!reduce){
 const tick=()=>{s3.forEach(el=>{const r=el.parentElement.getBoundingClientRect(),p=Math.max(-1,Math.min(1,(r.top+r.height/2-innerHeight/2)/innerHeight));el.style.transform=`rotateX(${p*22}deg) rotateY(${p*-10}deg) scale(${1-Math.abs(p)*.12})`});requestAnimationFrame(tick)};tick();
}
// 3D ring gallery
$$(".ringstage").forEach(st=>{
 const ring=$(".ring",st),items=$$("figure",ring),n=items.length;if(!n)return;
 const setR=()=>{const w=ring.offsetWidth,r=Math.round(w/2/Math.tan(Math.PI/n))+30;items.forEach((f,i)=>f.style.transform=`rotateY(${i*360/n}deg) translateZ(${r}px)`);ring.dataset.r=r};
 setR();addEventListener("resize",setR);
 let a=0,v=reduce?0:-.12,drag=false,lx=0;
 st.addEventListener("pointerdown",e=>{drag=true;lx=e.clientX;st.setPointerCapture(e.pointerId)});
 st.addEventListener("pointermove",e=>{if(!drag)return;const dx=e.clientX-lx;lx=e.clientX;a+=dx*.35;v=dx*.35});
 st.addEventListener("pointerup",()=>drag=false);st.addEventListener("pointercancel",()=>drag=false);
 (function loop(){if(!drag){v+=(-.12-v)*.02;a+=v}ring.style.transform=`translateZ(-${ring.dataset.r}px) rotateX(-6deg) rotateY(${a}deg)`;requestAnimationFrame(loop)})();
});

/* ---------- product page ---------- */
const P=window.PDP;if(!P)return;
const stage=$(".pdp"),word=$("#bigword"),card=$("#card3d"),main=$("#mainImg");
const sel={};P.options.forEach(o=>{sel[o.name]=o.values.length===1?o.values[0]:(o.kind==="color"?o.values[0]:null)});
function setTheme(t){for(const k in t)stage.style.setProperty("--"+k,t[k])}
function setWord(txt){word.innerHTML=[...txt.toUpperCase()].map(c=>`<span class="l"><span>${c===" "?"&nbsp;":c}</span></span>`).join("");word.style.setProperty("--fs",Math.min(1,6/Math.max(txt.length,4)))}
function stag(cls,step){word.className="bigword "+cls;$$("#bigword .l>span").forEach((s,i)=>s.style.transitionDelay=(i*step)+"ms")}
function variant(){return P.variants.find(v=>P.options.every((o,i)=>v.o[i]===sel[o.name]))}
function sizeIndex(){const so=P.options.find(o=>o.kind==="size");return so?so.values.indexOf(sel[so.name]):0}
function update(){
 const v=variant();
 const price=v?v.p:Math.min(...P.variants.filter(x=>P.options.every((o,i)=>!sel[o.name]||x.o[i]===sel[o.name])).map(x=>x.p));
 const uni=new Set(P.variants.map(x=>x.p)).size===1;$("#price").textContent=(v||uni?"":"från ")+price+" kr";
 if(P.sep){const si=Math.max(0,sizeIndex()),s=Array.isArray(P.sep)?P.sep[si]:P.sep;const sv=v?v.p:price;$("#sep").textContent=s+" kr";$("#save").textContent="Spara "+(s-sv)+" kr";$("#valSep")&&( $("#valSep").textContent=s+" kr");$("#valNow")&&($("#valNow").textContent=sv+" kr")}
 P.options.forEach(o=>{const l=$(`[data-lab="${o.name}"]`);if(l)l.textContent=sel[o.name]||"Välj";$$(`[data-opt="${o.name}"] button`).forEach(b=>b.classList.toggle("on",b.dataset.v===sel[o.name]))});
 $("#mPrice").textContent=price+" kr";
}
function swapColor(val,first){
 const th=P.themes&&P.themes[val];
 if(th)setTheme(th);
 const cut=P.cut&&P.cut[val];
 if(P.words&&P.words[val]){
  if(first||reduce){setWord(P.words[val]);stag("",0)}
  else{stag("out",16);setTimeout(()=>{setWord(P.words[val]);stag("pre",0);requestAnimationFrame(()=>requestAnimationFrame(()=>stag("",34)))},340)}
 }
 if(cut){
  const box=$("#face");
  if(first||reduce){main.src=cut;return}
  box.classList.add("out");setTimeout(()=>{main.src=cut;box.classList.remove("out");box.classList.add("pre");requestAnimationFrame(()=>requestAnimationFrame(()=>box.classList.remove("pre")))},360);
 }
}
$$("[data-opt]").forEach(g=>g.addEventListener("click",e=>{
 const b=e.target.closest("button");if(!b)return;const name=g.dataset.opt,o=P.options.find(x=>x.name===name);
 sel[name]=b.dataset.v;if(o.kind==="color")swapColor(b.dataset.v);
 if(o.kind==="size")$("#hint").textContent=P.sizeHint||"";
 update();
}));
// gallery thumbs
$$("#thumbs button").forEach(b=>b.onclick=()=>{$$("#thumbs button").forEach(x=>x.classList.toggle("on",x===b));card.classList.remove("cut");main.style.opacity=0;setTimeout(()=>{main.src=b.dataset.src;main.style.opacity=1},200)});
// 3D card follows pointer
if(fine&&!reduce){
 let tx=0,ty=0,x=0,y=0;
 stage.addEventListener("mousemove",e=>{tx=e.clientX/innerWidth-.5;ty=e.clientY/innerHeight-.5});
 stage.addEventListener("mouseleave",()=>{tx=0;ty=0});
 (function loop(){x+=(tx-x)*.07;y+=(ty-y)*.07;card.style.transform=`rotateY(${x*22}deg) rotateX(${-y*16}deg)`;word.style.transform=`translate(${x*-30}px,${y*-14}px)`;requestAnimationFrame(loop)})();
}
function add(){
 const v=variant();
 if(!v){const miss=P.options.find(o=>!sel[o.name]);const g=$(`[data-opt="${miss.name}"]`);g.classList.remove("shake");void g.offsetWidth;g.classList.add("shake");$("#hint").textContent=`Välj ${miss.name.toLowerCase()} först.`;g.scrollIntoView({behavior:"smooth",block:"center"});return}
 const line={vid:v.id,title:P.title,sub:v.o.join(" · "),p:v.p,img:(P.cut&&P.cut[sel[P.colorOpt]])||P.img};
 VP.fly(main,()=>{VP.add(line);setTimeout(VP.open,250)});
}
$("#atc").onclick=add;$("#mAdd").onclick=add;
const ab=new IntersectionObserver(([e])=>$("#mbar").classList.toggle("show",!e.isIntersecting&&e.boundingClientRect.top<0));ab.observe($("#atc"));
// init
const co=P.options.find(o=>o.kind==="color");
if(P.theme)setTheme(P.theme);
if(co){P.colorOpt=co.name;swapColor(sel[co.name],true)}
if(!P.words||!co){setWord(P.word);stag("pre",0);requestAnimationFrame(()=>requestAnimationFrame(()=>stag("",40)))}
update();
})();
