/* Motion: slanted wipes, rolling digits, staggered entrances. Transform and opacity only, and nothing runs when the
   phone asks for reduced motion or the switch in settings is off. */
const Mo=(()=>{
const $=(s,r=document)=>r.querySelector(s),sys=matchMedia('(prefers-reduced-motion:reduce)');let user=true;
const ok=()=>user&&!sys.matches,E='cubic-bezier(.2,.8,.2,1)',IO='cubic-bezier(.7,0,.25,1)';
const an=(el,k,o={})=>el&&ok()?el.animate(k,{duration:380,easing:E,fill:'backwards',...o}):null;
const rise=(els,o={})=>[...els].slice(0,o.max||12).forEach((e,i)=>an(e,[{opacity:0,transform:`translate(${o.x||0}px,${o.y??18}px)`},{opacity:1,transform:'none'}],{delay:(o.delay||0)+i*(o.gap||42),duration:o.d||420}));
/* bars sweep in, the screen changes under them, bars sweep out */
let wt=0;
function wipe(change,{dir=1,label='',big=false}={}){const w=$('#wipe');if(!ok()||!w){change();return}const me=++wt;w.hidden=false;w.className=big?'wide':'';$('b',w).textContent=label;const L=[...w.querySelectorAll('i')],a=dir*125,din=big?260:170,hold=label?420:0;let done=false;
 const sw=()=>{if(done)return;done=true;change();L.forEach((l,i)=>l.animate([{transform:'translateX(0) skewX(-14deg)'},{transform:`translateX(${-a}%) skewX(-14deg)`}],{duration:big?460:330,delay:hold+(L.length-1-i)*45,easing:IO,fill:'both'}).finished.then(()=>{if(i===0&&me===wt)w.hidden=true}).catch(()=>{}));if(label)$('b',w).animate([{opacity:1,transform:'none'},{opacity:0,transform:`translateX(${-dir*60}px)`}],{duration:220,delay:hold,fill:'both'})};
 L.forEach((l,i)=>{l.getAnimations().forEach(x=>x.cancel());l.animate([{transform:`translateX(${a}%) skewX(-14deg)`},{transform:'translateX(0) skewX(-14deg)'}],{duration:din,delay:i*40,easing:IO,fill:'both'})});
 if(label)$('b',w).animate([{opacity:0,transform:`translateX(${dir*60}px)`},{opacity:1,transform:'none'}],{duration:260,delay:120,easing:E,fill:'both'});setTimeout(sw,din+(L.length-1)*40)}
/* digits roll from the old value to the new one, then turn back into plain text */
const last={};
function roll(el,txt,key){if(!el)return;txt=String(txt);const k=key||el.id,old=last[k];last[k]=txt;if(!ok()||old===txt||!/\d/.test(txt)){el.textContent=txt;return}const A=[...txt],B=[...(old||'').padStart(A.length,' ')].slice(-A.length),me=el._r=(el._r||0)+1;el.textContent='';
 const sr=document.createElement('span');sr.className='sr';sr.textContent=txt;el.append(sr);let end=0;
 A.forEach((c,i)=>{const s=document.createElement('span');s.setAttribute('aria-hidden','true');if(!/\d/.test(c)){s.textContent=c;el.append(s);return}const to=+c,from=/\d/.test(B[i])?+B[i]:0,up=!old||+txt.replace(/[^\d.]/g,'')>=+old.replace(/[^\d.]/g,''),n=up?(to-from+10)%10:(from-to+10)%10,seq=[...Array(n+1)].map((_,j)=>(from+(up?j:-j)+100)%10);s.className='dg';const col=document.createElement('span');col.innerHTML=seq.map(v=>`<span>${v}</span>`).join('');s.append(col);el.append(s);const d=260+n*45+i*70;end=Math.max(end,d);col.animate([{transform:'none'},{transform:`translateY(${-n*.86}em)`}],{duration:d,easing:E,fill:'both'})});
 setTimeout(()=>{if(el._r===me)el.textContent=txt},end+40)}
const count=(el,to,d=900)=>{if(!ok()){el.textContent=to;return}const t0=performance.now(),f=t=>{const u=Math.min(1,(t-t0)/d);el.textContent=Math.round(to*(1-(1-u)**3));if(u<1)requestAnimationFrame(f)};f(t0)};
const tween=(a,b,d,f)=>{if(!ok()){f(b);return}const t0=performance.now(),g=t=>{const u=Math.min(1,(t-t0)/d);f(a+(b-a)*(1-(1-u)**3));if(u<1)requestAnimationFrame(g)};requestAnimationFrame(g)};
/* leave with an animation, then really hide */
const hide=(el,k,cb)=>{const a=an(el,k,{duration:190,easing:'ease-in',fill:'forwards'}),end=()=>{el.hidden=true;a?.cancel();cb&&cb()};if(a)a.onfinish=end;else end()};
const up=el=>{an(el,[{opacity:0},{opacity:1}],{duration:200});an(el.firstElementChild,[{transform:'translateY(100%)'},{transform:'none'}],{duration:380})},down=(el,cb)=>{an(el.firstElementChild,[{transform:'none'},{transform:'translateY(100%)'}],{duration:190,easing:'ease-in',fill:'forwards'});hide(el,[{opacity:1},{opacity:0}],()=>{el.firstElementChild.getAnimations().forEach(a=>a.cancel());cb&&cb()})};
const bars=el=>[...el.querySelectorAll('.plot button>i')].forEach((b,i)=>an(b,[{transform:'scaleY(0)'},{transform:'none'}],{delay:120+i*45,duration:520}));
const line=svg=>{const l=$('.ln',svg);if(l){l.setAttribute('pathLength','1');if(ok()){l.style.strokeDasharray='1';const a=an(l,[{strokeDashoffset:1},{strokeDashoffset:0}],{duration:900,delay:150,easing:IO});a.onfinish=()=>{l.style.strokeDasharray=''}}}[...svg.querySelectorAll('circle')].forEach((c,i,A)=>an(c,[{opacity:0},{opacity:1}],{delay:150+i/A.length*850,duration:160}))};
const pulse=(el,s=1.12)=>an(el,[{transform:`scale(${s})`},{transform:'none'}],{duration:420});
const stamp=els=>[...els].forEach((e,i)=>an(e,[{opacity:0,transform:'scale(2.4) rotate(-22deg)'},{opacity:1,transform:'scale(.94) rotate(2deg)',offset:.7},{opacity:1,transform:'none'}],{delay:500+i*160,duration:420,easing:'cubic-bezier(.5,0,.3,1)'}));
/* slanted chips thrown out from a point */
function burst(host,x,y,n=18){if(!ok())return;for(let i=0;i<n;i++){const c=document.createElement('i');c.className='chip';c.style.cssText=`left:${x}px;top:${y}px;background:${['#141412','#ffffff','#6fd0b9','#f29a97'][i%4]}`;host.append(c);const a=i/n*Math.PI*2+Math.random()*.4,r=90+Math.random()*130;c.animate([{transform:'translate(-50%,-50%) skewX(-14deg) scale(.2)',opacity:1},{transform:`translate(${Math.cos(a)*r}px,${Math.sin(a)*r-30}px) skewX(-14deg) scale(1)`,opacity:1,offset:.6},{transform:`translate(${Math.cos(a)*r*1.1}px,${Math.sin(a)*r+70}px) skewX(-14deg) scale(.7)`,opacity:0}],{duration:900+Math.random()*350,easing:'cubic-bezier(.15,.8,.4,1)'}).onfinish=()=>c.remove()}}
return{ok,an,rise,wipe,roll,count,tween,hide,up,down,bars,line,pulse,stamp,burst,set:v=>{user=v;document.documentElement.classList.toggle('still',!v)}}})();
