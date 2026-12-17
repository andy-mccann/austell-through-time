'use strict';
(()=>{
const $=id=>document.getElementById(id), stage=$('stage'), a=$('a'), b=$('b');
const layers={
 sanborn:['1923 · Sanborn','Jan 1923 · Sanborn, UGA'],
 jl:['1955 · Cobb','Mar 29, 1955 · JL-6P-21, UGA'],
 ju:['1955 · Douglas','Mar 29, 1955 · JU-6P-22, UGA'],
 naip:['2023 · Aerial','Oct 2023 · USDA NAIP / USGS'],
 sat:['2024 · Satellite','2024 · Sentinel-2 satellite']
};
const stops={
 school:['School',425,186,20,'The school on Sweet Water','four','Start at Love and look for the pink building on sheet 4. Follow Sweet Water to the Christian Church, then turn up Mulberry to find the Methodist church. The school and the Methodist church stood on different parts of block 11. The circle estimates the school site. A roof in 1955 alone can’t tell us whether the 1923 building survived.'],
 church:['Methodist church',529,120,17,'The church near Mulberry','four','Look for “M.E. Church (South)” facing Mulberry. Now slide to the 1955 photograph. The sanctuary in use by then opened in 1949. The congregation had met in the grammar school auditorium during construction. The age of the bell is still an open question.'],
 christian:['Christian Church',494,180,15,'Between school and corner','four','There are two churches on this block. The yellow building next to the school carries the label “Christian Church.” The Methodist church stood farther north, around the corner on Mulberry.'],
 depot:['Depot',478,439,29,'The depot between the rails','one','Find the long yellow passenger and freight depot in the wedge between the two tracks. Try comparing the two March 1955 flights here. Their different angles help separate the station roof from the narrow strip of ground beside it.'],
 hotel:['Lithia Springs Hotel',566,480,27,'Rooms along Mosley','one','Across the rails from the depot, the pink strip on Mosley is labeled “Lithia Springs Hotel.” Look for the short wing that runs back from the street. The label records the hotel in January 1923. It doesn’t establish when it closed.'],
 shops:['Storefronts',326,569,25,'The shops by Spring Street','two','On the south side of the tracks, a row of small shops follows the angle of Mosley. Zoom in and compare the walls on the insurance map with the roofs in 1955. A matching outline alone can’t identify a shopkeeper.']
};
const clamp=(x,lo,hi)=>Math.min(hi,Math.max(lo,x));
let state={x:0,y:0,z:1,split:53,mode:'split',place:'school'},W,H,raf=0;
let modeButtons=[...document.querySelectorAll('[data-mode]')];
let A=$('over'),B=$('under'),drag=new Map(),handle=null,initial=null;
const split=$('divider'), opacity=$('opacity');
const online=location.protocol!=='file:';
const url=path=>online?path:'https://austell-through-time.andymccann.chatgpt.site/'+path;
function notice(){
 const used=state.mode==='single'?[a.value]:[a.value,b.value];
 const failed=[A,B].filter(p=>!p.hidden && p.dataset.failed==='true');
 const msg=failed.length?'Layer unavailable. Choose another year or reload.':
 used.includes('ju')&&state.y<300?'Douglas misses the school. Try the depot.':
 used.includes('sat')?'Satellite overview · For roofs, choose 2023.':'';
 $('message').textContent=msg;$('message').hidden=!msg;
}
function mount(pane,key){
 if(pane.dataset.key===key)return;
 pane.dataset.key=key;pane.dataset.failed='false';
 const world=document.createElement('div');world.className='world';
 // Clip the larger satellite tiles to the same footprint as the archive layers.
 Object.assign(world.style,{width:'1000px',height:'1000px',overflow:'hidden'});
 pane.replaceChildren(world);
 function tile(src,x,y,w){
  let img=new Image();img.alt='';img.draggable=false;
  Object.assign(img.style,{left:x+'px',top:y+'px',width:w+'px',height:w+'px'});
  img.onerror=()=>{if(world.isConnected){pane.dataset.failed='true';notice()}};
  img.src=src;world.append(img);
 }
 if(key!=='sat')tile('atlas/'+key+'.webp',0,0,1000);
 else {
  const half=20037508.342789244, size=half*2/16384;
  for(let row of [6554,6555])tile('https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/GoogleMapsCompatible/14/'+row+'/4340.jpg',4340*size-half+9421925,row*size-half+4004200,size+.08);
 }
}
function setup(){
 let single=state.mode==='single',blend=state.mode==='blend';
 $('second').hidden=$('swap').hidden=B.hidden=single;
 split.hidden=single||blend;$('fade').hidden=!blend;
 modeButtons.forEach(btn=>btn.setAttribute('aria-pressed',btn.dataset.mode===state.mode));
 mount(A,a.value);if(!single)mount(B,b.value);
 $('satcredit').hidden=!(a.value==='sat'||(!single&&b.value==='sat'));
 $('credits').textContent=layers[a.value][1]+(single?'':'   /   '+layers[b.value][1]);
 notice();draw();
}
function draw(){
 if(raf)return;
 raf=requestAnimationFrame(()=>{
  raf=0;
  const s=state;s.z=clamp(s.z,Math.max(W,H)/1000,13);
  // At full extent a half-view can reach 500, pinning that axis to one point.
  // Allow a little travel at overview scale, keeping at least 80% on the map.
  const dx=Math.min(W/2/s.z,300),dy=Math.min(H/2/s.z,300);
  s.x=clamp(s.x,dx,1000-dx);s.y=clamp(s.y,dy,1000-dy);
  const x=W/2-s.x*s.z,y=H/2-s.y*s.z;
  for(const p of [A,B])if(p.firstChild)p.firstChild.style.transform='translate('+x+'px,'+y+'px) scale('+s.z+')';
  A.style.clipPath=s.mode==='split'?'inset(0 '+(100-s.split)+'% 0 0)':'none';
  A.style.opacity=s.mode==='blend'?opacity.value/100:1;
  $('pct').value=opacity.value+'%';
  split.style.left=s.split+'%';split.setAttribute('aria-valuenow',Math.round(s.split));
  const [,px,py,r]=stops[s.place],d=2*r*s.z;
  Object.assign($('spot').style,{left:x+px*s.z+'px',top:y+py*s.z+'px',width:d+'px',height:d+'px'});
  const unit=[1,2,5,10,20,25,50,100,200].filter(n=>n*s.z/.83084<84).pop()||1;
  $('scale').style.width=(unit*s.z/.83084+16)+'px';$('scale').textContent=unit+' m';
  notice();
 });
}
$('mark').onclick=()=>{
 $('spot').hidden=!$('spot').hidden;
 $('mark').setAttribute('aria-pressed',String(!$('spot').hidden));
};
function focusPlace(key){
 const [,x,y,r,title,sheet,note]=stops[key];
 state.place=key;state.z=Math.min(W/(W<600?230:420),H/182);state.x=x+(W<600?27:49);state.y=y+12;
 $('spot').hidden=false;$('mark').setAttribute('aria-pressed','true');$('note').textContent=note;$('name').textContent=title;
 $('sheetlink').href=url('maps.html#'+sheet);
 $('sheetlink').textContent='View sheet '+({one:1,two:2,four:4})[sheet]+' in the map room';
 for(const btn of $('places').children)btn.setAttribute('aria-pressed',btn.dataset.key===key);
 draw();
}
function reset(){
 a.value='sanborn';b.value='jl';state.mode='split';state.split=53;opacity.value=50;
 setup();focusPlace('school');
}
for (let select of [a,b]){
 for(const [key,[name]] of Object.entries(layers))select.add(new Option(name,key));
 select.onchange=()=>{
  if(a.value===b.value)(select===a?b:a).value=select.dataset.old;
  remember();setup();
 };
}
function remember(){a.dataset.old=a.value;b.dataset.old=b.value}
$('swap').onclick=()=>{[a.value,b.value]=[b.value,a.value];remember();setup()};
modeButtons.forEach(btn=>btn.onclick=()=>{state.mode=btn.dataset.mode;setup()});
opacity.oninput=draw;
for(const [key,[label]] of Object.entries(stops)){
 let btn=document.createElement('button');btn.dataset.key=key;btn.textContent=label;
 btn.onclick=()=>{focusPlace(key);if(innerWidth<650&&!document.body.classList.contains('expanded'))$('atlas').scrollIntoView({block:'start'})};
 $('places').append(btn);
}
function zoom(f,x=W/2,y=H/2,from=state){
 const z=clamp(from.z*f,Math.max(W,H)/1000,13);
 state.x=from.x+(x-W/2)*(1/from.z-1/z);state.y=from.y+(y-H/2)*(1/from.z-1/z);state.z=z;draw();
}
$('plus').onclick=()=>zoom(1.5);$('minus').onclick=()=>zoom(1/1.5);$('reset').onclick=()=>{reset();remember()};
function expand(){
 const big=document.body.classList.toggle('expanded');
 $('expand').setAttribute('aria-pressed',String(big));
 const label=big?'Exit expanded view':'Expand map';
 $('expand').title=label;$('expand').setAttribute('aria-label',label);
 document.querySelectorAll('header,.opening,#sources,footer').forEach(el=>el.inert=big);
}
$('expand').onclick=expand;$('accuracy').onclick=()=>{if(document.body.classList.contains('expanded'))expand()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('expanded'))expand()});
function point(e){const box=stage.getBoundingClientRect();return [e.clientX-box.left,e.clientY-box.top]}
function changeSplit(v){state.split=clamp(v,0,100);draw()}
function gesture(){
 const [p,q=p]=drag.values();
 return {cx:(p[0]+q[0])/2,cy:(p[1]+q[1])/2,dist:Math.max(1,Math.hypot(p[0]-q[0],p[1]-q[1])),...state};
}
stage.onpointerdown=e=>{
 if(e.target.closest('button,#fade')||e.button!==0||handle!==null)return;
 if(e.target.closest('#divider')&&!drag.size){handle=e.pointerId;split.focus({preventScroll:true})}
 else{drag.set(e.pointerId,point(e));initial=gesture()}
 if(handle===null)stage.focus({preventScroll:true});
 stage.setPointerCapture(e.pointerId);
};
stage.onpointermove=e=>{
 if(e.pointerId===handle){changeSplit(point(e)[0]/W*100);return}
 if(!drag.has(e.pointerId))return;
 drag.set(e.pointerId,point(e));const now=gesture();
 zoom(now.dist/initial.dist,initial.cx,initial.cy,initial);
 state.x+=(initial.cx-now.cx)/state.z;state.y+=(initial.cy-now.cy)/state.z;
};
stage.onpointercancel=stage.onlostpointercapture=stage.onpointerup=e=>{
 if(e.pointerId===handle)handle=null;
 drag.delete(e.pointerId);if(drag.size)initial=gesture();
};
stage.ondblclick=e=>{if(!e.target.closest('button,#fade,#divider'))zoom(1.8,...point(e))};
stage.addEventListener('wheel',e=>{
 if(e.target.closest('#fade'))return;
 const modified=e.ctrlKey||e.metaKey;
 const horizontal=e.deltaX||(e.shiftKey?e.deltaY:0);
 if(!modified&&horizontal&&(e.shiftKey||Math.abs(horizontal)>Math.abs(e.deltaY))){
  e.preventDefault();
  const unit=e.deltaMode===1?16:e.deltaMode===2?W:1;
  state.x+=horizontal*unit/state.z;
  draw();return;
 }
 if(!modified&&!stage.matches(':focus-within')&&!document.body.classList.contains('expanded'))return;
 e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-120,120)*.004),...point(e));
},{passive:false});
split.onkeydown=e=>{
 const val={ArrowLeft:state.split-3,ArrowRight:state.split+3,Home:0,End:100}[e.key];
 if(val!==undefined){e.preventDefault();changeSplit(val)}
};
stage.onkeydown=e=>{
 if(e.target!==stage)return;
 const n=60/state.z;
 if(e.key==='ArrowLeft')state.x-=n;else if(e.key==='ArrowRight')state.x+=n;
 else if(e.key==='ArrowUp')state.y-=n;else if(e.key==='ArrowDown')state.y+=n;
 else if(['+','='].includes(e.key))zoom(1.4);else if(e.key==='-')zoom(1/1.4);
 else if(e.key==='Home')$('reset').click();else return;
 e.preventDefault();draw();
};
function resize(){W=stage.clientWidth;H=stage.clientHeight;draw()}
resize();new ResizeObserver(resize).observe(stage);reset();remember();
})();
