from pathlib import Path
from html import escape
import json
import hashlib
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
lithia = json.loads(read('lithia.json'))
articles.insert(0, dict(slug='lithia', category='Local history', pdf='lithia.pdf',
    image='lithia-old.jpg', summary=lithia['summary'],
    sources=[(t+' · '+n,u) for t,n,u in lithia['refs']],
    sections=[(section[0],'','',section[1:]) for section in lithia['parts']]))

def spring_figure(key):
    src, alt, caption = lithia['images'][key]
    return f'''<figure><button data-photo="{src}" aria-label="Enlarge image · {escape(alt)}"><img src="{src}" alt="{escape(alt)}"></button><figcaption>{escape(caption)}</figcaption></figure>'''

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


index.append(dict(title='Share Your Story',url='share.html',category='Contact',text='memories photographs corrections leads contributions email contact Andy Lauren'))
write('search-index.js','const records = '+json.dumps(index,ensure_ascii=False)+';')

tagline = '<strong>Every place has a story.</strong> These are Austell’s.'
domain = 'https://austellthroughtime.com/'
stories = '<a href="mailto:stories@austellthroughtime.com">stories@austellthroughtime.com</a>'
hello = '<a href="mailto:hello@austellthroughtime.com">hello@austellthroughtime.com</a>'
permission = 'Your email stays private. We’ll ask your permission before publishing your name, words or photographs.'
prompts = {
    'lithia': 'Did you play the old course? Where did you cross Bankhead? If you have a photograph of the springs or remember seeing Louise Suggs on Frog Rock, we’d love to hear from you.',
    'bell': 'Do you remember hearing the bell from Mulberry Street? Could you help us recognize the old school in a class photograph?',
    'tracks': 'If you stepped off the train in Austell, where did you go first? We’d love to hear the names you remember above the shop doors.'
}

def asset(name):
    version = hashlib.sha256((root/name).read_bytes()).hexdigest()[:12]
    return f'{name}?v={version}'

def page(filename,title,description,main):
    canonical = domain + ('' if filename=='index.html' else filename[:-5])
    image,alt = 'avatar.png','The Austell Through Time A monogram with railroad ties'
    if filename=='lithia.html':
        image,alt,_ = lithia['images']['old']
    kind = 'article' if any(a['url']==filename for a in articles) else 'website'
    extra = '<link rel="stylesheet" href="atlas/atlas.css"><script defer src="atlas/atlas.js"></script>' if filename=='atlas.html' else ''
    social=f'''<link rel="canonical" href="{canonical}"><link rel="icon" href="mark.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="avatar.png">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="Austell Through Time">
<meta property="og:title" content="{escape(title)}"><meta property="og:url" content="{canonical}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{domain}{image}"><meta property="og:image:alt" content="{escape(alt)}">
<meta name="twitter:card" content="{'summary_large_image' if filename=='lithia.html' else 'summary'}">'''
    active='aria-current="page"'
    write(filename,f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Austell Through Time</title><meta name="description" content="{escape(description)}">
{social}<link rel="stylesheet" href="{asset('journal.css')}"><script defer src="{asset('search-index.js')}"></script><script defer src="{asset('journal.js')}"></script>{extra}</head>
<body><div class="frame"><a class="skip" href="#main">Skip to content</a><header class="top"><div class="identity"><img src="mark.svg" width="48" height="48" alt=""><div><a class="brand" href="index.html">Austell <i>Through</i> Time</a><p>{tagline}</p></div></div>
<nav aria-label="Main"><a href="index.html" {active if filename=="index.html" else ""}>Journal</a>
<a href="maps.html" {active if filename=="maps.html" else ""}>Map room</a><a href="atlas.html" {active if filename=="atlas.html" else ""}>Atlas</a>
<a href="share.html" {active if filename=="share.html" else ""}>Share Your Story</a><button data-open="about">About</button>
<button class="search" aria-label="Search the journal" data-open="search"><span class="glass"></span><span>Search</span></button></nav></header>
<main id="main">{main}</main>
<footer><div><b>Austell Through Time</b> · Austell, Georgia<p>{tagline}</p></div>
<div><a href="share.html">Share Your Story</a><br>{hello}</div>
<div><button data-copy="{canonical}">Copy page link</button><br><a href="#top">Back to top</a></div></footer></div>
<dialog id="about" aria-label="About the journal"><button class="close" aria-label="Close">×</button>
<h2>About the journal</h2><p>We’re Andy and Lauren. Put an old photograph of Austell in front of us and pretty soon we’re trying to figure out where the photographer stood. Is that the church we pass on our walks? Where did the school go?</p>
<p>We follow those questions through maps, council minutes and the memories of people who were there. You’ll find sources and image credits with each history. Our short fiction gives Clyde and his dog Squirrel the run of the same streets.</p>
<p><a href="share.html">Share Your Story</a> or write to {hello} with a general question.</p><p>For personal reading.</p></dialog>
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
<section class="feature"><a class="art" href="{lead['url']}" aria-label="Read the featured story"><img src="lithia-course.webp" alt="The golf course west of Bankhead Highway in 1954"><img class="postcard" style="top:6%;bottom:auto;left:8%" src="lithia-old.jpg" alt="Original Bowden Lithia springhouse"></a>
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
    if a['slug']=='lithia':
        content = content.split('<div class="links">')[0]+'''<p>What do the disc golf baskets on Spring Street have to do with bottled water?</p>
        <div class="links"><a href="lithia.pdf" download>Download PDF</a><a href="#chapter-4">See the 1954 map</a><button data-copy="https://austellthroughtime.com/lithia">Copy story link</button></div></header><div class="story">'''
    if a['slug']=='before-seven':
        links = [f'<a href="#chapter-{i}">{i}. {escape(section[0])}</a>' for i,section in enumerate(fiction[1:],1)]
        content += '<nav class="chapters" aria-label="Chapters">' + ''.join(links) + '</nav>'
    for i,(title,photo,caption,paragraphs) in enumerate(a['sections']):
        if i and title:
            content += f'<h2 id="chapter-{i}">{escape(title)}</h2>'
        if photo:
            content += f'''<figure><button data-photo="{photo}" aria-label="Enlarge image · {escape(caption)}"><img src="{photo}" alt="{escape(caption)}"></button><figcaption>{escape(caption)}</figcaption></figure>'''
        if a['slug']=='lithia':
            if i==0: content+=spring_figure('old')
            if i==4: content+=spring_figure('map')
            for j,par in enumerate(paragraphs,1):
                tag='blockquote' if par.startswith('>') else 'p'
                content+=f'<{tag}>{escape(par.lstrip(">"))}</{tag}>'
                if i==1 and j==2: content+=spring_figure('working')
                if i==2 and j==1: content+=spring_figure('rail')
            continue
        for par in paragraphs:
            tag='blockquote' if a['slug']=='bell' and par.startswith('“') else 'p'
            content += f'<{tag}>{escape(par)}</{tag}>\n'
        if photo=='rail.jpg':
            content+='<p><a href="https://www.youtube.com/watch?v=jadvKc988So">Watch the junction live</a></p>'
    content+='<details class="sources" id="sources"><summary>Sources and image credits</summary>'
    for i,(label,url) in enumerate(a['sources']):
        prefix=f'{i+1}. ' if a['slug']=='bell' and i<11 else ''
        content+=f'<a href="{escape(url)}">{prefix}{escape(label)}</a>'
    content+='</details>'
    if a['slug'] in prompts:
        content+=f'''<aside class="invite"><h2><a href="share.html">Share Your Story</a></h2>
        <p>{prompts[a['slug']]}</p><p>Write to {stories}.</p><small>{permission}</small></aside>'''
    content+='</div></article>'
    page(a['url'],a['title'],a['summary'],content+related([item for item in articles if item!=a],'Keep reading'))

page('maps.html','Map room','Explore the five 1923 Sanborn sheets.', '''
<header class="intro"><span class="tag">Map room</span><h1>Austell in 1923</h1><p>Start with the colored index, follow the tracks on sheet 2 or find the school and churches on sheet 4.</p>
<a class="cta" href="atlas.html">Compare downtown across time</a></header>
<section class="mapviewer"><div class="tabs">''' + ''.join(f'<a href="#{name}">Sheet {i+1}</a>' for i,name in enumerate(['one','two','three','four','five']))+'''
</div><div class="tools"><span id="mapname"></span><div><button id="minus" aria-label="Zoom out">−</button> <button id="fit" style="font-size:1rem">Fit</button> <button id="plus" aria-label="Zoom in">+</button></div><a id="full" href="one.jpg" target="_blank">Open image</a></div>
<div id="viewport" tabindex="0"><img id="sheet" src="one.jpg" alt="Sanborn map of Austell"></div>
<figcaption>Click to zoom, then scroll or drag to explore. Sanborn Map Company, January 1923. University of Georgia Libraries Map Collection, via the <a href="https://dlg.usg.edu/record/dlg_sanb_austell-1923">Digital Library of Georgia</a>.</figcaption></section>''')

page('share.html','Share Your Story','Send a memory, photograph, correction or lead about Austell to Andy and Lauren.',f'''
<header class="intro"><span class="tag">Letters to the journal</span><h1>Share Your Story</h1>
<p>Sometimes the best part of an old photograph is on the back. A name in pencil. A street corner. A date somebody bothered to write down.</p></header>
<div class="story letters">
<div class="address">{stories}<button data-copy="stories@austellthroughtime.com">Copy email address</button></div>
<h2>What do you remember?</h2>
<p>Tell us about a place in Austell you’d like to visit again. What did you call it? Who was there? If all you have is a question, we’d love to hear that, too.</p>
<p>Sending a photograph? Include the back if there’s writing on it. Tell us who took it, who’s in it and about when, as best you know.</p>
<h2>Did we miss something?</h2>
<p>Send the story title and the detail you’d change. A newspaper clipping, a family memory or a lead on a record can help us follow up.</p>
<p>{permission} If we use something you send, we’ll agree with you on how to credit it.</p>
<p>For general questions, reach us at {hello}.</p><p>Andy and Lauren</p></div>''')

page('atlas.html','Downtown atlas','Find the public school on Sweet Water, follow the tracks and compare downtown Austell in 1923, 1955 and the 2020s.', (root.parent/'atlas-main.html').read_text())
