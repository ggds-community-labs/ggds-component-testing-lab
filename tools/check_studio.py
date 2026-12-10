"""Studio interactions, accessibility smoke and synthetic desktop/mobile metrics."""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with socket.socket() as s:
    s.bind(('127.0.0.1',0))
    port=s.getsockname()[1]
origin=f'http://127.0.0.1:{port}'
process = subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port),'--log-level','error'], cwd=ROOT)
try:
    for i in range(50):
        try:
            urllib.request.urlopen(origin,timeout=.5).close()
            break
        except OSError:
            time.sleep(.1)
    else:
        raise RuntimeError('Studio server did not start')
    with sync_playwright() as p:
        executable=os.environ.get('CHROMIUM_EXECUTABLE')
        browser=p.chromium.launch(**({'executable_path':executable} if executable else {}),args=['--no-sandbox'])
        axe=(ROOT/'node_modules/axe-core/axe.min.js').read_text()
        checks=[]
        for width in (320,360,375,390,430,1280):
            tab=browser.new_page(viewport={'width':width,'height':850},reduced_motion='reduce')
            tab.goto(origin+'/studio/')
            tab.get_by_role('heading',name='Visual Studio',exact=True).wait_for()
            assert tab.locator('#motion').inner_text()=='System reduced motion: on.'
            assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),width
            tab.evaluate(axe)
            ids=tab.evaluate("async () => (await axe.run({runOnly:['wcag2a','wcag2aa','wcag21aa']})).violations.map(v=>v.id)")
            assert not ids,(width,ids)
            checks.append(width)
            tab.close()
        context=browser.new_context(permissions=['clipboard-read','clipboard-write'],viewport={'width':430,'height':780})
        tab=context.new_page()
        tab.goto(origin+'/studio/')
        tab.get_by_label('Sample text').fill('<b>Not markup</b>')
        assert tab.locator('#preview-content b').count()==0
        assert tab.locator('#preview-content button').inner_text()=='<b>Not markup</b>'
        tab.get_by_label('Variant').select_option('disabled')
        assert tab.locator('#preview-content button').is_disabled()
        tab.get_by_label('Example').select_option('field')
        tab.get_by_label('Variant').select_option('error')
        assert tab.locator('#preview-content input').get_attribute('aria-invalid')=='true'
        assert 'preview-field-error' in tab.locator('#preview-content input').get_attribute('aria-describedby')
        tab.get_by_label('Sample text').fill('Fixture project name')
        tab.get_by_label('Content length').select_option('long')
        assert 'fictional community service request' in tab.locator('#preview-content label').inner_text()
        assert tab.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        tab.get_by_label('GGDS palette').select_option('nita')
        tab.get_by_label('Text scale').select_option('large')
        tab.get_by_label('Canvas target').select_option('tablet')
        assert tab.locator('#preview-canvas').get_attribute('data-viewport')=='tablet'
        assert tab.locator('#preview-canvas').evaluate("el=>getComputedStyle(el).getPropertyValue('--ggds-color-institution').trim()")=='#00342b'
        tab.get_by_role('button',name='Save on this browser').click()
        tab.reload()
        assert tab.get_by_label('Sample text').input_value()=='Fixture project name'
        assert tab.get_by_label('Variant').input_value()=='error'
        tab.get_by_text('Copy implementation',exact=True).click()
        tab.get_by_role('button',name='Copy HTML').click()
        assert 'aria-invalid="true"' in tab.evaluate('navigator.clipboard.readText()')
        tab.get_by_text('Social share preview',exact=True).click()
        assert tab.locator('#social-preview-title').inner_text().startswith('Fixture project name')
        tab.get_by_label('Example').select_option('component-dialog')
        opener=tab.get_by_role('button',name='Open confirmation')
        opener.focus()
        opener.press('Enter')
        tab.get_by_role('dialog').wait_for()
        assert tab.get_by_role('button',name='Keep changes').evaluate('el=>document.activeElement===el')
        tab.keyboard.press('Escape')
        assert not tab.get_by_role('dialog').is_visible()
        assert opener.evaluate('el=>document.activeElement===el')
        tab.get_by_label('Example').select_option('pattern-apply')
        tab.get_by_role('button',name='Check sample form').click()
        assert not tab.locator('#award-alias').evaluate('el=>el.checkValidity()')
        tab.get_by_label('Reference name').fill('Fictitious tester')
        tab.get_by_label('Study stage').select_option('Postgraduate')
        tab.get_by_role('button',name='Check sample form').click()
        assert 'No data was sent' in tab.locator('#interaction-message').inner_text()
        assert tab.url == origin+'/studio/'
        ctx=browser.new_context(viewport={'width':375,'height':812},has_touch=True,is_mobile=True,device_scale_factor=1)
        page=ctx.new_page()
        cdp=ctx.new_cdp_session(page)
        cdp.send('Network.enable')
        cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':400,'downloadThroughput':50_000,'uploadThroughput':20_000,'connectionType':'cellular3g'})
        cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        metrics={}
        for route in ('/','/studio/'):
            for cache in ('cold','warm'):
                cdp.send('Network.setCacheDisabled',{'cacheDisabled':cache=='cold'})
                if cache=='warm': page.goto(origin+route,wait_until='load')
                page.goto(origin+route,wait_until='load')
                page.wait_for_function("performance.getEntriesByName('first-contentful-paint').length>0")
                data=page.evaluate("""() => {const entries=performance.getEntriesByType('resource');const nav=performance.getEntriesByType('navigation')[0];return {bytes:entries.reduce((a,e)=>a+e.transferSize,nav.transferSize),js:entries.filter(e=>e.initiatorType==='script').reduce((a,e)=>a+e.transferSize,0),fcp_ms:Math.round(performance.getEntriesByName('first-contentful-paint')[0].startTime)} }""")
                assert 0 < data['bytes'] <= (100 if route=='/' else 150)*1024
                assert data['js'] <= 40*1024
                assert data['fcp_ms'] <= 3000
                metrics.setdefault(route,{})[cache]=data
        if path:=os.environ.get('STUDIO_SCREENSHOT'):
            tab.goto(origin+'/studio/')
            tab.get_by_label('Example').select_option('pattern-dashboard')
            tab.screenshot(path=path,full_page=True,animations='disabled')
        print(json.dumps({'320_to_1280_axe_reflow':checks,'interactive_checks':'passed','simulated_slow_3g':metrics},indent=2))
finally:
    process.terminate()
    process.wait(timeout=8)
