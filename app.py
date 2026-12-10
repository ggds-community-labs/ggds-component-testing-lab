"""Version-pinned GGDS CSS component inventory and HTML-first specimen browser."""
import json
from fastapi import FastAPI,HTTPException
from core import ROOT,e,page,bind_static
TITLE='GGDS Component Testing Lab'
app=FastAPI(title=TITLE,docs_url=None,redoc_url=None,openapi_url=None)
bind_static(app)

# These specimens use real CSS classes; other components stay unimplemented until verified.
EXAMPLES={
 'button':'<h2>Button</h2><button class="ggds-button" type="button">Save changes</button>',
 'table':'<h2>Table</h2><table class="ggds-table"><caption>Sample results</caption><thead><tr><th scope="col">Place</th><th scope="col">Count</th></tr></thead><tbody><tr><td>Accra</td><td>3</td></tr></tbody></table>',
 'field':'<h2>Text field</h2><label class="ggds-label" for="sample">Project name</label><input class="ggds-input" id="sample" value="Sample project">',
 'card':'<h2>Card</h2><article class="ggds-card"><h3>Community project</h3><p>Illustrative card content.</p></article>',
}

def actual_components():
 path=ROOT/'static'/'components.json'
 if not path.exists(): return None
 try:return json.loads(path.read_text())
 except (ValueError,UnicodeError):return None

@app.get('/')
def home(q:str=''):
 if len(q)>60:raise HTTPException(422,'Search too long')
 manifest=actual_components()
 if not isinstance(manifest,dict) or not isinstance(manifest.get('components'),list):
  intro='<div class="panel"><p><strong>Official GGDS package not installed.</strong> Run <code>npm install && npm run ggds:assets</code> to load the installed component inventory. No fabricated catalogue is displayed.</p></div>'
 else:
  components=[str(item) for item in manifest['components'] if isinstance(item,str)]
  matching=[name for name in components if q.lower() in name.lower()]
  entries=''.join('<li><strong>'+e(name)+'</strong> · '+(f'<a href="/specimen/{e(name)}">View specimen</a>' if name in EXAMPLES else '<span class="hint">No verified specimen yet</span>')+'</li>' for name in matching)
  intro=(f'<h2>Official package inventory</h2><p>Source: installed <code>@ggds/css@{e(manifest.get("version","unknown"))}</code>. '
         f'{len(components)} components, {len(manifest.get("classes",{}))} CSS classes. Showing {len(matching)}.</p>'
         f'<form method="get"><label class="ggds-label" for="q">Find a component</label><input class="ggds-input" id="q" name="q" value="{e(q)}" maxlength="60"><button type="submit" class="ggds-button">Search</button></form><ul>{entries}</ul>')
 specimens=''.join(f'<li><a href="/specimen/{e(key)}">{e(key.title())}</a></li>' for key in EXAMPLES)
 body=f'<h1>GGDS Component Testing Lab</h1><p>Inspect official design-system styles and reusable specimens without loading a JavaScript framework.</p>{intro}<h2>Verified specimens</h2><ul>{specimens}</ul><p>Automated browser, keyboard, contrast and 3G verification are release gates; this first slice is not an audit certificate.</p>'
 return page('Component inventory',body,app_title=TITLE)

@app.get('/specimen/{key}')
def specimen(key:str):
 if key not in EXAMPLES:raise HTTPException(404)
 return page(key.title()+' specimen',f'<h1>{e(key.title())} specimen</h1><p><a href="/">All specimens</a></p><section class="panel">{EXAMPLES[key]}</section><h2>Test checklist</h2><ul><li>Keyboard focus</li><li>320px reflow</li><li>200% and 400% zoom</li><li>High contrast and reduced motion</li></ul>',app_title=TITLE)
