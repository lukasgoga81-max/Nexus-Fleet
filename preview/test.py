from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge")
    for width in [1440,390]:
        page=browser.new_page(viewport={"width":width,"height":920})
        page.set_default_timeout(4000)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(Path('preview/index.html').resolve().as_uri())
        assert not errors, errors
        assert page.locator('.lane').count()==20
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.click('#focus .primary')
        assert page.locator('#drawing svg').count()>=1
        assert page.locator('.ax').count()==6
        assert '≈' in page.inner_text('.ax:first-child strong')
        first=page.inner_text('.ax:first-child strong')
        page.fill('[name=limits]','1000 1000 1000 1000 1000 1000')
        assert page.locator('.ax.over').count()==6
        page.fill('[name=limits]','')
        page.fill('[name=weights]','6500 9000 9000 6000 6000 6000')
        assert '6500' in ''.join(page.inner_text('.ax:first-child').split())
        assert page.locator('.shape').count()==13
        for i in range(13):
            page.locator('.shape').nth(i).click()
            assert page.locator('.shape[aria-pressed=true]').count()==1
            assert page.locator('#drawing .drag').count()==1
        page.locator('.shape').nth(1).click()
        before=page.inner_text('#out')
        page.locator('#offset').fill('850')
        assert page.input_value('[name=pos]')=='850'
        assert first!=page.inner_text('.ax:first-child strong')
        assert before!=page.inner_text('#out')
        page.get_by_role('button',name='Uložiť',exact=True).click()
        page.reload()
        page.click('#focus .primary')
        assert page.input_value('[name=pos]')=='850'
        assert not page.input_value('[name=weights]')
        assert '6500 9000' in page.text_content('#fields pre')
        page.click('#cancel')
        page.click('#next')
        page.locator('.track').nth(1).click(position={'x':120,'y':10})
        assert page.input_value('[name=code]')=='NF-101'
        page.fill('[name=driver]','Test')
        page.fill('[name=task]','Test')
        page.get_by_role('button',name='Uložiť',exact=True).click()
        assert page.locator('.block').count()==1
        assert not errors,errors
        print(width,'OK')
        page.click('#today')
        page.get_by_role('button',name='Súpravy',exact=True).click()
        assert page.locator('.profile').count()==13
        for i,truck in [(0,True),(9,False)]:
            page.get_by_role('button',name='Vytvoriť kartu').nth(i).click()
            if truck:
                page.select_option('[name=id]','NF-701')
                page.fill('[name=wb]','3600')
                page.fill('[name=fifth]','3250')
            else:
                page.fill('[name=id]','TestPL')
                page.fill('[name=deck]','10000')
                page.fill('[name=pin]','-1000')
                page.fill('[name=axle]','8500')
            page.fill('[name=ax]','3')
            page.fill('[name=doc]','test')
            page.fill('[name=axisMax]','8000 9000 9000')
            page.get_by_role('button',name='Uložiť',exact=True).click()
            assert not page.locator('#dlg').is_visible(),page.inner_text('#err')
        page.get_by_role('button',name='Dispečing',exact=True).click()
        page.click('#focus .primary')
        page.select_option('.pair select','0')
        page.on('dialog',lambda d:d.accept())
        page.click('.pair button')
        assert page.input_value('[name=trailer]')=='TestPL'
        assert page.input_value('[name=deck]')=='10000'
        assert not page.input_value('[name=empty]')
        page.get_by_role('button',name='Uložiť',exact=True).click()
        page.reload()
        page.click('#focus .primary')
        assert 'Scania' in page.inner_text('#snapshot')
        assert not errors,errors
        def select_model(name):
            page.locator('#fields .grid > select').select_option(label=name)
        select_model('Wirtgen W 210 Fi')
        assert page.input_value('[name=mass]')==''
        assert page.locator('.refBox button').is_disabled()
        select_model('Kleemann MC 110(i) EVO2')
        page.click('.refBox button')
        assert page.input_value('[name=len]')=='15010'
        assert page.input_value('[name=mass]')==''
        select_model('Dynapac PL 600 S')
        page.click('.refBox button')
        assert page.input_value('[name=mass]')=='13200'
        assert page.input_value('[name=len]')==''
        page.click('#cancel')
        page.get_by_role('button',name='Katalóg',exact=True).click()
        assert page.locator('#list .row').count()==123
        assert not errors,errors
