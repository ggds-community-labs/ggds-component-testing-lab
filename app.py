"""GGDS 0.5 reference gallery and a progressively enhanced specimen workspace."""
import json

from fastapi import FastAPI, HTTPException
from core import ROOT, bind_static, e, page

TITLE = "GGDS Component Testing Lab"
app = FastAPI(title=TITLE, docs_url=None, redoc_url=None, openapi_url=None)
bind_static(app)

TABLE = '''<div class="table-scroll" tabindex="0" role="region" aria-label="Sample results">
<table class="ggds-table"><caption>Sample results</caption><thead><tr><th scope="col">District</th><th scope="col">Submitted</th><th scope="col">Verified</th></tr></thead>
<tbody><tr><th scope="row">Demo North</th><td>24</td><td>18</td></tr><tr><th scope="row">Demo Coast</th><td>16</td><td>11</td></tr></tbody></table></div>'''
FIGURES = '''<ul class="ggds-key-figures" aria-label="Sample activity"><li class="ggds-key-figure"><p class="ggds-key-figure__value">24</p><p class="ggds-key-figure__label">Reports reviewed</p></li><li class="ggds-key-figure"><p class="ggds-key-figure__value">08</p><p class="ggds-key-figure__label">Awaiting a decision</p></li></ul>'''
TYPE = '''<div class="type-ramp"><p class="type-display">Service design in practice</p><p class="type-heading">Section heading</p><p class="type-body">Body copy stays easy to read when the content runs longer than expected.</p><p class="type-small">Reference label · Supporting text</p></div>'''
PALETTE = '''<ul class="swatches" aria-label="GGDS semantic token swatches">
<li><span class="swatch swatch-link"></span><strong>Link</strong><code>--ggds-color-link</code></li>
<li><span class="swatch swatch-ink"></span><strong>Text</strong><code>--ggds-color-text</code></li>
<li><span class="swatch swatch-focus"></span><strong>Focus ring</strong><code>--ggds-color-focus-ring</code></li>
<li><span class="swatch swatch-success"></span><strong>Success</strong><code>--ggds-color-status-success-strong</code></li></ul>'''
ICONS = '''<ul class="icon-rail" aria-label="Subset of official GGDS icons">
<li><img class="ggds-icon" src="/static/studio-icon-search.svg" width="24" height="24" alt="">Search</li>
<li><img class="ggds-icon" src="/static/studio-icon-check.svg" width="24" height="24" alt="">Check</li>
<li><img class="ggds-icon" src="/static/studio-icon-chart.svg" width="24" height="24" alt="">Chart</li>
<li><img class="ggds-icon" src="/static/studio-icon-accessibility.svg" width="24" height="24" alt="">Accessibility</li></ul>'''
SPECS = {
    "typography": ("Foundations", "Typography", TYPE, "Use the official type scale; use heading elements to express page structure, not for visual styling alone."),
    "colour": ("Foundations", "Colour", PALETTE, "Choose semantic tokens by purpose. Check contrast against the actual surrounding surface rather than relying on colour alone."),
    "icon": ("Foundations", "Icons", ICONS, "The four icons are shipped from @ggds/icons 0.5.0. Use a label for an action and hide neighbouring decorative artwork from assistive technology."),
    "button": ("Controls", "Button", '''<div class="ggds-button-group"><button type="button" class="ggds-button" data-example-action>Save changes</button><button type="button" class="ggds-button ggds-button--secondary" data-example-action>Preview</button><button type="button" class="ggds-button ggds-button--quiet" data-example-action>Cancel</button><button type="button" class="ggds-button" disabled>Disabled</button></div>''', "Use native buttons for actions and anchors for navigation. Keep only one primary action in a group. Disabled controls are skipped by Tab."),
    "field": ("Controls", "Field", '''<div class="ggds-field"><label class="ggds-label" for="sample-title">Project name</label><input class="ggds-input" id="sample-title" value="Community pathways" aria-describedby="sample-hint"><p class="ggds-hint" id="sample-hint">Use the public-facing name.</p></div>
<div class="ggds-field"><label class="ggds-label" for="sample-code">Reference code</label><input class="ggds-input" id="sample-code" aria-invalid="true" aria-describedby="sample-error"><p class="ggds-error-message" id="sample-error">Error: enter a reference code.</p></div>''', "Associate the visible label with its input. Set aria-invalid on the field and associate a specific message through aria-describedby."),
    "disclosure": ("Controls", "Disclosure", '''<details class="ggds-disclosure"><summary class="ggds-disclosure__summary">Who can apply?</summary><div class="ggds-disclosure__content"><p>Anyone in the fictional pilot district can apply. This does not represent a real service.</p></div></details>''', "Use native details/summary for optional supporting information. Do not hide instructions required to finish a task behind a disclosure."),
    "notice": ("Feedback", "Notice", '''<div class="ggds-notice ggds-notice--success"><p class="ggds-notice__title">Success: application received</p><p>Your receipt is ready. Keep it in this browser.</p></div><div class="ggds-notice ggds-notice--warning"><p class="ggds-notice__title">Warning: deadline approaching</p><p>This sample closes on Friday.</p></div>''', "Always label the type of notice in text. Announce a newly inserted notice using an appropriate live region if the user needs immediate feedback."),
    "tag": ("Feedback", "Tag", '''<ul class="tag-rail" aria-label="Status examples"><li class="ggds-tag ggds-tag--info">In review</li><li class="ggds-tag ggds-tag--success">Verified</li><li class="ggds-tag ggds-tag--warning">Needs info</li><li class="ggds-tag ggds-tag--danger">Rejected</li></ul>''', "Status tags express state, not actions. Their text should carry the meaning even without colour."),
    "dialog": ("Feedback", "Dialog", '''<button type="button" class="ggds-button ggds-button--secondary" data-open-dialog="example-dialog">Open confirmation</button>
<dialog class="ggds-dialog" id="example-dialog" aria-labelledby="example-dialog-title"><h2 class="ggds-dialog__title" id="example-dialog-title">Discard this sample?</h2><div class="ggds-dialog__body"><p>Nothing will be deleted. This example exercises focus and Escape.</p></div><form class="ggds-dialog__actions" method="dialog"><button class="ggds-button ggds-button--secondary" autofocus>Keep changes</button><button class="ggds-button ggds-button--warning">Discard sample</button></form></dialog>''', "Open a native dialog with showModal(), give it a name, then test Escape and focus restoration. Use a separate page for long forms."),
    "table": ("Data & layout", "Table", TABLE, "Use a caption and scoped headers. Put wide tables in a labelled scroll region without making the whole page scroll horizontally."),
    "key-figures": ("Data & layout", "Key figures", FIGURES, "Give every figure a unit and a label. Say whether change is positive or negative in words."),
    "card": ("Data & layout", "Card", '''<article class="ggds-card studio-card-specimen"><h3 class="ggds-card__title">Water access survey</h3><p>Compare service reliability across two fictional districts.</p><span class="ggds-tag ggds-tag--info">Synthetic dataset</span></article>''', "Use cards for self-contained items. One clear headline and consistent spacing make a group of cards easier to scan."),
}
SPECS_BY_GROUP = ("Foundations", "Controls", "Feedback", "Data & layout")

PATTERNS = {
    "apply": ("Application form", '''<p class="eyebrow">Step 1 of 2 · Eligibility</p><h3>Apply for a community study award</h3>
<p>Check requirements and prepare a sample answer. No application is submitted from this canvas.</p><div class="ggds-notice"><p class="ggds-notice__title">Information: use fictional data only</p><p>This is a reference pattern, not a live award.</p></div>
<form data-sample-form><label class="ggds-label" for="award-alias">Reference name</label><input class="ggds-input" id="award-alias" required maxlength="80"><label class="ggds-label" for="award-stage">Study stage</label><select class="ggds-select" id="award-stage" required><option value="">Choose a stage</option><option>Undergraduate</option><option>Postgraduate</option></select><button type="submit" class="ggds-button">Check sample form</button></form>'''),
    "results": ("Search and results", '''<p class="eyebrow">Sample directory</p><h3>Find a community dataset</h3><form data-sample-form><label for="directory-query" class="ggds-label">Filter datasets</label><input class="ggds-input" id="directory-query" type="search" placeholder="Try water or lighting"><button class="ggds-button ggds-button--secondary" type="submit">Check search input</button></form><p>Two sample records are shown below.</p>''' + TABLE),
    "dashboard": ("Review dashboard", '''<p class="eyebrow">Private review concept</p><h3>Community reporting overview</h3><p>Sample counts illustrate a typical reviewer landing page. No moderation action is available here.</p>''' + FIGURES + TABLE),
    "receipt": ("Submission receipt", '''<p class="eyebrow">Synthetic receipt</p><h3>Track a service request</h3><div class="ggds-notice ggds-notice--success"><p class="ggds-notice__title">Success: report received</p><p>Sample reference: DEMO-104. Do not distribute real receipt tokens.</p></div><dl><dt>Current status</dt><dd><span class="ggds-tag ggds-tag--info">In review</span></dd><dt>Next step</dt><dd>A reviewer checks the details before publishing a status.</dd></dl>'''),
    "empty": ("Empty search", '''<p class="eyebrow">Search results</p><h3>No records match those filters</h3><p>Try a wider date range or clear the location filter. The original query stays visible.</p><div class="ggds-notice"><p class="ggds-notice__title">Tip: broaden your search</p><p>Use a district name instead of a specific landmark.</p></div>'''),
    "invalid": ("Validation failure", '''<p class="eyebrow">Application state</p><h3>Check the missing information</h3><div class="ggds-error-summary" role="region" aria-labelledby="sample-error-summary"><h4 id="sample-error-summary">There is a problem</h4><ul><li><a href="#invalid-alias">Enter a reference name.</a></li></ul></div><label class="ggds-label" for="invalid-alias">Reference name</label><input id="invalid-alias" class="ggds-input" aria-invalid="true" aria-describedby="invalid-alias-error"><p id="invalid-alias-error" class="ggds-error-message">Error: enter a reference name.</p>'''),
}

def actual_components():
    try:
        return json.loads((ROOT / 'static' / 'components.json').read_text())
    except (OSError, ValueError):
        return None

def script():
    return '<script defer src="/static/studio.js"></script>'

@app.get('/')
def home(q: str = ''):
    if len(q) > 60:
        raise HTTPException(422, 'Search too long')
    manifest = actual_components()
    names = manifest.get('components', []) if isinstance(manifest, dict) else []
    info = f'<p>Source: installed <code>@ggds/css@{e(manifest.get("version"))}</code>. {len(names)} components in the published manifest.</p>' if names else '<p><strong>Official GGDS package not installed.</strong> Run <code>npm ci &amp;&amp; npm run ggds:assets</code>.</p>'
    nav = "".join(f'<li><a href="#family-{i}">{e(group)}</a></li>' for i, group in enumerate(SPECS_BY_GROUP))
    groups = []
    for i, group in enumerate(SPECS_BY_GROUP):
        tiles = []
        for key, (family, label, markup, guidance) in SPECS.items():
            if family != group or (q and q.lower() not in (" ".join((key, label, family)).lower())):
                continue
            preview = {"button": markup.replace("Save changes", "Primary").replace("Preview", "Secondary"),
                       "field": '<label class="ggds-label" for="gallery-field">Project name</label><input class="ggds-input" id="gallery-field" placeholder="Community pathways">',
                       "notice": '<div class="ggds-notice ggds-notice--success"><p class="ggds-notice__title">Success: request received</p></div>',
                       "dialog": '<p>A named modal with Escape, focus trapping, and restoration. Open the detail view to try it.</p>'}.get(key, markup)
            # Use noninteractive illustrations for actions in the gallery, not inactive buttons.
            if key == "button":
                preview = '<div class="ggds-button-group"><span class="ggds-button">Primary</span><span class="ggds-button ggds-button--secondary">Secondary</span><span class="ggds-button ggds-button--quiet">Quiet</span></div>'
            tiles.append(f'<article class="gallery-tile"><div class="tile-preview">{preview}</div><div class="tile-copy"><h3><a href="/specimen/{e(key)}">{e(label)}</a></h3><p>{e(guidance)}</p></div></article>')
        if tiles:
            groups.append(f'<section class="gallery-family" id="family-{i}"><h2>{e(group)}</h2><div class="specimen-grid">{"".join(tiles)}</div></section>')
    inventory = ''.join(f'<li>{e(name)}' + (' <span class="hint">· reference only</span>' if name not in SPECS else '') + '</li>' for name in names if q.lower() in name.lower())
    patterns = ''.join(f'<li><a href="/studio/pattern/{key}">{e(label)}</a></li>' for key, (label, _) in PATTERNS.items())
    search = f'<form class="gallery-search" method="get"><label class="ggds-label" for="q">Find a component</label><div><input class="ggds-input" id="q" name="q" value="{e(q)}" maxlength="60"><button type="submit" class="ggds-button ggds-button--secondary">Search</button></div></form>'
    matches = ''.join(groups) if groups else '<div class="ggds-notice"><p class="ggds-notice__title">No visual specimens match.</p><p><a href="/">Clear filters</a> or check the full package inventory below.</p></div>'
    return page('Component gallery', f'''<section class="studio-hero"><div><p class="eyebrow">Community Labs / Design tooling</p><h1>GGDS Component Testing Lab</h1><p class="studio-deck">A working reference for the way Ghana’s design system behaves, from a single button to an entire service page.</p><div class="ggds-button-group"><a class="ggds-button" href="/studio/">Open Visual Studio</a><a class="hero-secondary" href="#catalogue">Browse gallery</a></div></div><ul class="hero-figures" aria-label="Gallery coverage"><li><strong>{len(SPECS):02}</strong> usable specimens</li><li><strong>{len(PATTERNS):02}</strong> page patterns</li><li><strong>0.5.0</strong> official package baseline</li></ul></section>
<section id="catalogue" aria-label="Component catalogue"><div class="catalogue-intro"><div><p class="eyebrow">01 / Component gallery</p><h2>Start with a building block</h2><p>Inspect living HTML, look at the implementation, and test it in context.</p></div>{search}</div><nav class="family-nav" aria-label="Component families"><ul>{nav}</ul></nav>{matches}</section>
<section class="pattern-index"><p class="eyebrow">02 / Page patterns</p><h2>Put components together</h2><p>Explore page states with the same tokens and controls, without submitting anything.</p><ul>{patterns}</ul></section>
<details class="ggds-disclosure inventory"><summary class="ggds-disclosure__summary">Official package inventory</summary>{info}<ul>{inventory}</ul></details>''', app_title=TITLE)

@app.get('/specimen/{key}')
def specimen(key: str):
    if key not in SPECS:
        raise HTTPException(404)
    family, label, markup, guidance = SPECS[key]
    markup = markup.replace('<h3 ', '<h2 ').replace('</h3>', '</h2>') if key == 'card' else markup
    return page(f'{label} specimen', f'''<p><a class="ggds-back-link" href="/">All specimens</a></p><div class="studio-detail-head"><p class="eyebrow">{e(family)} / Verified specimen</p><h1>{e(label)} specimen</h1><p>{e(guidance)}</p></div><section class="detail-stage" aria-label="{e(label)} live example">{markup}<p class="hint" role="status" data-sample-status></p></section>
<section class="specimen-meta"><div><h2>Implementation</h2><p>Styles come from <code>@ggds/css@0.5.0</code>. The Lab demonstrates patterns; it does not replace the upstream documentation.</p><pre><code>{e(markup)}</code></pre></div><aside><h2>Check manually</h2><ul><li>Tab reachability and visible focus</li><li>320px reflow and long content</li><li>200% and 400% zoom</li><li>High contrast and reduced motion</li></ul><a class="ggds-button ggds-button--secondary" href="/studio/">Open Visual Studio</a></aside></section>
{script()}''', app_title=TITLE)

@app.get('/studio/pattern/{key}')
def pattern(key: str):
    if key not in PATTERNS:
        raise HTTPException(404)
    title, markup = PATTERNS[key]
    markup = markup.replace('<h3>', '<h2>').replace('</h3>', '</h2>').replace('<h4 ', '<h3 ').replace('</h4>', '</h3>')
    return page(title, f'''<p><a class="ggds-back-link" href="/studio/">Back to Visual Studio</a></p><div class="studio-detail-head"><p class="eyebrow">Page pattern / Synthetic fixture</p><h1>{e(title)}</h1><p>Review this pattern in context. Nothing here is submitted to an external service.</p></div><section class="detail-stage pattern-demo" aria-label="Example page">{markup}<p data-sample-status role="status"></p></section><details class="ggds-disclosure"><summary class="ggds-disclosure__summary">View implementation HTML</summary><pre><code>{e(markup)}</code></pre></details>{script()}''', app_title=TITLE)

@app.get('/studio/')
def studio():
    templates = ''.join(f'<template id="pattern-{k}">{markup}</template>' for k, (_, markup) in PATTERNS.items())
    templates += ''.join(f'<template id="component-{k}">{SPECS[k][2]}</template>' for k in ('typography','colour','icon','disclosure','table','key-figures','card','dialog'))
    select_patterns = ''.join(f'<option value="pattern-{k}">{e(title)}</option>' for k,(title,_) in PATTERNS.items())
    select_components = ''.join(f'<option value="component-{k}">{e(SPECS[k][1])}</option>' for k in ('typography','colour','icon','disclosure','table','key-figures','card','dialog'))
    return page('Visual Studio', f'''<p><a class="ggds-back-link" href="/">Component gallery</a></p>
<section class="studio-detail-head"><p class="eyebrow">Design tooling / Interactive workspace</p><h1>Visual Studio</h1><p>Adjust real GGDS controls, inspect the rendered HTML, and test the result before applying it elsewhere. This workspace never publishes a page.</p></section>
<noscript><p class="ggds-notice">Live controls need JavaScript. The <a href="/">server-rendered gallery</a> and <a href="/studio/pattern/apply">page examples</a> work without it.</p></noscript>
<section class="workspace" aria-label="Component workspace">
<aside class="controls"><h2>Configure</h2>
<label class="ggds-label" for="control-example">Example</label><select class="ggds-select" id="control-example"><optgroup label="Components"><option value="button">Button</option><option value="field">Text field</option><option value="notice">Notice</option><option value="tag">Status tag</option>{select_components}</optgroup><optgroup label="Full-page patterns">{select_patterns}</optgroup></select>
<div id="variants-wrap"><label class="ggds-label" for="control-variant">Variant</label><select class="ggds-select" id="control-variant"><option value="primary">Primary</option></select></div>
<div id="text-wrap"><label class="ggds-label" for="control-label">Sample text</label><input class="ggds-input" id="control-label" value="Save changes" maxlength="150" aria-describedby="text-policy"><p class="ggds-hint" id="text-policy">Use fictional text. Text is never treated as HTML.</p><label class="ggds-label" for="control-length">Content length</label><select class="ggds-select" id="control-length"><option value="normal">As written</option><option value="long">Long wrapping text</option></select></div>
<label class="ggds-label" for="control-theme">GGDS palette</label><select class="ggds-select" id="control-theme"><option value="default">Default</option><option value="nita">NITA accent sample</option><option value="gmet">GMet accent sample</option></select>
<label class="ggds-label" for="control-scale">Text scale</label><select class="ggds-select" id="control-scale"><option value="normal">100%</option><option value="large">150% sample text</option></select>
<div class="controls-actions"><button class="ggds-button ggds-button--secondary" type="button" id="studio-save">Save on this browser</button><button class="ggds-button ggds-button--quiet" type="button" id="studio-reset">Reset</button></div><p class="hint" id="save-message" role="status">Not synced to an account.</p></aside>
<div class="workbench"><div class="canvas-toolbar"><h2>Live preview</h2><div><label class="ggds-label" for="control-viewport">Canvas target</label><select class="ggds-select" id="control-viewport"><option value="phone">Phone · 320 px</option><option value="tablet">Tablet · 768 px</option><option value="desktop">Desktop · 1024 px</option></select></div></div><p class="canvas-hint" id="canvas-size">320 px target; narrows if the current browser is smaller.</p>
<div class="canvas-outer"><div class="preview-canvas" id="preview-canvas" data-viewport="phone" data-accent="default" data-scale="normal"><div class="preview-content" id="preview-content"><button class="ggds-button" type="button">Save changes</button></div></div></div>
<p class="hint" id="interaction-message" role="status">Use Tab to check real focus; hover the specimen on a pointer device.</p>
<div class="inspect-meta"><details class="ggds-disclosure" open><summary class="ggds-disclosure__summary">Accessibility inspector</summary><p id="semantics">Native button, keyboard activation, visible focus ring.</p><p id="contrast">Computed sample contrast will appear here.</p><p id="motion">Reduced-motion preference will appear here.</p><p class="hint">Contrast is computed for the primary example against its nearest solid background. Screen reader output, zoom, keyboard order and touch need manual testing.</p></details>
<details class="ggds-disclosure"><summary class="ggds-disclosure__summary">Copy implementation</summary><button class="ggds-button ggds-button--secondary" type="button" id="copy-code">Copy HTML</button><p class="hint" id="copy-message" role="status"></p><pre><code id="code-output"></code></pre></details>
<details class="ggds-disclosure"><summary class="ggds-disclosure__summary">Social share preview</summary><p class="hint">Illustrative card, not published metadata. Platform crops and wrapping differ.</p><article class="social-card"><div class="social-image"><img src="/static/studio-icon-chart.svg" width="24" height="24" alt="Line chart icon"><span>GGDS / Visual Studio</span></div><p id="social-preview-title">Sample title</p><p>Interactive reference using the official Ghana Government Design System.</p><dl><dt>Image alt text</dt><dd>Line chart icon</dd><dt>Metadata</dt><dd>Example title and description only; not shared with a platform.</dd></dl></article></details></div></div>
</section>{templates}{script()}''', app_title=TITLE)
