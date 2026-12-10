"""HTML-first showcase. No browser JS or image downloads are needed to browse."""
from html import escape

PRODUCTS = {
    "components": ("01", "Design & accessibility", "GGDS Component Testing Lab", "Explore live components and full-page patterns, then test text, palettes, widths and accessibility states.", "Open Component Lab", "Inspect specimens", "buttons", "Component inventory · Form states"),
    "data": ("02", "Explore & export", "Public Data Explorer", "Find a dataset, narrow the results and download only what you need. All preview data is invented.", "Explore datasets", "Dataset catalogue", "bars", "Bounded tables · CSV export"),
    "reporter": ("03", "Report & review", "Community Issue Reporter", "Report a fictional local issue and follow it from a private receipt through staff review.", "Open Issue Reporter", "Verified → In progress → Resolved", "timeline", "Report forms · Staff moderation"),
    "scholarships": ("04", "Discover & apply", "Scholarship & Grant Portal", "Explore fictional opportunities, try an application and check its receipt.", "Find opportunities", "Opportunity → Application → Receipt", "opportunity", "Opportunity discovery · Forms"),
    "volunteer": ("05", "Find a role", "NGO & Volunteer Platform", "Explore fictional community projects and register interest in a volunteer role.", "Explore volunteer roles", "Opportunity → Interest → Receipt", "volunteer", "Search · Registration"),
    "skill": ("06", "Build with GGDS", "GGDS AI Agent Skill", "Install the Markdown skill, check the published package version and run the validator.", "Read install guide", "Read → Install → Validate", "code", "Agent guidance · Compatibility notes"),
}

def showcase(pins):
    cards = []
    for slug, (index, group, title, description, cta, art_label, art, patterns) in PRODUCTS.items():
        repo, sha = pins[slug]
        label = "Install guide" if slug == "skill" else "Private preview"
        art_html = {
            "buttons": '<i>Primary</i><i>Secondary</i><i>Focus</i>',
            "bars": '<i></i><i></i><i></i><i></i><i></i><i></i>',
            "timeline": '<i></i><i></i><i></i>',
            "opportunity": '<i>Programme</i><i>Eligibility</i>',
            "volunteer": '<i>Cause</i><i>Location</i><i>Time</i>',
            "code": '<i>ggds/SKILL.md</i><i>check-skill.mjs</i>',
        }[art]
        cards.append(f'''<li class="show-card tone-{art}">
 <div class="show-art visual-{art}" aria-hidden="true"><small>{escape(art_label)}</small><div>{art_html}</div></div>
 <article class="show-content">
  <p class="show-kicker">{index} / {group}</p>
  <h3>{escape(title)}</h3><p>{escape(description)}</p>
  <p class="show-pattern">{escape(patterns)}</p>
  <div class="show-actions"><a class="ggds-button" href="/{slug}/">{escape(cta)}</a>
    <a class="show-source" href="https://github.com/ggds-community-labs/{repo}" aria-label="{escape(title)} repository">Repository</a></div>
  <p class="show-meta">{label} <span aria-hidden="true">·</span> <a href="https://github.com/ggds-community-labs/{repo}/commit/{sha}" aria-label="Source revision for {escape(title)}">Source {sha[:7]}</a></p>
 </article></li>''')
    return '''<section class="show-hero" aria-labelledby="show-title">
  <div class="show-hero-copy"><p class="show-kicker">Independent open source / Ghana</p>
  <h1 id="show-title">GGDS<br> Community Labs</h1>
  <p class="show-lede">One design system. Six useful products. Built to work on the phones and connections people already have.</p>
  <ul class="show-hero-actions"><li><a class="ggds-button" href="#products">Explore the six projects</a></li><li><a href="/components/studio/">Open Visual Studio</a></li></ul></div>
  <aside class="show-context" aria-label="Test edition">
    <p class="show-kicker">Test edition</p><p class="show-numeral" aria-hidden="true">06<span>/06</span></p>
    <ul><li>Five browser apps and one installable skill</li><li>Fictional data only</li><li>Not a Government of Ghana service</li></ul>
  </aside></section>
  <section class="show-products" aria-labelledby="products">
    <div class="show-section-heading"><div><p class="show-kicker">The ecosystem</p><h2 id="products">Find a project to test</h2></div><p>These are private previews, not releases. Try a real workflow and use the source revision to see exactly what ran.</p></div>
    <ol class="show-grid">''' + "".join(cards) + '''</ol></section>
  <section class="show-patterns" aria-labelledby="patterns">
  <div class="show-section-heading"><div><p class="show-kicker">Pattern library</p><h2 id="patterns">Useful ideas to reuse</h2></div><p>Each pattern links to a working example, not a screenshot.</p></div>
  <div class="show-three"><article><h3><a href="/reporter/">Private by default</a></h3><p>Keep personal receipts and staff work separate from public records.</p></article>
  <article><h3><a href="/data/">Tables before charts</a></h3><p>Give people a fast, readable and exportable table before any heavy visualisation.</p></article>
  <article><h3><a href="/components/">Test the state, not only the default</a></h3><p>Check keyboard focus, reflow and form errors as part of the design.</p></article></div></section>
  <section class="show-contribute" aria-labelledby="contribute"><div><p class="show-kicker">Help improve the Labs</p><h2 id="contribute">Build with us</h2>
  <p>Report the route, browser, screen size and steps to reproduce. Use fictional details and keep access codes and receipts out of GitHub.</p></div>
  <ul><li><a href="https://github.com/ggds-community-labs">Browse the open-source repositories</a></li><li><a href="https://github.com/ghana-gds/ggds">Read upstream GGDS source</a></li><li><a href="/quality/">Read performance and accessibility checks</a></li></ul>
  </section><form class="show-signout" action="/logout/" method="post"><button class="ggds-button ggds-button--secondary" type="submit">Sign out</button></form>'''
