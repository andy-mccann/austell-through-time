// Execute the production control logic against a small DOM fixture. No network or browser required.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
// Run in the journal static directory. Optionally pass a portable preview as an argument.
const html=fs.readFileSync('atlas.html','utf8'),preview=process.argv[2]?fs.readFileSync(process.argv[2],'utf8'):null;
for(const s of [html,preview].filter(Boolean)){
 assert(!/app\.notion|drive\.google|\/Users\/|file:\/\/|appgprj_/.test(s));
 assert(s.includes('maps.html#four'));
}
if(preview)for(const img of ['naip','sanborn','jl','ju']){
 assert(preview.includes(fs.readFileSync('atlas/'+img+'.webp','base64')));
}
class Element{
 constructor(id){this.id=id;this.children=[];this.style={};this.dataset={};this.hidden=false;this.value='';this.attrs={}}
 append(el){this.children.push(el)}
 add(el){this.append(el)}
 replaceChildren(el){this.children=[el];this.firstChild=el}
 setAttribute(k,v){this.attrs[k]=String(v)}
 addEventListener(k,h){this['on'+k]=h}
 getBoundingClientRect(){return {left:0,top:0}}
 setPointerCapture(){}
 focus(){this.focused=true}
 matches(){return !!this.focused}
 scrollIntoView(){}
 closest(q){return q==='#divider'&&this.id==='divider'}
 click(){this.onclick()}
}
for(const [w,h] of [[320,290],[390,415],[768,540],[1240,460],[1152,396],[844,310],[390,844],[768,768],[1920,500]]){
 for(const code of [fs.readFileSync('atlas/atlas.js','utf8'),preview?.split('<script>')[1].split('</script>')[0]].filter(Boolean)){
  let els={},queue=[],expanded=false;
  for(const m of html.matchAll(/ id="(.*?)"/g))els[m[1]]=new Element(m[1]);
  const modes=['split','blend','single'].map(mode=>Object.assign(new Element(),{dataset:{mode}}));
  const document={getElementById:id=>els[id],querySelectorAll:q=>q==='[data-mode]'?modes:[],createElement:()=>new Element(),body:{classList:{toggle:()=>expanded=!expanded,contains:()=>expanded}},addEventListener:(k,h)=>document['on'+k]=h};
  const {a,b,stage,over,under,places,divider,opacity,spot,mark,swap,reset,plus,minus}=els;
  Object.assign(stage,{clientWidth:w,clientHeight:h});opacity.value=50;
  vm.runInNewContext(code,{document,Image:Element,Option:class{constructor(name,key){this.value=key}},location:{protocol:'file:'},innerWidth:w,requestAnimationFrame:h=>queue.push(h),ResizeObserver:class{observe(){}}});
  const tick=()=>{while(queue.length)queue.shift()();assert(!over.firstChild.style.transform.includes('NaN'));assert.equal(over.firstChild.style.transform,under.firstChild.style.transform)};
  tick();assert.equal(a.value,'sanborn');assert.equal(b.value,'jl');assert.equal(a.children.length,5);
  const start=over.firstChild.style.transform;
  assert.equal(places.children.length,6);
  for(const p of places.children){p.click();tick();assert(+parseFloat(spot.style.left)>0);assert(parseFloat(spot.style.left)<w);assert(parseFloat(spot.style.top)<h)}
  mark.click();assert(spot.hidden);
  a.value='jl';a.onchange();assert.equal(b.value,'sanborn');swap.click();assert.equal(b.value,'jl');
  b.value='sat';b.onchange();tick();assert.equal(under.firstChild.children.length,2);
  b.value='naip';b.onchange();modes[1].click();opacity.value=32;opacity.oninput();tick();assert.equal(over.style.opacity,.32);
  modes[2].click();tick();assert(under.hidden);assert.equal(over.style.opacity,1);
  reset.click();tick();assert.equal(over.firstChild.style.transform,start);
  plus.click();tick();assert.notEqual(over.firstChild.style.transform,start);minus.click();tick();
  const ev=(pointerId,clientX,clientY,target=stage)=>({target,pointerId,clientX,clientY,button:0});
  stage.onpointerdown(ev(1,w/2,100,divider));stage.onpointermove(ev(1,w/4,100));stage.onpointerup(ev(1));tick();assert.equal(divider.style.left,'25%');
  stage.onpointerdown(ev(1,40,40));stage.onpointermove(ev(1,70,80));tick();assert.notEqual(over.firstChild.style.transform,start);
  stage.onpointerdown(ev(2,180,80));stage.onpointermove(ev(2,300,80));tick();stage.onpointercancel(ev(2));stage.onpointerup(ev(1));
  stage.onkeydown({key:'Home',target:stage,preventDefault(){}});tick();assert.equal(over.firstChild.style.transform,start);
  // Check each axis independently. A diagonal drag can pass when one axis is locked.
  const pos=()=>[parseFloat(spot.style.left),parseFloat(spot.style.top),parseFloat(spot.style.width)];
  const move=(action,dx,dy)=>{
   const before=pos(),line=divider.style.left;
   action();tick();
   const after=pos();assert.equal(divider.style.left,line);
   for(const [i,n] of [dx,dy,0].entries())assert(Math.abs(after[i]-before[i]-n)<1e-6,
    w+'x'+h+' '+['x','y','scale'][i]+' expected '+n+' got '+(after[i]-before[i]));
  };
  const drag=(x,y)=>{
   stage.onpointerdown(ev(3,100,120));stage.onpointermove(ev(3,100+x,120+y));stage.onpointerup(ev(3));
  };
  const wheel=(x,y,more={})=>{
   let captured=false;
   stage.onwheel({...ev(0,w/2,h/2),deltaMode:0,deltaX:x,deltaY:y,preventDefault(){captured=true},...more});
   assert(captured);
  };
  for(const mode of modes){
   reset.click();mode.click();tick();
   move(()=>drag(24,0),24,0);move(()=>drag(-24,0),-24,0);
   for(let n=0;n<6;n++){minus.click();tick()}
   const dx=w>=1000?100:24;
   move(()=>drag(dx,0),dx,0);move(()=>drag(-dx,0),-dx,0);
   move(()=>drag(-dx,0),-dx,0);move(()=>drag(dx,0),dx,0);
   move(()=>drag(0,-80),0,-80);move(()=>drag(0,80),0,80);
   move(()=>wheel(18,1),-18,0);move(()=>wheel(-18,0),18,0);
   move(()=>wheel(0,16,{shiftKey:true}),-16,0);move(()=>wheel(-1,0,{deltaMode:1}),16,0);
   move(()=>stage.onkeydown({key:'ArrowRight',target:stage,preventDefault(){}}),-60,0);
   move(()=>stage.onkeydown({key:'ArrowLeft',target:stage,preventDefault(){}}),60,0);
   const size=pos()[2];wheel(0,-30);tick();assert(pos()[2]>size);
   wheel(0,30,{ctrlKey:true});tick();assert(Math.abs(pos()[2]-size)<1e-6);
   drag(10000,10000);tick();const edge=pos();
   move(()=>drag(200,200),0,0);
   assert(edge[0]-425*size/40<=w*.201 && edge[1]-186*size/40<=h*.201);
   move(()=>drag(-10,-10),-10,-10);
  }
  reset.click();tick();const fixed=pos();
  stage.onpointerdown(ev(4,w*.53,90,divider));stage.onpointermove(ev(4,w*.7,90));stage.onpointerup(ev(4));tick();
  assert.deepEqual(pos(),fixed);assert(Math.abs(parseFloat(divider.style.left)-70)<.01);
  els.expand.click();assert(expanded);document.onkeydown({key:'Escape'});assert(!expanded);
 }
 console.log((preview?'Passed source + portable controls at ':'Passed source controls at ')+w+' x '+h);
}
