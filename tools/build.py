#!/usr/bin/env python3
"""SidEra Labs static site builder. No third-party dependencies (Python 3.8+).

Reads  src/pages/**/*.html   (a small front-matter block, then an HTML body)
Reads  data/projects.json    (verified public projects only)
Writes index.html, <section>/index.html, 404.html, sitemap.xml, robots.txt,
       manifest.webmanifest, llms.txt   into the project root.

Run from anywhere:  python3 tools/build.py
"""
import json, math, os, re, sys, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src', 'pages')
BASE = 'https://sidera-labs-hq.github.io/'
GITHUB_ORG = 'https://github.com/SidEra-Labs-HQ'
SITE = 'SidEra Labs'
TAGLINE = 'Engineering the Next Era of Intelligence.'
# Footer year comes from the build date. Set SIDERA_BUILD_DATE=YYYY-MM-DD for a reproducible build.
BUILD_DATE = os.environ.get('SIDERA_BUILD_DATE', date.today().isoformat())
YEAR = int(BUILD_DATE[:4])

NAV = [('Home', ''), ('About', 'about/'), ('Research', 'research/'),
       ('Projects', 'projects/'), ('Insights', 'insights/'), ('Contribute', 'contribute/'), ('Contact', 'contact/')]
CONTRIBUTING = 'https://github.com/SidEra-Labs-HQ/.github/blob/main/CONTRIBUTING.md'

AREAS = [
    dict(n=1, slug='ai-intelligent-systems', title='Artificial Intelligence and Intelligent Systems',
         short='Intelligent Systems', img='ai-intelligent-systems.svg',
         blurb='How learned models behave inside real systems, and how to tell when they can be trusted.'),
    dict(n=2, slug='software-infrastructure', title='Software Engineering and Developer Infrastructure',
         short='Software & Infrastructure', img='software-infrastructure.svg',
         blurb='The build, test and release machinery that decides whether good ideas survive contact with production.'),
    dict(n=3, slug='agent-systems', title='Agent Systems and Intelligent Automation',
         short='Agents & Automation', img='agent-systems.svg',
         blurb='Software that observes, decides and acts in loops, and the controls that keep those loops safe.'),
    dict(n=4, slug='advanced-computing', title='Advanced Computing',
         short='Advanced Computing', img='advanced-computing.svg',
         blurb='Where hardware shape, memory and precision decide what is practical to compute.'),
    dict(n=5, slug='robotics-hardware', title='Robotics and Hardware-Integrated Engineering',
         short='Robotics & Hardware', img='robotics-hardware.svg',
         blurb='Software that has to meet sensors, motors, timing and physics.'),
    dict(n=6, slug='applied-experimental', title='Applied and Experimental Research',
         short='Applied & Experimental', img='applied-experimental.svg',
         blurb='Small, well-posed experiments that turn a hunch into evidence or a clear negative result.'),
]

def esc(s): return html.escape(s, quote=True)

def parse(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    if not m: sys.exit('missing front matter: ' + path)
    meta = {}
    for line in m.group(1).split('\n'):
        if ':' in line:
            k, v = line.split(':', 1); meta[k.strip()] = v.strip()
    return meta, m.group(2)

def orbit(root):
    cx, cy = 300, 280
    def pt(rx, ry, rot, t):
        a, r = math.radians(t), math.radians(rot)
        x, y = rx * math.cos(a), ry * math.sin(a)
        return cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)
    A = (275, 112, -22); B = (235, 165, 34)
    place = {1: (A, 20), 3: (A, 140), 5: (A, 260), 2: (B, 20), 4: (B, 140), 6: (B, 260)}
    s = ['<svg class="orbit" viewBox="0 0 600 560" role="group" aria-labelledby="orbit-t" focusable="false">',
         '<title id="orbit-t">Six areas of interest arranged on two orbits around the SidEra Labs mark. Numbered nodes link to the Research page; the list beneath the figure gives the same links.</title>',
         f'<line class="axis" x1="20" y1="{cy}" x2="580" y2="{cy}"/><line class="axis" x1="{cx}" y1="20" x2="{cx}" y2="540"/>',
         f'<ellipse class="ring" cx="{cx}" cy="{cy}" rx="{A[0]}" ry="{A[1]}" transform="rotate({A[2]} {cx} {cy})"/>',
         f'<ellipse class="ring hi" cx="{cx}" cy="{cy}" rx="{B[0]}" ry="{B[1]}" transform="rotate({B[2]} {cx} {cy})"/>',
         f'<circle class="ring" cx="{cx}" cy="{cy}" r="86" style="animation:none;stroke-dasharray:none;stroke-dashoffset:0"/>',
         f'<image href="{root}assets/brand/sidera-mark-192.png" x="{cx-64}" y="{cy-64}" width="128" height="128" alt=""/>']
    for t in (60, 110, 230, 300, 340):
        x, y = pt(*A, t); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#9CA3AF"/>')
    for t in (20, 140, 250, 290):
        x, y = pt(*B, t); s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#9CA3AF"/>')
    for a in AREAS:
        el, t = place[a['n']]; x, y = pt(*el, t)
        s.append(f'<a class="node" data-node="{a["n"]}" href="{root}research/#{a["slug"]}" tabindex="-1" aria-hidden="true">'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="25"/><text x="{x:.1f}" y="{y+5.5:.1f}">{a["n"]}</text></a>')
    s.append('</svg>')
    return '\n'.join(s)

def legend(root):
    li = ''.join(f'<li><a data-node="{a["n"]}" href="{root}research/#{a["slug"]}"><span aria-hidden="true">{a["n"]:02d}</span>{esc(a["short"])}</a></li>' for a in AREAS)
    return f'<ul class="legend" aria-label="Areas of interest">{li}</ul>'

def areas_index(root):
    out = ['<ol class="index">']
    for a in AREAS:
        out.append(f'''<li><div class="row">
<span class="n" aria-hidden="true">{a['n']:02d}</span>
<div><h3><a href="{root}research/#{a['slug']}">{esc(a['title'])}</a></h3><p>{esc(a['blurb'])}</p>
<span class="meta"><span class="chip explore">Exploratory</span></span></div>
<img src="{root}assets/illustrations/{a['img']}" alt="" width="320" height="240" loading="lazy" decoding="async">
</div></li>''')
    out.append('</ol>')
    return '\n'.join(out)

def load_projects():
    p = os.path.join(ROOT, 'data', 'projects.json')
    return json.load(open(p, encoding='utf-8'))

def projects_block(root, compact=False):
    items = load_projects()
    if not items:
        return '<p>No verified public projects are listed yet.</p>'
    out = ['<div class="project-grid">']
    for it in items:
        i = esc(it['id'])
        icon = ''
        if it.get('icon'):
            src = esc(it['icon'])
            src2 = esc(it.get('icon_2x', it['icon']))
            icon = f'<img class="project-icon only-light" src="{root}{src}" srcset="{root}{src} 1x, {root}{src2} 2x" width="48" height="48" alt="">'
            if it.get('icon_dark'):
                d1, d2 = esc(it['icon_dark']), esc(it.get('icon_dark_2x', it['icon_dark']))
                icon += f'<img class="project-icon only-dark" src="{root}{d1}" srcset="{root}{d1} 1x, {root}{d2} 2x" width="48" height="48" alt="">'
        out.append(f'''<article class="project" aria-labelledby="proj-{i}">
<div class="project-top"><p class="label">{esc(it['category'])}</p><p class="project-status"><span class="dot" aria-hidden="true"></span><span class="sr">Status: </span>{esc(it['status'])}</p></div>
<div class="project-name">{icon}<h3 id="proj-{i}"><a href="{root}projects/{i}/">{esc(it['name'])}</a></h3></div>
<p class="project-domain"><a class="ext" href="{esc(it['url'])}">{esc(it['domain'])}</a></p>
<p class="project-desc">{esc(it['description'])}</p>
<dl class="project-meta"><div><dt>Platform</dt><dd>{esc(it['platform'])}</dd></div>
<div><dt>Source</dt><dd><a class="ext" href="{esc(it['repo'])}">View repository<span class="sr"> for {esc(it['name'])} on GitHub</span></a></dd></div></dl>
<p class="more-link"><a href="{root}projects/{i}/">About {esc(it['name'])}<span class="sr">: features, install and limits</span> <span aria-hidden="true">&rarr;</span></a></p>
</article>''')
    out.append('</div>')
    return '\n'.join(out)

def load_issues():
    p = os.path.join(ROOT, 'data', 'starter_issues.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []

def issue_filter(repo, label):
    return f"{repo}/issues?q=is%3Aissue+is%3Aopen+label%3A%22{label.replace(' ', '+')}%22"

def issue_items(repo):
    """Starter issues filed for one repository, as list items."""
    out = []
    for x in load_issues():
        if x['repo'] != repo: continue
        tag = 'Good first issue' if 'good first issue' in x['labels'] else 'Help wanted' if 'help wanted' in x['labels'] else ''
        out.append(f'<li><a class="ext" href="{esc(x["url"])}">{esc(x["title"])}</a>'
                   + (f' <span class="label">{tag}</span>' if tag else '') + '</li>')
    return ''.join(out)

def contribute_block(root):
    """One panel per project: its starter issues and where to find more."""
    out = ['<div class="project-grid">']
    for it in load_projects():
        i, repo = esc(it['id']), it['repo']
        items = issue_items(repo)
        out.append(f'''<article class="project" aria-labelledby="help-{i}">
<div class="project-top"><p class="label">{esc(it.get('language', ''))}</p><p class="project-status">{esc(it.get('license', 'MIT'))} licence</p></div>
<div class="project-name"><h3 id="help-{i}"><a href="{root}projects/{i}/#help-{i}">{esc(it['name'])}</a></h3></div>
<p class="project-desc">{esc(it['description'])}</p>
{f'<ul class="issue-list">{items}</ul>' if items else ''}
<p class="more-link"><a class="ext" href="{esc(issue_filter(repo, 'good first issue'))}">Good first issues<span class="sr"> in {esc(it['name'])}</span></a> &middot; <a class="ext" href="{esc(issue_filter(repo, 'help wanted'))}">Help wanted<span class="sr"> in {esc(it['name'])}</span></a> &middot; <a class="ext" href="{esc(repo)}/issues">All issues<span class="sr"> in {esc(it['name'])}</span></a></p>
</article>''')
    out.append('</div>')
    return '\n'.join(out)

def project_meta(it):
    """Front matter for a generated project page, with SoftwareApplication structured data."""
    url = BASE + f"projects/{it['id']}/"
    links = [u for _, u in it.get('links', [])]
    app = {'@type': 'SoftwareApplication', '@id': url + '#software', 'name': it['name'], 'url': url,
           'description': it.get('summary', it['description']), 'applicationCategory': 'DeveloperApplication',
           'operatingSystem': it['platform'], 'softwareVersion': it.get('version', ''),
           'license': f"https://opensource.org/licenses/{it.get('license', 'MIT')}",
           'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
           'author': {'@id': BASE + '#organization'}, 'publisher': {'@id': BASE + '#organization'},
           'keywords': it.get('keywords', ''), 'sameAs': links,
           'image': BASE + it.get('icon_2x', it.get('icon', 'assets/brand/sidera-mark-512.png'))}
    if it.get('language'):
        app['programmingLanguage'] = it['language']
    return {'type': 'project', 'path': f"projects/{it['id']}/", 'title': it.get('headline', it['name']),
            'crumb': it['name'], 'h1': it.get('headline', it['name']),
            'description': it.get('summary', it['description']), 'app': app}

def project_body(it):
    """The page for one project: what it does, how to install it, its limits and where to find it."""
    name, i = esc(it['name']), esc(it['id'])
    icon = ''
    if it.get('icon'):
        icon = (f'<img class="project-icon only-light" src="{{{{root}}}}{esc(it["icon_2x"])}" width="64" height="64" alt="">'
                f'<img class="project-icon only-dark" src="{{{{root}}}}{esc(it.get("icon_dark_2x", it["icon_2x"]))}" width="64" height="64" alt="">')
    head = it['name']
    intro = ''.join(f'<p>{esc(t)}</p>' for t in it.get('intro', [it['description']]))
    feats = ''.join(f'<li><strong>{esc(a)}.</strong> {esc(b)}</li>' for a, b in it.get('features', []))
    inst = ''.join(f'<h3>{esc(a)}</h3><pre><code>{esc(b)}</code></pre>' for a, b in it.get('install', []))
    lims = ''.join(f'<li>{esc(t)}</li>' for t in it.get('limits', []))
    links = ''.join(f'<li><a class="ext" href="{esc(u)}">{esc(a)}</a></li>' for a, u in it.get('links', []))
    facts = ''.join(f'<tr><th scope="row">{k}</th><td>{esc(v)}</td></tr>' for k, v in
                    [('Status', it['status']), ('Category', it['category']), ('Version', it.get('version', '')),
                     ('Platform', it['platform']), ('Language', it.get('language', '')), ('License', it.get('license', ''))] if v)
    return f'''<div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="{{{{root}}}}">Home</a></li><li><a href="{{{{root}}}}projects/">Projects</a></li><li aria-current="page">{name}</li></ol></nav>
<header class="page-head" style="border:0;padding-bottom:var(--s5)">
<p class="label"><b>{esc(it['category'])}</b></p>
<div class="project-name">{icon}<h1>{esc(head)}</h1></div>
<p class="lede">{esc(it.get('summary', it['description']))}</p>
<div class="actions"><a class="btn" href="{esc(it['repo'])}">View {name} on GitHub <span class="arr" aria-hidden="true">&rarr;</span></a></div>
</header>
</div>
<section class="section" style="padding-top:var(--s4)" aria-labelledby="what-{i}">
<div class="wrap"><div class="two"><div class="prose">
<h2 id="what-{i}" style="margin-top:0">What it does</h2>{intro}
<ul>{feats}</ul>
<h2 id="install-{i}">Install</h2>{inst}
<h2 id="limits-{i}">Limits</h2><p>{name} is an early {esc(it['status'].lower())}. Be aware that:</p><ul>{lims}</ul>
<h2 id="help-{i}">Help build {name}</h2>
<p>{name} is free and open source under the {esc(it.get('license', 'MIT'))} licence, and contributions are welcome: bug reports, fixes, features, tests and docs. Any of the limits above is fair game. These issues are a good place to start:</p>
<ul>{issue_items(it['repo'])}
<li><a class="ext" href="{esc(issue_filter(it['repo'], 'good first issue'))}">All good first issues for {name}</a></li>
<li><a class="ext" href="{esc(it['repo'])}/issues/new/choose">Report a bug or suggest a feature</a></li></ul>
<p>Read the <a class="ext" href="{CONTRIBUTING}">contributing guide</a> before your first pull request, or see <a href="{{{{root}}}}contribute/">how to contribute</a> to any SidEra Labs project.</p>
</div>
<aside aria-labelledby="facts-{i}"><h2 id="facts-{i}" class="label" style="margin:0 0 var(--s3)">At a glance</h2>
<div class="table-scroll"><table class="kv"><tbody>{facts}</tbody></table></div>
<h2 class="label" id="links-{i}" style="margin:var(--s5) 0 var(--s3)">Links</h2><div class="prose"><ul aria-labelledby="links-{i}">{links}
<li><a href="{{{{root}}}}projects/">All SidEra Labs projects</a></li></ul></div>
</aside></div></div>
</section>'''

def posts_list(root, articles):
    out = ['<ul class="post-list">']
    for m in articles:
        out.append(f'''<li><a class="post" href="{root}{m['path']}">
<span class="label">{esc(m['topic'])}<br>{esc(m['reading'])} read</span>
<span><h3>{esc(m['h1'])}</h3><p>{esc(m['description'])}</p></span>
<span class="arr" aria-hidden="true">&rarr;</span></a></li>''')
    out.append('</ul>')
    return '\n'.join(out)
def jsonld(meta, url, crumbs):
    org = {'@type': 'Organization', '@id': BASE + '#organization', 'name': SITE, 'url': BASE,
           'logo': {'@type': 'ImageObject', 'url': BASE + 'assets/brand/sidera-mark-512.png', 'width': 512, 'height': 512},
           'description': 'SidEra Labs is an independent engineering and research initiative exploring artificial intelligence, software engineering, agent systems, advanced computing and robotics.',
           'slogan': TAGLINE, 'sameAs': [GITHUB_ORG]}
    site = {'@type': 'WebSite', '@id': BASE + '#website', 'url': BASE, 'name': SITE, 'inLanguage': 'en',
            'publisher': {'@id': BASE + '#organization'}}
    graph = []
    t = meta.get('type', 'page')
    if t == 'home':
        graph += [org, site]
    page = {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': meta['title'],
            'description': meta['description'], 'inLanguage': 'en', 'isPartOf': {'@id': BASE + '#website'},
            'publisher': {'@id': BASE + '#organization'}}
    if t == 'about': page['@type'] = 'AboutPage'
    if t == 'contact': page['@type'] = 'ContactPage'
    if t == 'article':
        art = {'@type': 'Article', '@id': url + '#article', 'headline': meta['h1'], 'description': meta['description'],
               'mainEntityOfPage': {'@id': url + '#webpage'}, 'inLanguage': 'en',
               'author': {'@id': BASE + '#organization'}, 'publisher': {'@id': BASE + '#organization'},
               'image': BASE + 'assets/images/og-sidera-labs.png', 'articleSection': meta.get('topic', '')}
        graph.append(art)
    if meta.get('path') == 'projects/':
        page['mainEntity'] = {'@type': 'ItemList', 'name': 'SidEra Labs projects', 'itemListElement': [
            {'@type': 'ListItem', 'position': n + 1, 'url': BASE + f"projects/{it['id']}/", 'name': it['name']}
            for n, it in enumerate(load_projects())]}
    if t == 'project' and meta.get('app'):
        graph.append(meta['app'])
        page['mainEntity'] = {'@id': meta['app']['@id']}
    graph.append(page)
    if crumbs:
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    if t != 'home':
        graph.append({'@id': BASE + '#organization', '@type': 'Organization', 'name': SITE, 'url': BASE})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)

def layout(meta, body, root, url, nav_key, crumbs, noindex=False):
    title = meta['title']
    full_title = title if meta.get('type') == 'home' else f'{title} | {SITE}'
    og_img = BASE + 'assets/images/og-sidera-labs.png'
    nav = ''.join(
        f'<li><a href="{root}{p}"{" aria-current=page" if p == nav_key else ""}>{n}</a></li>' for n, p in NAV)
    robots = 'noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1'
    og_type = 'article' if meta.get('type') == 'article' else 'website'
    gsv = ('<meta name="google-site-verification" content="L3Aql-cjZYm9kjBsfjBm2AND7cjTwUi-mxOZi4SjH-U" />\n'
           if meta.get('type') == 'home' else '')
    ld = '' if noindex else f'<script type="application/ld+json">\n{jsonld(meta, url, crumbs)}\n</script>'
    ogurl = '' if noindex else f'<meta property="og:url" content="{url}">'
    canon = '' if noindex else f'<link rel="canonical" href="{url}">'
    return f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(meta['description'])}">
{canon}
<meta name="robots" content="{robots}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B0F17" media="(prefers-color-scheme: dark)">
<script>try{{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="preload" href="{root}assets/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/ibm-plex-sans-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}css/site.css">{gsv}<meta property="og:site_name" content="{SITE}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(meta['description'])}">
{ogurl}
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="SidEra Labs mark beside the line: Engineering the Next Era of Intelligence.">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(full_title)}">
<meta name="twitter:description" content="{esc(meta['description'])}">
<meta name="twitter:image" content="{og_img}">
<meta name="twitter:image:alt" content="SidEra Labs mark beside the line: Engineering the Next Era of Intelligence.">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="wrap bar">
<a class="brand" href="{root}" aria-label="SidEra Labs, home"><img src="{root}assets/brand/sidera-mark-96.png" width="40" height="40" alt=""><span>SidEra <i>Labs</i></span></a>
<div class="bar-tools"><button class="theme-btn" type="button" aria-label="Switch colour theme" title="Switch colour theme"><svg class="i-sun" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.3M12 19.2v2.3M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.3M19.2 12h2.3M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/></svg><svg class="i-moon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M20.3 14.6A8.5 8.5 0 0 1 9.4 3.7a8.5 8.5 0 1 0 10.9 10.9z"/></svg></button><button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav"><span class="bars" aria-hidden="true"></span>Menu</button>
</div>
<nav class="nav" id="site-nav" aria-label="Primary"><ul>{nav}</ul></nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<div class="foot">
<div>
<a class="brand" href="{root}" aria-label="SidEra Labs, home"><img src="{root}assets/brand/sidera-mark-96.png" width="40" height="40" alt=""><span>SidEra <i>Labs</i></span></a>
<p style="margin-top:1rem">An independent engineering and research initiative exploring intelligent systems, software, agents, advanced computing and robotics.</p>
<p class="label" style="margin:0">{TAGLINE}</p>
</div>
<nav aria-label="Footer"><h2>Pages</h2><ul>{''.join(f'<li><a href="{root}{p}">{n}</a></li>' for n, p in NAV)}</ul></nav>
<div><h2>Elsewhere</h2><ul>
<li><a class="ext" href="{GITHUB_ORG}">GitHub organization</a></li>
<li><a href="{root}contact/">How to reach us</a></li>
<li><a href="{root}about/#site-notes">Accessibility and site notes</a></li>
<li><a href="{root}sitemap.xml">Sitemap</a></li>
</ul></div>
</div>
<div class="legal"><p>&copy; {YEAR} SidEra Labs</p></div>
</div>
</footer>
<script src="{root}js/site.js" defer></script>
</body>
</html>
'''

def render(rel=None, meta=None, body=None):
    if rel is not None:
        meta, body = parse(os.path.join(SRC, rel))
    path = meta['path']                      # e.g. '' or 'about/'
    depth = len([p for p in path.split('/') if p])
    root = '/' if meta.get('type') == 'notfound' else '../' * depth
    root_disp = root if root else './'
    if root == '': root_disp = './'
    url = BASE + path
    arts = [parse(os.path.join(dp, f))[0] for dp, _, fs in os.walk(os.path.join(SRC, 'insights')) for f in fs if f.endswith('.html')]
    arts = sorted([m for m in arts if m.get('type') == 'article'], key=lambda m: int(m.get('order', 99)))
    ph = {'{{root}}': root_disp, '{{orbit}}': orbit(root_disp), '{{legend}}': legend(root_disp),
          '{{areas_index}}': areas_index(root_disp), '{{projects}}': projects_block(root_disp),
          '{{posts}}': posts_list(root_disp, arts), '{{year}}': str(YEAR), '{{github}}': GITHUB_ORG,
          '{{contribute}}': contribute_block(root_disp), '{{contributing}}': CONTRIBUTING}
    for k, v in ph.items(): body = body.replace(k, v)
    crumbs = [('Home', BASE)]
    if path:
        if path.startswith('insights/') and path != 'insights/':
            crumbs += [('Insights', BASE + 'insights/'), (meta.get('h1', meta['title']), url)]
        elif path.startswith('projects/') and path != 'projects/':
            crumbs += [('Projects', BASE + 'projects/'), (meta.get('crumb', meta['title']), url)]
        else:
            crumbs += [(meta.get('crumb', meta['title']), url)]
    else:
        crumbs = []
    nav_key = path.split('/')[0] + '/' if path else ''
    if meta.get('type') == 'notfound': nav_key = '__none__'
    out = layout(meta, body, root_disp, url, nav_key, crumbs, noindex=meta.get('type') == 'notfound')
    dest = os.path.join(ROOT, path, 'index.html') if meta.get('type') != 'notfound' else os.path.join(ROOT, '404.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(out)
    return meta

def main():
    metas = []
    for dp, _, fs in os.walk(SRC):
        for f in sorted(fs):
            if f.endswith('.html'):
                metas.append(render(os.path.relpath(os.path.join(dp, f), SRC)))
    for it in load_projects():
        metas.append(render(meta=project_meta(it), body=project_body(it)))
    urls = sorted([m for m in metas if m.get('type') != 'notfound'], key=lambda m: (m['path'].count('/'), m['path']))
    # No <lastmod>: per-page modification dates are not tracked, and a build date would misstate them.
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for m in urls:
        sm.append(f'  <url><loc>{BASE}{m["path"]}</loc></url>')
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(
        f'# {SITE}: all public pages may be crawled.\nUser-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
    manifest = {'name': SITE, 'short_name': SITE, 'description': TAGLINE, 'start_url': './', 'scope': './',
                'display': 'browser', 'background_color': '#FFFFFF', 'theme_color': '#FFFFFF',
                'icons': [{'src': 'assets/icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                          {'src': 'assets/icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                          {'src': 'assets/icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}
    open(os.path.join(ROOT, 'manifest.webmanifest'), 'w').write(json.dumps(manifest, indent=2) + '\n')
    ll = [f'# {SITE}', '', f'> {TAGLINE} SidEra Labs is an independent engineering and research initiative. This file is an experimental, optional summary for tools that read it; it is not a ranking signal and the HTML pages are the source of truth.', '', '## Pages']
    for m in urls:
        ll.append(f'- [{m.get("h1", m["title"])}]({BASE}{m["path"]}): {m["description"]}')
    ll += ['', '## Elsewhere', f'- [GitHub organization]({GITHUB_ORG})']
    open(os.path.join(ROOT, 'llms.txt'), 'w').write('\n'.join(ll) + '\n')
    print(f'built {len(metas)} pages, {len(urls)} in sitemap')

if __name__ == '__main__':
    main()
