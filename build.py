from pathlib import Path
from html import escape
import json
import re

root = Path(__file__).parent / 'dist'
def read(name):
    return (root/name).read_text()

def write(name, text):
    (root/name).write_text(text)

def parse_history(name):
    sections = []
    for part in read(name).split('\n#\n'):
        title, image, *paragraphs = part.strip().splitlines()
        filename, caption = image[1:].split('|')
        sections.append((title, filename, caption, paragraphs))
    return sections

fiction = [
    (section['title'], section.get('image',''), section.get('caption',''), section['paragraphs'])
    for section in json.loads(read('clyde.json'))
]

articles = [
    dict(slug='bell',category='Local history',sections=parse_history('bell.txt'),pdf='bell.pdf',
         summary='A late-night question about a 1923 map leads to a borrowed schoolhouse, two gifts of land and a Sunday collection counted in eggs.',
         image='cover.jpg',sources=json.loads(read('sources.json'))),
    dict(slug='tracks',category='Local history',sections=parse_history('tracks.txt'),pdf='tracks.pdf',
         summary='Follow the rails from Cincinnati Junction to the hotels, storefronts and mineral springs of old Austell.',
         image='depot.jpg',sources=[
             ('City of Austell · City history','https://www.austellga.gov/HistoryOfAustell.aspx'),
             ('Cincinnati Junction · Newspaper clippings','https://www.cincinnatijunction.com/history'),
             ('Main Street in 1951 · New Georgia Encyclopedia','https://dlg.usg.edu/record/nge_ngen_austell'),
             ('National Register · Clarkdale','https://npgallery.nps.gov/AssetDetail/NRIS/87002134'),
             ('Cobb County · Clarkdale history','https://s3.amazonaws.com/cobbcounty.org.if-us-east-1/s3fs-public/2018-07/Clarkdale_Design_Guidelines.pdf#page=5'),
             ('Virtual Railfan · Austell live camera','https://www.youtube.com/watch?v=jadvKc988So'),
             ('USGS · Austell quadrangle, 1954','https://upload.wikimedia.org/wikipedia/commons/6/61/GA_Austell_244962_1954_24000_geo.pdf'),
             ('Cobb County aerial archive, 1955','https://dlg.usg.edu/record/gyca_gaphind_cobb-1955'),
             ('Broad Street · Georgia Archives','https://dlg.usg.edu/record/dlg_vang_cob537')]),
    dict(slug='before-seven',category='Short fiction',sections=fiction,pdf='before-seven.pdf',
         summary='Clyde has appointed himself the official welcome for Austell. His two children run the operation in secret. Squirrel, the family dog, has plans of his own.',
         image='welcome-5.jpeg',sources=[('Sanborn Map Company · Austell, sheet 2, January 1923','https://dlg.usg.edu/record/dlg_sanb_austell-1923')])
]
postcards = [('Depot',375),('Benscot-Lithia Springs Hotel',373),('H. G. Timmons and Son Drugstore',372)]
for a in articles:
    a['title'] = a['sections'][0][0]
    a['url'] = a['slug']+'.html'
    if a['slug'] in ('tracks','before-seven'):
        a['sources'] += [(name+' · Georgia Archives','https://dlg.usg.edu/record/dlg_vang_cob'+str(code)) for name,code in postcards]

index = []
for a in articles:
    index.append(dict(title=a['title'],url=a['url'],category=a['category'],text=' '.join(' '.join([title,caption,*pars]) for title,img,caption,pars in a['sections'])))
index.append(dict(title='The 1923 Sanborn maps',url='maps.html',category='Map room',text='insurance map railroad school depot church streets'))
index.append(dict(title='Austell Historical Atlas',url='atlas.html',category='Interactive map',text='downtown maps 1923 Sanborn 1955 Cobb Douglas aerial photography 2023 2024 satellite depot railroad Sweet Water school churches Methodist Christian Lithia Springs Hotel storefronts'))
write('search-index.js','const records = '+json.dumps(index,ensure_ascii=False)+';')

def page(filename,title,description,main):
    active='aria-current="page"'
    write(filename,f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Austell Through Time</title><meta name="description" content="{escape(description)}">
<link rel="stylesheet" href="journal.css"><script defer src="search-index.js"></script><script defer src="journal.js"></script></head>
<body><div class="frame"><header class="top"><a class="brand" href="index.html">Austell <i>Through</i> Time</a>
<nav aria-label="Main"><a href="index.html" {active if filename=="index.html" else ""}>Journal</a>
<a href="maps.html" {active if filename=="maps.html" else ""}>Map room</a><a href="atlas.html">Atlas</a><button data-open="about">About</button>
<button class="search" aria-label="Search the journal" data-open="search"><span class="glass"></span><span>Search</span></button></nav></header>
<main>{main}</main>
<footer><span>Austell Through Time &nbsp; / &nbsp; Cobb County, Georgia</span><a href="#top" onclick="window.scrollTo(0,0)">Back to top</a></footer></div>
<dialog id="about" aria-label="About the journal"><button class="close" aria-label="Close">×</button>
<h2>About the journal</h2><p>Austell Through Time began with Andy and Lauren looking at old photographs of a town they know. One question led to another. Where did the depot stand? Which church had the bell? Where did the children go to school?</p>
<p>These pages bring together local history, original records and fiction set on the same streets. The history pieces link to their sources. Clyde and his dog Squirrel live in the stories.</p><p>For personal reading. Image credits appear with each piece.</p></dialog>
<dialog id="search" aria-label="Search the journal"><button class="close" aria-label="Close">×</button><h2>Search the journal</h2>
<input type="search" id="query" placeholder="Try Sweetwater, eggs or Clyde" aria-label="Search stories and maps"><div id="results" aria-live="polite"></div></dialog>
<dialog id="light" aria-label="Image detail"><button class="close" aria-label="Close">×</button><img alt=""></dialog>
</body></html>'''.replace('<body>','<body id="top">'))

def tile(a):
    return f'''<article class="tile"><a href="{a['url']}" aria-label="{escape(a['title'])}"><img loading="lazy" src="{a['image']}" alt=""></a>
    <span class="tag">{a['category']}</span><h3><a href="{a['url']}">{a['title']}</a></h3><p>{a['summary']}</p></article>'''

def related(items,title):
    return f'<div class="sectionhead"><h2>{title}</h2></div><div class="tiles">'+''.join(map(tile,items))+'</div>'

lead=articles[0]
page('index.html','Journal','Stories, maps and photographs from Austell, Georgia.',f'''
<section class="feature"><a class="art" href="{lead['url']}" aria-label="Read the featured story"><img src="cover.jpg" alt="1923 town map with the school circled"><span class="circle"></span><img class="postcard" src="umc.jpg" alt="Austell First United Methodist Church"></a>
<div><span class="tag">Featured story</span><h1><a href="{lead['url']}">{lead['title']}</a></h1>
<p class="lede">{lead['summary']}</p><a class="cta" href="{lead['url']}">Read the story</a></div></section>
<section class="feature atlas-feature" aria-labelledby="atlas-title">
<a class="atlas-view" href="atlas.html" aria-label="Compare the depot on the 1923 Sanborn map and the 1955 Cobb aerial photograph">
<img src="atlas/jl.webp" width="1000" height="1000" loading="lazy" alt="">
<img src="atlas/sanborn.webp" width="3500" height="3500" loading="lazy" alt="">
<span>1923</span><span>1955</span>
</a>
<div><span class="tag">Interactive map</span><h2 id="atlas-title"><a href="atlas.html">Austell Historical Atlas</a></h2>
<p class="lede">Choose Depot to find the station between the tracks. Slide the 1923 map over a 1955 aerial photograph, then switch to 2023 to see what’s still there.</p>
<a class="cta" href="atlas.html">Explore the atlas</a></div>
</section>
{related(articles[1:],'More from the journal')}
<a href="maps.html" class="maplink"><div><h2>The map room</h2>Explore all five sheets of Austell’s 1923 fire insurance map.</div><span>Browse maps</span></a>''')

for a in articles:
    content = f'''<article><header class="intro"><span class="tag">{a['category']}</span><h1>{a['title']}</h1>
    <div class="links"><a href="{a['pdf']}" download>Download PDF</a> <a href="maps.html#{'two' if a['slug']!='bell' else 'four'}">Explore the map</a></div></header><div class="story">'''
    if a['slug']=='before-seven':
        links = [f'<a href="#chapter-{i}">{i}. {escape(section[0])}</a>' for i,section in enumerate(fiction[1:],1)]
        content += '<nav class="chapters" aria-label="Chapters">' + ''.join(links) + '</nav>'
    for i,(title,photo,caption,paragraphs) in enumerate(a['sections']):
        if i and title:
            content += f'<h2 id="chapter-{i}">{escape(title)}</h2>'
        if photo:
            content += f'''<figure><button data-photo="{photo}" aria-label="Enlarge image"><img src="{photo}" alt="{escape(caption)}"></button><figcaption>{escape(caption)}</figcaption></figure>'''
        for par in paragraphs:
            tag='blockquote' if a['slug']=='bell' and par.startswith('“') else 'p'
            content += f'<{tag}>{escape(par)}</{tag}>\n'
        if photo=='rail.jpg':
            content+='<p><a href="https://www.youtube.com/watch?v=jadvKc988So">Watch the junction live</a></p>'
    content+='<details class="sources" id="sources"><summary>Sources and image credits</summary>'
    for i,(label,url) in enumerate(a['sources']):
        prefix=f'{i+1}. ' if a['slug']=='bell' and i<11 else ''
        content+=f'<a href="{escape(url)}">{prefix}{escape(label)}</a>'
    content+='</details></div></article>'
    page(a['url'],a['title'],a['summary'],content+related([item for item in articles if item!=a],'Keep reading'))

page('maps.html','Map room','Explore the five 1923 Sanborn sheets.', '''
<header class="intro"><span class="tag">Map room</span><h1>Austell in 1923</h1><p>Start with the colored index, follow the tracks on sheet 2 or find the school and churches on sheet 4.</p>
<a class="cta" href="atlas.html">Compare downtown across time</a></header>
<section class="mapviewer"><div class="tabs">''' + ''.join(f'<a href="#{name}">Sheet {i+1}</a>' for i,name in enumerate(['one','two','three','four','five']))+'''
</div><div class="tools"><span id="mapname"></span><div><button id="minus" aria-label="Zoom out">−</button> <button id="fit" style="font-size:1rem">Fit</button> <button id="plus" aria-label="Zoom in">+</button></div><a id="full" href="one.jpg" target="_blank">Open image</a></div>
<div id="viewport" tabindex="0"><img id="sheet" src="one.jpg" alt="Sanborn map of Austell"></div>
<figcaption>Click to zoom, then scroll or drag to explore. Sanborn Map Company, January 1923. University of Georgia Libraries Map Collection, via the <a href="https://dlg.usg.edu/record/dlg_sanb_austell-1923">Digital Library of Georgia</a>.</figcaption></section>''')
