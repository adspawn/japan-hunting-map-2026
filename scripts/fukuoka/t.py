from playwright.sync_api import sync_playwright as P
with P() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1200,'height':800},permissions=['geolocation'],geolocation={'latitude':33.478,'longitude':130.90,'accuracy':20});g=c.new_page()
    er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('file:///home/claude/w/福岡県狩猟マップ_ブラウザ版.html');g.wait_for_timeout(800);g.screenshot(path='s1.png')
    g.click('#gps');S=lambda:(g.wait_for_timeout(700),print(g.inner_text('#st')))
    S()
    for la,lo in ((33.59,130.40),(33.49,130.515),(33.3,130.75),(33.35,130.51),(33.54,130.32),(35.6,139.7)): c.set_geolocation({'latitude':la,'longitude':lo,'accuracy':20});S()
    g.click('#gps');g.fill('#q','平尾台');g.press('#q','Enter');g.wait_for_timeout(900);g.screenshot(path='s2.png')
    g.set_viewport_size({'width':390,'height':800});g.wait_for_timeout(400);g.screenshot(path='s3.png');print('errors',er);b.close()
