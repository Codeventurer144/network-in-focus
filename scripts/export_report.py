"""Render the local D3 dashboard to vector PDF pages and high-resolution images."""
import argparse, json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

ROOT=Path(__file__).resolve().parents[1]
NAMES=['Overview','Geography','Professional-Mix','Network-Graph','Network-Tree']

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default=str(ROOT/'exports'))
    args=parser.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),args=['--no-sandbox','--disable-dev-shm-usage'])
        tab=browser.new_page(viewport={'width':1600,'height':900},device_scale_factor=2)
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto((ROOT/'index.html').as_uri())
        tab.wait_for_function('window.dashboardReady === true')
        tab.emulate_media(media='print')
        writer=PdfWriter()
        for i,name in enumerate(NAMES):
            tab.evaluate('(i)=>window.showPage(i)',i)
            tab.screenshot(path=str(out/f'{i+1:02d}-{name}.png'))
            pdf=out/f'{i+1:02d}-{name}.pdf'
            tab.pdf(path=str(pdf),width='1600px',height='900px',print_background=True,prefer_css_page_size=True)
            reader=PdfReader(pdf)
            assert len(reader.pages)==1,(name,len(reader.pages))
            writer.add_page(reader.pages[0])
        with open(out/'My-Professional-Network.pdf','wb') as f:writer.write(f)
        # Cross-filter reconciliation: KPI and every chart use the same selection.
        tab.select_option('#year','2026')
        assert tab.evaluate('window.dashboardState.connections')==1282
        tab.select_option('#country','Nigeria')
        expected=tab.evaluate("window.NETWORK_DATA.cells.filter(r=>r[0].startsWith('2026')&&r[4]==='Nigeria').reduce((s,r)=>s+r[8],0)")
        assert tab.evaluate('window.dashboardState.connections')==expected
        tab.select_option('#evidence','Reported')
        expected=tab.evaluate("window.NETWORK_DATA.cells.filter(r=>r[0].startsWith('2026')&&r[4]==='Nigeria'&&r[5]==='Reported').reduce((s,r)=>s+r[8],0)")
        assert tab.evaluate('window.dashboardState.connections')==expected
        tab.evaluate('window.resetDashboard()')
        assert tab.evaluate('window.dashboardState.connections')==2362
        tab.select_option('#year','2021')
        tab.select_option('#company','Microforce Nigeria LTD')
        for i in range(5):
            tab.evaluate('(i)=>window.showPage(i)',i)
            assert tab.evaluate('window.dashboardState.connections')==0
            assert tab.locator('svg [d*="NaN"]').count()==0
        tab.evaluate('window.resetDashboard()')
        assert not errors,errors
        (out/'validation.json').write_text(json.dumps({'pages':5,'connections':2362,'periodFilter':1282,'countryAndEvidenceFilters':'passed','emptySelections':'all five pages passed','browserErrors':errors},indent=2))
        browser.close()
    print(json.dumps({'pdf':str(out/'My-Professional-Network.pdf'),'pages':5,'validation':'passed'}))

if __name__=='__main__':main()
