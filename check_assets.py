import urllib.request
import urllib.error

SITE = "https://premiermedia.co"

ASSETS = [
    "/css/plugins-v1-5.css",
    "/css/style-v1-5.css",
    "/css/gallery-morph.css",
    "/js/plugins-v1-5.js",
    "/js/wox-v1-5.js",
    "/js/gallery-morph.js",
    "/img/background/home-bg.jpg",
    "/img/background/home-light-bg.jpg",
    "/img/background/YT-bg.jpg",
    "/img/background/hero-bg-1.jpg",
    "/img/background/hero-bg-2.jpg",
    "/img/background/hero-bg-3.jpg",
    "/img/background/hero-bg-4.jpg",
    "/img/about/about-bg.jpg",
    "/img/services/services-bg-1.jpg",
    "/img/services/services-bg-2.jpg",
    "/img/services/services-bg-3.jpg",
    "/img/services/services-bg-4.jpg",
    "/img/works/works-page-img-carousel-item-1.jpg",
    "/img/works/works-page-img-carousel-item-2.jpg",
    "/img/works/works-large/works-page-img-carousel-item-large-1.jpg",
    "/img/news/news-page-img-carousel-item-1.jpg",
    "/img/contact/contact-bg.jpg",
    "/img/logo-dark.png",
    "/img/logo-light.png",
    "/contact.php",
    "/fonts/ionicons.woff2",
]

print("{:<8} {:<30} {}".format("Status", "Content-Type", "URL"))
print("-" * 80)

for path in ASSETS:
    url = SITE + path
    try:
        req = urllib.request.Request(url, method="HEAD")
        req.add_header("User-Agent", "Mozilla/5.0")
        with urllib.request.urlopen(req, timeout=10) as resp:
            ct = resp.headers.get("Content-Type", "unknown")
            status = resp.status
            flag = " *** HTML RETURNED FOR JS/CSS ***" if (path.endswith((".js",".css")) and "html" in ct) else ""
            print("{:<8} {:<30} {}{}".format(status, ct[:30], path, flag))
    except urllib.error.HTTPError as e:
        print("{:<8} {:<30} {}".format(e.code, "ERROR", path))
    except Exception as ex:
        print("{:<8} {:<30} {}".format("ERR", str(ex)[:30], path))
