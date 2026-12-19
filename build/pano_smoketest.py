import sys,threading,http.server,functools
from playwright.sync_api import sync_playwright
root=sys.argv[1]
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)
h.log_message=lambda *a:None
s=http.server.ThreadingHTTPServer(('127.0.0.1',8765),h);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.webkit.launch()
    pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None);pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/src/pano.html');pg.wait_for_timeout(4000)
    pg.screenshot(path=sys.argv[2]+'/pano_0.png')
    pg.mouse.move(640,360);pg.mouse.down();pg.mouse.move(900,330,steps=10);pg.mouse.up();pg.wait_for_timeout(500)
    pg.screenshot(path=sys.argv[2]+'/pano_1.png')
    print('errors',errs)
