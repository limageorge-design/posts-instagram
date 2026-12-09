import sys, asyncio
from playwright.async_api import async_playwright
import json
W, H, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
C = json.load(open(sys.argv[4]))
scale = 1.0 if H < 1600 else 1.08
html = f"""<html><head><style>
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Medium.otf);font-weight:500}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf);font-weight:700}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Italic.otf);font-weight:400;font-style:italic}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:#fff;font-family:I;color:#0F1419;display:flex;align-items:center}}
.wrap{{padding:0 96px;width:100%;transform:scale({scale});transform-origin:left center}}
.head{{display:flex;align-items:center;gap:26px;margin-bottom:46px}}
.av{{width:124px;height:124px;border-radius:50%;padding:4px;background:#C9A24A}}
.av img{{width:100%;height:100%;border-radius:50%;border:4px solid #fff;display:block}}
.name{{font-weight:700;font-size:42px;letter-spacing:-.5px;display:flex;align-items:center;gap:12px}}
.dot{{width:12px;height:12px;border-radius:50%;background:#C9A24A}}
.handle{{font-size:34px;color:#536471;margin-top:4px}}
.txt{{font-size:55px;line-height:1.3;letter-spacing:-.9px;font-weight:500}}
.verse{{margin-top:52px;padding-left:28px;border-left:5px solid #C9A24A}}
.verse p{{font-size:38px;line-height:1.38;color:#3A4651;font-style:italic}}
.verse span{{display:block;margin-top:14px;font-size:32px;font-weight:700;color:#0E2040;letter-spacing:.3px}}
</style></head><body><div class=wrap>
<div class=head><div class=av><img src="file:///home/claude/tweetcard/build/avatar.png"></div>
<div><div class=name>Bispo George Lima</div><div class=handle>@georgelimaoficial</div></div></div>
<div class=txt>{C['txt']}</div>
<div class=verse><p>{C['verse']}</p><span>{C['ref']}</span></div>
</div></body></html>"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':W,'height':H})
        open('/home/claude/tweetcard/build/page.html','w').write(html); await pg.goto('file:///home/claude/tweetcard/build/page.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=out); await b.close()
asyncio.run(main())
