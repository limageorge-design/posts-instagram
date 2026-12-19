import sys, asyncio
from playwright.async_api import async_playwright
W,H,out=1080,1350,sys.argv[1]
html=f"""<html><head><style>
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf);font-weight:900}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Medium.otf);font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:#fff;font-family:I;color:#0F1419;display:flex;flex-direction:column;justify-content:center;padding:0 80px}}
.head{{display:flex;align-items:center;gap:24px;margin-bottom:70px}}
.av{{width:116px;height:116px;border-radius:50%;padding:4px;background:#C9A24A}}
.av img{{width:100%;height:100%;border-radius:50%;border:4px solid #fff;display:block}}
.handle{{font-size:38px;font-weight:500;color:#536471}}
.txt{{font-size:142px;font-weight:900;line-height:1.08;letter-spacing:-5.5px;white-space:nowrap}}
.hl{{background:linear-gradient(transparent 14%,#C9A24A 14%,#C9A24A 94%,transparent 94%);padding:0 12px;margin:0 -6px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
</style></head><body>
<div class=head><div class=av><img src="file:///home/claude/tweetcard/build/avatar.png"></div><div class=handle>@georgelimaoficial</div></div>
<div class=txt>Faça como<br>Jó: dê <span class=hl>glória</span><br>a <span class=hl>Deus</span> na sua<br>pior fase.</div>
</body></html>"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':H})
        open('/home/claude/tweetcard/build/jo.html','w').write(html); await pg.goto('file:///home/claude/tweetcard/build/jo.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=out,type='jpeg',quality=95); await b.close()
asyncio.run(main())
