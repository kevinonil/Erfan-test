#!/usr/bin/env python3
"""Cache locally hosted product photos for the GitHub Pages brand catalogue."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
import mimetypes, re, sys

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "images" / "brands"
DEST.mkdir(parents=True, exist_ok=True)

ASSETS = [
    ("bosch-46-set.jpg", "https://pishgamtools.com/assets/images/products/1734290031446601.jpg"),
    ("bosch-28-set.jpg", "https://pishgamtools.com/assets/images/products/1734288853554431.jpg"),
    ("bosch-43-set.jpg", "https://pishgamtools.com/assets/images/products/1734288991949173.jpg"),
    ("metabo-29-set.jpg", "https://pishgamtools.com/assets/images/products/1734289553427775.jpg"),
    ("metabo-15-set.jpg", "https://pishgamtools.com/assets/images/products/1734289752187929.jpg"),
    ("metabo-32-set.jpg", "https://rotbe1.ir/shop/مجموعه-32-عددی-سری-پیچ-گوشتی-متابو-مدل-626700/product_382043"),
    ("makita-b66880.jpg", "https://shop.jaydenone.com/img/a/61O8MH6gQAL.jpg"),
    ("makita-e15768.jpg", "https://shop.jaydenone.com/img/a/714wV-ldYqL.jpg"),
    ("makita-makpac-2.jpg", "https://shop.jaydenone.com/img/a/81UrfOeBv4L.jpg"),
    ("dewalt-tstak-bag.jpg", "https://dewaltsara.com/product/کیف-tstak-دیوالت/"),
    ("dewalt-tstak-box.jpg", "https://dewaltsara.com/product/جعبه-ابزار-tstak-دیوالت-مدل-dwst83346-1/"),
    ("dewalt-backpack.jpg", "https://dewaltsara.com/product/کوله-پشتی-ابزار-دیوالت-مدل-dwst60122-1/"),
    ("ronix-rh9152.jpg", "https://abzargram.com/shop/ronix-rh-9152/"),
    ("ronix-rh9173.jpg", "https://abzargram.com/shop/ronix-rh-9173/"),
    ("ronix-rh9125.jpg", "https://abzargram.com/shop/ronix-rh-9125/"),
    ("ronix-rh9128.jpg", "https://dkstatics-public.digikala.com/digikala-products/303103cc0890e807b4c222b7e7a022f0270900bc_1606304300.jpg?x-oss-process=image%2Fresize%2Cm_lfit%2Ch_800%2Cw_800%2Fquality%2Cq_90"),
]

class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.candidates=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="meta" and (a.get("property")=="og:image" or a.get("name")=="twitter:image"):
            if a.get("content"): self.candidates.append(a["content"])
        if tag=="img":
            for k in ("data-large_image","data-src","data-lazy-src","src"):
                if a.get(k) and not a[k].startswith("data:"):
                    self.candidates.append(a[k])
            if a.get("srcset"):
                self.candidates.append(a["srcset"].split(",")[-1].strip().split(" ")[0])

def get(url):
    req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; IroncladDemo/1.0)","Accept":"text/html,image/avif,image/webp,image/apng,image/*,*/*;q=0.8"})
    with urlopen(req,timeout=35) as r:
        return r.read(),r.headers.get("Content-Type",""),r.geturl()

def download(name, source):
    data,ctype,final=get(source)
    if "text/html" in ctype or data[:20].lstrip().lower().startswith((b"<!doctype",b"<html")):
        parser=Images();parser.feed(data.decode("utf-8","ignore"))
        candidates=[]
        for c in parser.candidates:
            u=urljoin(final,c)
            if u not in candidates and not u.startswith("data:"): candidates.append(u)
        image=None
        for u in candidates:
            try:
                raw,mime,_=get(u)
                if mime.startswith("image/") and len(raw)>4000:
                    image=(raw,mime,u);break
            except Exception:
                continue
        if not image: raise RuntimeError("no usable product image found in "+source)
        data,ctype,final=image
    if not ctype.startswith("image/") or len(data)<4000:
        raise RuntimeError("not a valid image: "+source+" ("+ctype+", "+str(len(data))+" bytes)")
    ext={ "image/jpeg":".jpg","image/png":".png","image/webp":".webp","image/gif":".gif" }.get(ctype.split(";")[0],Path(urlparse(final).path).suffix or ".jpg")
    target=DEST/(Path(name).stem+ext)
    # Normalize extension to the actual downloaded format, and keep page paths in sync.
    target.write_bytes(data)
    expected=DEST/name
    if target!=expected and expected.exists(): expected.unlink()
    print("OK",target.relative_to(ROOT),len(data),final)
    return target.name

failures=[]
for name,source in ASSETS:
    try: download(name,source)
    except Exception as e:
        failures.append((name,str(e)))
        print("FAILED",name,repr(e),file=sys.stderr)
if failures:
    print("Image download failures:",failures,file=sys.stderr)
    # Do not silently deploy broken images. Fail this run so the source can be corrected.
    raise SystemExit(1)
