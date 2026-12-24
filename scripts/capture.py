import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1500,'height':1550})
    page.goto('http://127.0.0.1:3000/login')
    page.locator('input[name=user]').fill('student')
    page.locator('input[type=password]').fill(os.environ['GRAFANA_PASSWORD'])
    page.locator('button[type=submit]').first.click()
    page.wait_for_url(lambda url:'/login' not in url)
    page.goto('http://127.0.0.1:3000/d/dental-demo/dental?from=now-5m&to=now')
    page.get_by_text('Average response time',exact=True).first.wait_for()
    page.wait_for_timeout(5000)
    page.screenshot(path='evidence/grafana.png',full_page=True)
    for route in ['health','metrics']:
        page.goto('http://127.0.0.1:8000/'+route)
        page.screenshot(path='evidence/'+route+'.png')
    browser.close()
