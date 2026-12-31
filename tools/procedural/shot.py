import asyncio,sys
from playwright.async_api import async_playwright
async def m(w,out):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--allow-file-access-from-files"])
        H=round(w*16/9); pg=await b.new_page(viewport={"width":w,"height":H})
        pg.on("console",lambda m:print("console:",m.text)); pg.on("pageerror",lambda e:print("ERR",e))
        await pg.goto(f"file://"+__import__("os").path.abspath(sys.argv[3] if len(sys.argv)>3 else "tools/procedural/earth_sunrise.html")+"?w={w}")
        await pg.wait_for_function("window.DONE===true",timeout=600000)
        await pg.screenshot(path=out); await b.close()
asyncio.run(m(int(sys.argv[1]),sys.argv[2]))
