import csv,html,json,os,shutil,sys
from datetime import date
from data import P
H=html.escape
URL='https://promisedvsdelivered.samsingh.net/'
OUT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')); os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs(OUT,exist_ok=True)
TODAY=date(2026,12,30); A0=date(2024,5,1); A1=date(2027,1,31)
D=date.fromisoformat
def x(d): return round(max(0,min(100,(d-A0).days/(A1-A0).days*100)),2)
M="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def nice(d): d=D(d); return f"{M[d.month-1]} {d.day}, {d.year}"
G=[("on","opened on time","On time","Opened by the first date given."),("late","opened late","Late","Opened, but after the first date given."),("wait","not there yet","Not there yet","Not fully open, as far as public records show. Six of these had until December 31, 2026."),("drop","dropped or paused","Dropped or paused","The company that made the promise walked away or stopped.")]
cnt={k:sum(p['status']==k for p in P) for k,*_ in G}
due_now=sum(p['status']=='wait' and p['due']=='2026-12-31' for p in P)
word={6:'Six',7:'Seven',5:'Five'}
G[2]=(*G[2][:3],f"Not fully open, as far as public records show. {word[due_now]} of these had until December 31, 2026.")
STAGE={'barber':3,'prometheus':6,'uae':0,'fermi':'n','cloudburst':'n','datacity':'n'}
def bld(s,id):
    st=STAGE.get(id)
    def win(lit): return ''.join(f'<path class="{"w" if r>=8-lit else "dk"}" d="M8 {24+r*12}h6v7H8zM18 {24+r*12}h6v7h-6zM28 {24+r*12}h6v7h-6z"/>' for r in range(8))
    full='<path class="b" d="M4 16h34v104H4z"/>'
    if s=='on': b=full+win(8)
    elif s=='late': b=full+win(8)+'<circle class="ck" cx="35" cy="15" r="9"/><path class="hd" d="M35 9v6h4"/>'
    elif s=='wait' and st=='n': b='<path class="em" d="M5 17h32v102H5z"/><path class="b" d="M4 116h34v4H4z"/>'
    elif s=='wait' and st is not None: b=full+win(st)
    elif s=='wait': b='<path class="b" d="M4 84h34v36H4z"/><path class="fr" d="M5 84V38M21 84V38M37 84V38M5 69h32M5 54h32M5 39h32"/><path class="cr" d="M27 39V7M11 10h29M16 10v10"/>'
    else: b='<path class="em" d="M5 17h32v102H5z"/><path class="xx" d="M14 61l14 14M28 61l-14 14"/>'
    return f'<svg viewBox="0 0 42 120" aria-hidden="true">{b}</svg>'
def src(l): return f'<a href="{H(l[1])}" rel="noopener noreferrer" target="_blank">{H(l[0])}</a>'
def row(p):
    sd,dd=D(p['said']),D(p['due']); od=D(p['open']) if p['open'] else None
    t=f'<i class="wt" style="left:{x(sd)}%;width:{round(x(dd)-x(sd),2)}%"></i>'
    if p['status']=='late': t+=f'<i class="lt" style="left:{x(dd)}%;width:{round(x(od)-x(dd),2)}%"></i>'
    if p['status']=='wait' and dd<TODAY: t+=f'<i class="lt op" style="left:{x(dd)}%;width:{round(x(TODAY)-x(dd),2)}%"></i>'
    t+=f'<i class="due" style="left:{x(dd)}%"></i>'
    if od: t+=f'<i class="{"end" if p["status"]=="drop" else "opn"}" style="left:{x(od)}%"></i>'
    note=f'<p class="note">{H(p["note"])}</p>' if p['note'] else ''
    return f'''<details id="{p['id']}" data-c="{H('|'.join(p['cos']))}"><summary><span class="nm"><b>{H(p['name'])}</b><small>{H(p['who'])}</small></span><span class="tk" aria-hidden="true">{t}</span><span class="rs"><b>{H(p['result'])}</b><small>Promised for {H(p['duew'])}</small></span></summary>
<div class="more"><div><h4>What was promised</h4><p>{H(p['words'])}</p><p class="src">{H(p['size'])}, {H(p['place'])}. Source: {src(p['s1'])}</p></div><div><h4>What happened</h4><p>{H(p['happened'])}</p>{note}<p class="src">Source: {', '.join(src(s) for s in p['s2'])}</p></div></div></details>'''
order=sorted(P,key=lambda p:(p['due'],p['said']))
sub=f'<small>{due_now} had until Dec 31, 2026</small>'
sky=''.join(f'<div class="lot {k}" style="--n:{cnt[k]}"><div class="row">'+''.join(f'<a href="#{p["id"]}" title="{H(p["name"])}: {H(p["result"])}" aria-label="{H(p["name"])}: {H(p["result"])}">{bld(k,p["id"])}</a>' for p in order if p['status']==k)+f'</div><p><b>{cnt[k]}</b> {H(t)}{sub if k=='wait' else ''}</p></div>' for k,t,*_ in G)
yrs=''.join(f'<span style="left:{x(D(d))}%">{l}</span>' for d,l in [("2025-01-01","2025"),("2026-01-01","2026"),("2027-01-01","2027")])
groups=''.join(f'<section class="grp {k}" data-s="{k}"><header><h3>{H(l)} <span>{cnt[k]}</span></h3><p>{H(e)}</p></header>'+''.join(row(p) for p in order if p['status']==k)+'</section>' for k,_,l,e in G)
cos=[c for c in ["OpenAI","Anthropic","Amazon","CoreWeave","Fluidstack","Meta","Oracle","SoftBank","xAI"]]
opts=''.join(f'<option>{c}</option>' for c in cos)
oa=[p for p in P if 'OpenAI' in p['cos']]; assert cnt=={'on':6,'late':6,'wait':10,'drop':4} and due_now==6 and len(oa)==7 and sum(p['status']=='on' for p in oa)==1 and sum(p['status']=='drop' for p in oa)==3
HEAD=lambda t,d,js='',pg='':f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer"><meta name="color-scheme" content="light dark">
<title>{t}</title><meta name="description" content="{d}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:type" content="website"><meta property="og:url" content="{URL}{pg}"><meta property="og:image" content="{URL}share.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="A row of 26 buildings: 6 opened on time, 6 opened late, 10 are not there yet, 4 were dropped or paused"><meta name="twitter:card" content="summary_large_image"><link rel="canonical" href="{URL}{pg}">
<link rel="icon" type="image/svg+xml" href="icon.svg"><link rel="preload" href="outfit.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="style.css">{js}</head><body><a class="skip" href="#main">Skip to the page</a>'''
def mast(cur): return f'<header class="band mast"><a class="brand" href="index.html">Promised vs Delivered</a><nav aria-label="Pages"><a href="index.html"{" aria-current=page" if cur==0 else ""}>The 26 promises</a><a href="how.html"{" aria-current=page" if cur==1 else ""}>How I checked</a></nav></header>'
FOOT='<footer class="band foot"><p>Last checked December 30, 2026. Next check: early January 2027. <a href="promises.csv" download>Download the data</a></p><p>Made by <a href="https://samsingh.net/">Sam Singh</a></p></footer></body></html>'
desc=f"AI companies announce data centers with an opening date. This page checks {len(P)} of those dates against what happened."
idx=HEAD("Promised vs Delivered: did the AI data centers open on time?",desc,'<script defer src="app.js"></script>')+f'''
{mast(0)}<main id="main"><div class="sky band"><h1>{len(P)} AI data centers were promised by a date. {cnt['on']} opened on time.</h1>
<p class="lead">Each building is one public promise, checked against what had happened by December 30, 2026. Lit windows mean open, cranes mean still being built, and an X means the plan was dropped or paused. Pick one to see the promise and the proof.</p>
<div class="lots">{sky}</div></div>
<section class="band list" aria-labelledby="l"><h2 id="l">Every promise, and what happened</h2>
<div class="bar"><div class="fs" role="group" aria-label="Show by result"><button type="button" data-f="" aria-pressed="true">All {len(P)}</button>{''.join(f'<button type="button" data-f="{k}" aria-pressed="false">{H(l)} {cnt[k]}</button>' for k,_,l,_ in G)}</div><label for="co">Company <select id="co"><option value="">Any</option>{opts}</select></label></div>
<p id="n" class="sr" aria-live="polite"></p>
<div class="axis" aria-hidden="true"><ul><li><i class="due"></i>Promised date</li><li><i class="opn"></i>Opened</li><li><i class="lt"></i>Late</li><li><i class="end"></i>Dropped</li></ul><div class="yr">{yrs}</div></div>
{groups}<p id="none" hidden>No promise on this list matches both choices.</p></section>
<section class="band look"><h2>Three things the dates show</h2><div class="three">
<article><h3>“Ahead of schedule” needs a schedule</h3><p>In December 2026 Oracle said the full Abilene campus was finished ahead of schedule. The builder’s first public date for all eight buildings was mid-2026. Against that date it was about three months late, by Epoch AI’s estimate.</p><a href="#abilene2">See the proof</a></article>
<article><h3>Seven of these were for OpenAI</h3><p>One opened on time, one opened late, two are not confirmed open, and three were dropped or paused. All seven are part of the Stargate plan.</p><a href="#l" data-co="OpenAI">Show OpenAI’s seven</a></article>
<article><h3>No customer, no building</h3><p>Project Matador, CloudBurst and Data City were announced by new developers who did not name a customer. None has opened, and I found no lease in force for any of them.</p><a href="#fermi">See Project Matador</a></article></div></section>
<section class="band ask"><h2>Four questions for the next big announcement</h2><ol><li><b>Is there a date and a size?</b> Without both, no one can check it later.</li><li><b>Who will use it, and have they signed?</b> “Exploring” and “in talks” are not signed.</li><li><b>Is it built, handed over, or running?</b> Months can pass between them.</li><li><b>On time against which date?</b> Look for the first one, not the latest one.</li></ol>
<p class="lim">Six of 26 is a count of the promises I could find, not a rate for the whole industry. <a href="how.html">How I checked, and what others found</a></p></section></main>'''+FOOT
how=HEAD("How I checked: Promised vs Delivered","How the 26 promises were found and judged, what was left out, and what other counts say.",pg="how")+f'''
{mast(1)}<main id="main"><div class="sky band small"><h1>How I checked</h1><p class="lead">One rule for every promise: the first public date counts, and later dates do not replace it.</p></div>
<div class="band text">
<h2>What is on the list</h2><p>A promise is included if it meets all four tests.</p><ul><li>It is for a data center built mainly for AI, at a named place or for a named customer.</li><li>A company involved gave a date in public or was reported to, and that date falls on or before December 31, 2026.</li><li>It is for at least 40 megawatts or 8,000 AI chips, or it carries the Stargate name.</li><li>There is something public to check the result against.</li></ul><p>A site that opens in stages counts once for each stage that had its own date.</p>
<h2>How each one was judged</h2><dl><dt>On time</dt><dd>The full amount promised was open or handed over by the end of the period named. “Mid-2026” gets until July 31, “early 2025” until March 31, “the first half” until June 30, and “2026” until December 31.</dd><dt>Late</dt><dd>It opened after that. The delay is counted from the end of the period, so it is the smallest fair number.</dd><dt>Not there yet</dt><dd>It is not fully open, or no public record confirms it. Some may open quietly in the last days of 2026.</dd><dt>Dropped or paused</dt><dd>The company that made the promise left or stopped, even if someone else carries on.</dd></dl>
<h2>What to be careful about</h2><ul><li><b>The list is not complete.</b> Famous projects are easier to find, and so are famous failures. Do not read 6 of 26 as a rate for the industry.</li><li><b>Two results are close calls.</b> Prometheus and Stargate UAE could be counted as open by a looser rule. That would make it 8 of 26.</li><li><b>Some opening dates are estimates.</b> Epoch AI works them out from satellite pictures, permits and company statements. Each estimate is marked in the row.</li><li><b>Some first promises came to me through news reports</b>, because the original was a call, an interview or a page I could not open.</li><li><b>An earlier date may exist.</b> I used the first one I could find.</li><li><b>Microsoft’s own sites are not covered.</b></li><li><b>Claude, an AI model, did the searching and reading.</b> Every row links to its source so that you can check it.</li></ul>
<h2>What other counts say</h2><table class="stack"><thead><tr><th>Who</th><th>What they counted</th><th>What they found</th></tr></thead><tbody>
<tr><td data-l="Who"><a href="https://deliverydatesresearch.com/coverage.html" target="_blank" rel="noopener noreferrer">Delivery Dates Research</a></td><td data-l="Counted">79 dated promises in the filings of eight smaller listed companies</td><td data-l="Found">40 met on time. Late ones were typically about two months late.</td></tr>
<tr><td data-l="Who"><a href="https://bricks-bytes.com/blog/the-data-center-disconnect/" target="_blank" rel="noopener noreferrer">Sightline Climate, reported by Bricks &amp; Bytes</a></td><td data-l="Counted">Projects due in 2026, worldwide</td><td data-l="Found">Expected 30% to 50% to slip or be cancelled.</td></tr>
<tr><td data-l="Who"><a href="https://newsletter.semianalysis.com/p/stop-saying-half-of-2026-us-datacenter" target="_blank" rel="noopener noreferrer">SemiAnalysis</a></td><td data-l="Counted">North American sites, by satellite and permits</td><td data-l="Found">Disagrees. Its forecast for the largest cloud companies’ own sites moved about 1% in six months.</td></tr></tbody></table>
<p>My reading is that these can all be true. The largest cloud companies often build without announcing a date, so they rarely appear on a list like this one. Big announcements and new companies do.</p>
<h2>Where the opening estimates come from</h2><p>Site estimates are from <a href="https://epoch.ai/data/ai-data-centers" target="_blank" rel="noopener noreferrer">Epoch AI’s data on AI data centers</a>, used under its CC BY 4.0 licence. Megawatts there count the computers alone, not the cooling.</p></div></main>'''+FOOT
open(f'{OUT}/index.html','w').write(idx); open(f'{OUT}/how.html','w').write(how)
w=csv.writer(open(f'{OUT}/promises.csv','w',newline=''))
w.writerow("name place built_by size promise_made promise promise_source promised_by result_group result opened_or_dropped what_happened note result_sources".split())
for p in order: w.writerow([p['name'],p['place'],p['who'],p['size'],p['said'],p['words'],p['s1'][1],p['due'],p['status'],p['result'],p['open'] or '',p['happened'],p['note'],' '.join(s[1] for s in p['s2'])])
for f in ('style.css','app.js','icon.svg','share.png'): shutil.copy(f,OUT)
shutil.copy('outfit.woff2',OUT)
