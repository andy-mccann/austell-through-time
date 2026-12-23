const select = selector => document.querySelector(selector);
function searchJournal(){
  const words = select('#query').value.toLowerCase().trim().split(/\s+/);
  const results = select('#results');
  results.replaceChildren();
  for(const record of records){
    const text = [record.category, record.title, record.text].join(' ').toLowerCase();
    if(!words.every(word => text.includes(word))) continue;
    const link = document.createElement('a');
    link.href = record.url;
    const category = document.createElement('span');
    category.className = 'tag';
    category.textContent = record.category;
    link.append(category, record.title);
    results.append(link);
  }
  if(!results.childElementCount) results.textContent = 'No matching stories. Try a different name or street.';
}
select('#query').oninput = searchJournal;
document.querySelectorAll('[data-open]').forEach(button => {
  button.onclick = () => {
    const panel = document.getElementById(button.dataset.open);
    panel.showModal();
    if(panel.id === 'search'){
      select('#query').focus();
      searchJournal();
    }
  };
});
document.querySelectorAll('dialog').forEach(panel => {
  panel.querySelector('.close').onclick = () => panel.close();
  panel.addEventListener('click', event => {
    if(event.target === panel) panel.close();
  });
});
const light = select('#light');
const photo = light.querySelector('img');
document.querySelectorAll('[data-photo]').forEach(button => {
  button.onclick = () => {
    photo.src = button.dataset.photo;
    photo.alt = button.querySelector('img').alt;
    photo.setAttribute("aria-label","Toggle image zoom · "+photo.alt);
    light.classList.remove('zoom');
    light.showModal();
    light.scrollTo(0,0);
  };
});
photo.onclick = event => {
  const x = event.offsetX/photo.width, y = event.offsetY/photo.height;
  light.classList.toggle('zoom');
  light.scrollTo(x*photo.width-innerWidth/2,y*photo.height-innerHeight/2);
};
if(select('#sheet')){
  const viewer = select('#viewport');
  const sheet = select('#sheet');
  const keys = ['one','two','three','four','five'];
  let scale = 1;
  function zoom(next,x=viewer.clientWidth/2,y=viewer.clientHeight/2){
    const left = (viewer.scrollLeft+x-sheet.offsetLeft+viewer.offsetLeft)/sheet.width;
    const top = (viewer.scrollTop+y)/sheet.height;
    scale = Math.max(1,Math.min(8,next));
    const ratio = sheet.naturalWidth/sheet.naturalHeight;
    const width = Math.min(viewer.clientWidth,viewer.clientHeight*ratio);
    sheet.style.width = width*scale+'px';
    viewer.scrollTo(left*sheet.width-x+sheet.offsetLeft-viewer.offsetLeft,top*sheet.height-y);
    sheet.style.cursor = scale===1?'zoom-in':'grab';
  }
  function showSheet(){
    let index = keys.indexOf(location.hash.slice(1));
    if(index<0) index=0;
    document.querySelectorAll('.tabs a').forEach((link,i) => link.classList.toggle('active',i===index));
    select('#mapname').textContent = 'Sheet '+(index+1)+' of 5';
    sheet.alt = 'Austell in January 1923, sheet '+(index+1);
    sheet.onload = () => zoom(1);
    sheet.src = keys[index]+'.jpg';
    select('#full').href = sheet.src;
    if(sheet.complete && sheet.naturalWidth) zoom(1);
  }
  select('#plus').onclick = () => zoom(scale*1.6);
  select('#minus').onclick = () => zoom(scale/1.6);
  select('#fit').onclick = () => zoom(1);
  sheet.draggable = false;
  let drag;
  sheet.onpointerdown = e => {
    if(e.pointerType !== 'mouse') return;
    sheet.setPointerCapture(e.pointerId);
    drag = {x:e.clientX,y:e.clientY,left:viewer.scrollLeft,top:viewer.scrollTop};
  };
  sheet.onpointermove = e => {
    if(!drag || drag.done) return;
    viewer.scrollTo(drag.left-e.clientX+drag.x,drag.top-e.clientY+drag.y);
  };
  sheet.onpointercancel = () => {drag=null};
  sheet.onpointerup = e => {
    if(drag && Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>4) drag.moved=true;
  };
  sheet.onclick = e => {
    const moved=drag?.moved;
    drag=null;
    if(moved) return;
    const bounds=viewer.getBoundingClientRect();
    zoom(scale>=8?1:scale*2,e.clientX-bounds.left,e.clientY-bounds.top);
  };
  sheet.addEventListener('lostpointercapture',()=>{if(drag) drag.done=true});
  window.addEventListener('hashchange',showSheet);
  window.addEventListener('resize',()=>zoom(scale));
  showSheet();
}
document.querySelectorAll('[data-copy]').forEach(button => {
  const label = button.textContent;
  button.setAttribute('aria-live','polite');
  button.onclick = async () => {
    const value = button.dataset.copy;
    try {
      await navigator.clipboard.writeText(value);
      button.textContent = 'Copied!';
      setTimeout(() => { button.textContent = label; }, 2200);
    } catch {
      window.prompt(label, value);
    }
  };
});
photo.tabIndex = 0;
photo.setAttribute('role','button');
photo.setAttribute('aria-label','Toggle image zoom');
photo.onkeydown = event => {
  if(event.key === 'Enter' || event.key === ' '){
    event.preventDefault();
    light.classList.toggle('zoom');
    light.scrollTo((light.scrollWidth-light.clientWidth)/2,(light.scrollHeight-light.clientHeight)/2);
  }
};
