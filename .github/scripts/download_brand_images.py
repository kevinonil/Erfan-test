#!/usr/bin/env python3
"""Download Iranian-store product images into the repository for GitHub Pages."""
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, quote
from urllib.request import Request, urlopen
import sys
from PIL import Image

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
    ("ronix-rh9152.jpg", "https://mirzebel.com/product/جعبه-ابزار-پلاستیکی-14-اینچ-سری-ایرانر/"),
    ("ronix-rh9170.jpg", "https://mirzebel.com/product/جعبه-ابزار-رونیکس-مدل-rh-9170/"),
    ("ronix-rh9151.jpg", "https://www.kifabzar.com/product/ronix-rh9151-plastic-tool-box/"),
    ("ronix-rh9128.jpg", "https://dkstatics-public.digikala.com/digikala-products/303103cc0890e807b4c222b7e7a022f0270900bc_1606304300.jpg?x-oss-process=image%2Fresize%2Cm_lfit%2Ch_800%2Cw_800%2Fquality%2Cq_90"),
]

class ImageCandidates(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and (attrs.get("property") == "og:image" or attrs.get("name") == "twitter:image"):
            if attrs.get("content"):
                self.urls.append(attrs["content"])
        if tag == "img":
            for key in ("data-large_image", "data-src", "data-lazy-src", "src"):
                value = attrs.get(key)
                if value and not value.startswith("data:"):
                    self.urls.append(value)
            if attrs.get("srcset"):
                self.urls.append(attrs["srcset"].split(",")[-1].strip().split(" ")[0])

def fetch(url):
    # Quote Persian path characters before constructing the HTTP request.
    url = quote(url, safe=":/?&=%")
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
        "Accept": "text/html,image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    })
    with urlopen(request, timeout=30) as response:
        return response.read(), response.headers.get("Content-Type", ""), response.geturl()

def to_jpeg(name, data, source):
    if len(data) < 4000:
        raise RuntimeError("response too small")
    try:
        image = Image.open(BytesIO(data)).convert("RGB")
        target = DEST / name
        image.save(target, "JPEG", quality=91, optimize=True)
    except Exception as error:
        raise RuntimeError("image decode failed: " + str(error))
    print("OK", target.relative_to(ROOT), target.stat().st_size, source)

def download(name, source):
    data, content_type, final_url = fetch(source)
    if "text/html" in content_type or data[:30].lstrip().lower().startswith((b"<!doctype", b"<html")):
        parser = ImageCandidates()
        parser.feed(data.decode("utf-8", "ignore"))
        candidates = []
        for candidate in parser.urls:
            candidate = urljoin(final_url, candidate)
            if candidate not in candidates and not candidate.startswith("data:"):
                candidates.append(candidate)
        found = None
        for candidate in candidates:
            try:
                raw, mime, resolved = fetch(candidate)
                if len(raw) > 4000:
                    Image.open(BytesIO(raw)).verify()
                    found = (raw, resolved)
                    break
            except Exception:
                continue
        if not found:
            raise RuntimeError("no usable product image found at " + source)
        data, final_url = found
    to_jpeg(name, data, final_url)

failures = []
for filename, source in ASSETS:
    try:
        download(filename, source)
    except Exception as error:
        failures.append((filename, str(error)))
        print("FAILED", filename, repr(error), file=sys.stderr)

if failures:
    print("Image download failures:", failures, file=sys.stderr)
    raise SystemExit(1)
