
(function(){
const tiles=[...document.querySelectorAll('.tile')];
const secs=[...document.querySelectorAll('section.year')];
const chips=[...document.querySelectorAll('.chip[data-f]')];
const count=document.getElementById('count');
const qi=document.getElementById('q');
const fold=t=>t.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
let qt;qi.addEventListener('input',()=>{clearTimeout(qt);qt=setTimeout(()=>{const p=new URLSearchParams(location.search);
  qi.value.trim()?p.set('q',qi.value.trim()):p.delete('q');history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply()},120)});
document.querySelectorAll('a.tl').forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();const p=new URLSearchParams(location.search);
  const k=a.dataset.topic;k&&p.get('topic')!==k?p.set('topic',k):p.delete('topic');
  history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply();document.getElementById('main').scrollIntoView({behavior:'smooth'})}));
qi.form.addEventListener('submit',ev=>{ev.preventDefault();qi.blur()});
function apply(){
  const p=new URLSearchParams(location.search);const k=p.get('kind')||'';const key=p.get('key')==='1';
  const q=fold(p.get('q')||'');const tp=p.get('topic')||'';
  document.querySelectorAll('a.tl').forEach(a=>a.setAttribute('aria-current',String(a.dataset.topic===tp)));const words=q.split(/\s+/).filter(Boolean);
  if(document.activeElement!==qi)qi.value=p.get('q')||'';
  chips.forEach(c=>{const f=c.dataset.f;c.setAttribute('aria-pressed',String(f==='key'?key:(f===k)||(f==='all'&&!k&&!key&&!tp&&!words.length)))});
  let n=0;tiles.forEach(t=>{const ok=(!k||t.dataset.kind===k)&&(!key||t.dataset.key==='1')&&words.every(w=>t.dataset.s.includes(w))&&(!tp||t.dataset.t.split(' ').includes(tp));t.hidden=!ok;if(ok)n++});
  secs.forEach(s=>{s.hidden=![...s.querySelectorAll('.tile')].some(t=>!t.hidden)});
  document.querySelectorAll('.years a').forEach(a=>{const s=document.getElementById(a.getAttribute('href').slice(1));a.hidden=s&&s.hidden});
  count.textContent=n+(n===1?' pick':' picks');
  document.getElementById('none').hidden=n>0;
  document.querySelector('.intro').hidden=!!(words.length||tp);
}
chips.forEach(c=>c.addEventListener('click',ev=>{ev.preventDefault();const f=c.dataset.f;const p=new URLSearchParams(location.search);
  if(f==='all'){p.delete('kind');p.delete('key');p.delete('q');p.delete('topic');qi.value=''}else if(f==='key'){p.get('key')==='1'?p.delete('key'):p.set('key','1')}else{p.get('kind')===f?p.delete('kind'):p.set('kind',f)}
  history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''));apply()}));
apply();
const dlg=document.getElementById('player');const fr=dlg.querySelector('iframe');
function closeDlg(){fr.src='about:blank';dlg.close()}
dlg.querySelector('.x').addEventListener('click',closeDlg);
dlg.addEventListener('click',ev=>{if(ev.target===dlg)closeDlg()});
dlg.addEventListener('cancel',ev=>{ev.preventDefault();closeDlg()});
tiles.forEach(t=>{if(!t.dataset.embed)return;t.addEventListener('click',ev=>{
  if(ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.button)return;ev.preventDefault();
  const src=t.dataset.embed;fr.src=src+(src.includes('?')?'&':'?')+'autoplay=1';
  dlg.querySelector('h3').textContent=t.querySelector('h3').textContent;
  dlg.querySelector('.m').textContent=[...t.querySelector('.meta').children].map(c=>c.textContent).join(' · ');
  dlg.querySelector('.more').href=t.getAttribute('href');
  dlg.showModal();});});
})();
