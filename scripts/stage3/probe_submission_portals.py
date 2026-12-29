# -*- coding: utf-8 -*-
import json, urllib.request, ssl, time
urls = ["https://mc.manuscriptcentral.com/bmjopen","https://mc.manuscriptcentral.com/oemed","https://mc.manuscriptcentral.com/jpubh","https://www.sjweh.fi/"]
ctx = ssl.create_default_context()
for u in urls:
    t0=time.time()
    try:
        req=urllib.request.Request(u, headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)"} )
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            print(u, r.status, round(time.time()-t0,2), r.geturl())
    except Exception as e:
        print(u, "ERR", repr(e)[:120], round(time.time()-t0,2))
