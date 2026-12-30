#!/usr/bin/env python3
"""Doc content.json roi sinh ra index.html (mot file tu chua, khong CDN).

Ba nhom layout, khong hon:
  pair   hai the lon ngang nhau + khoi "khi nao dung gi" (chi nhom dau)
  grid   luoi the doc dong nhat, co the kem tab loc (moi nhom giua)
  dark   dai mau dam: kenh ho tro + danh sach doc  (chi nhom cuoi)
Danh tinh moi nhom nam o header + nen tint, khong o kieu bo cuc.
"""
import base64
import json
import html
import pathlib
import urllib.parse

HERE = pathlib.Path(__file__).parent
data = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
meta = data["meta"]

# Docs flagged "hidden" stay in content.json but are not rendered anywhere.
for _g in data["groups"]:
    for _c in (_g["subgroups"] if "subgroups" in _g else [_g]):
        _c["docs"] = [d for d in _c["docs"] if not d.get("hidden")]

# Featured docs lead the card fan, in the order listed in content.json; groups are newest first.
FEATURED = meta["featured"]


def doc_order(d):
    return d.get("created", "")


for _g in data["groups"]:
    if _g.get("keep_order"):
        continue
    for _docs in ([sg["docs"] for sg in _g["subgroups"]] if "subgroups" in _g else [_g["docs"]]):
        _docs.sort(key=doc_order, reverse=True)
WIKI = meta["wiki_base"]

_FAV = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
    "<rect width='32' height='32' rx='7' fill='#3370ff'/>"
    "<g fill='#ffffff'>"
    "<rect x='9' y='10' width='14' height='2.6' rx='1.3'/>"
    "<rect x='9' y='14.7' width='14' height='2.6' rx='1.3'/>"
    "<rect x='9' y='19.4' width='9' height='2.6' rx='1.3'/>"
    "</g></svg>"
)
FAVICON = "data:image/svg+xml," + urllib.parse.quote(_FAV)


def _png(name):
    return "data:image/png;base64," + base64.b64encode((HERE / "assets" / name).read_bytes()).decode()


# Lark logo as the page cursor. A static CSS cursor is the fallback (no JS, touch);
# with a fine pointer, JS swaps it for #lc, an animated logo that follows the mouse:
# grows in, shrinks to half and spins fast while over a doc card.
KV = "data:image/jpeg;base64," + base64.b64encode((HERE / "assets" / "lark-kv-3d.jpg").read_bytes()).decode()
LOGO = _png("lark-logo.png")
DOLA = _png("dola-logo.png")
CUR1, CUR2, CUR_BIG = _png("hand-32.png"), _png("hand-64.png"), _png("hand-64.png")
CURSOR_CSS = f"""html, body, a, button, [role=tab] {{ cursor: url({CUR1}) 9 1, auto;
  cursor: image-set(url({CUR1}) 1x, url({CUR2}) 2x) 9 1, auto; }}
html.lc-on, html.lc-on * {{ cursor: none !important; }}
#lc {{ position: fixed; left: 0; top: 0; width: 32px; height: 30px; margin: -1px 0 0 -9px;
  pointer-events: none; z-index: 2147483647; opacity: 0; transition: opacity .2s; }}
#lc.on {{ opacity: 1; }}
#lc i {{ display: block; width: 100%; height: 100%; transform: scale(0);
  transition: transform .3s cubic-bezier(.34, 1.56, .64, 1); }}
#lc.on i {{ transform: scale(1); }}
#lc.on.hot i {{ transform: scale(1.18) rotate(-10deg); transform-origin: 9px 1px; }}
#lc b {{ display: block; width: 100%; height: 100%; background: url({CUR_BIG}) center / contain no-repeat; }}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def docs_of(group):
    if "subgroups" in group:
        return [d for sg in group["subgroups"] for d in sg["docs"]]
    return group["docs"]


total_docs = sum(len(docs_of(g)) for g in data["groups"])
LOCK_NOTE = (
    "Thẻ gắn nhãn <b>Cần quyền truy cập</b> hiện chưa mở chia sẻ ra ngoài tổ chức, "
    "vui lòng liên hệ người phụ trách. "
    if any(not d["shared"] for g in data["groups"] for d in docs_of(g))
    else ""
)

PRODUCT = {p["id"]: p["label"] for p in data["products"]}
LEVEL = {"Cơ bản": "lv1", "Trung cấp": "lv2", "Nâng cao": "lv3"}


def attrs(doc):
    """Thuoc tinh chung cho moi phan tu tai lieu, dung cho tab loc chu de."""
    return (
        f'href="{WIKI}{esc(doc["token"])}" target="_blank" rel="noopener" '
        f'data-p="{" ".join(doc["products"])}"'
    )


def meta_row(doc):
    bits = [
        f'<span class="badge p-{p}">{esc(PRODUCT[p])}</span>' for p in doc["products"]
    ] + [
        f'<span class="badge {LEVEL.get(doc["level"], "lv1")}">{esc(doc["level"])}</span>',
        f'<span class="badge lang">{esc(doc["lang"])}</span>',
    ]
    if not doc["shared"]:
        bits.append('<span class="badge lock">Cần quyền truy cập</span>')
    return "".join(bits)


# --------------------------------------------------------------- the doc card
def card(d, sg=None):
    sgattr = f' data-sg="{esc(sg)}"' if sg else ""
    return f"""          <a class="card item"{sgattr} {attrs(d)}>
            <div class="badges">{meta_row(d)}</div>
            <h3>{esc(d['title'])}</h3>
            <p>{esc(d['desc'])}</p>
            <div class="card-foot"><span class="time">{d['minutes']} phút đọc</span><span class="go">Mở tài liệu →</span></div>
          </a>
"""


# ----------------------------------------------------------------- templates
def t_pair(g):
    """Hai bai dinh vi ngang nhau, roi khoi "khi nao dung gi"."""
    feats = "".join(
        f"""        <a class="feature item" {attrs(d)}>
          <div class="badges">{meta_row(d)}</div>
          <h3>{esc(d['title'])}</h3>
          <p>{esc(d['desc'])}</p>
          <div class="feature-foot"><span class="btn">Mở tài liệu →</span><span class="time">{d['minutes']} phút đọc</span></div>
        </a>
"""
        for d in g["docs"]
    )
    cols = "".join(
        f'        <div class="when w-{c["product"]}"><h3>{esc(c["title"])}</h3><ul>'
        + "".join(f"<li>{esc(x)}</li>" for x in c["points"])
        + "</ul></div>\n"
        for c in g["compare"]
    )
    return f"""      <div class="pair">
{feats}      </div>
      <div class="whens">
{cols}      </div>
"""


def t_grid(g):
    if "subgroups" in g:
        tabs = '<button type="button" class="tab on" data-tab="all">Tất cả</button>'
        cards = ""
        for i, sg in enumerate(g["subgroups"]):
            key = f"sg{i}"
            tabs += (
                f'<button type="button" class="tab" data-tab="{key}">'
                f'{esc(sg["name"])}</button>'
            )
            cards += "".join(card(d, sg=key) for d in sg["docs"])
            if not sg["docs"]:
                cards += (
                    f'          <div class="card item soon" data-sg="{key}">'
                    '<div class="badges"><span class="badge lang">Sắp có</span></div>'
                    f'<h3>{esc(sg["name"])}</h3><p>Tài liệu đang được bổ sung.</p></div>\n'
                )
        return f'      <div class="tabs">{tabs}</div>\n      <div class="grid">\n{cards}      </div>\n'
    body = "".join(card(d) for d in g["docs"])
    return f'      <div class="grid">\n{body}      </div>\n'


def t_dark(g):
    chans = "".join(
        f"""          <div class="chan">
            <span class="chan-n">{i}</span>
            <b>{esc(c['name'])}</b><span>{esc(c['desc'])}</span>
          </div>
"""
        for i, c in enumerate(g["channels"], 1)
    )
    links = "".join(
        f"""          <a class="dlink item" {attrs(d)}>
            <span class="dlink-t">{esc(d['title'])}</span>
            <span class="dlink-d">{esc(d['desc'])}</span>
            <span class="arrow">→</span>
          </a>
"""
        for d in g["docs"]
    )
    return f"""      <div class="dark-grid">
        <div class="chans">
{chans}        </div>
        <div class="dlinks">
          <h3 class="dsub">Tài liệu kèm theo</h3>
{links}        </div>
      </div>
"""


TEMPLATES = {"pair": t_pair, "grid": t_grid, "dark": t_dark}

# ------------------------------------------------------------------ assemble
navs, sections = [], []
# Thanh dieu huong: khi xem "Tat ca" chi co Gia tri, Dola, Lark; chon mot san pham thi hien cac muc cua no.
SHORT = {"dola-bat-dau": "Bắt đầu", "dola-su-dung": "Sử dụng", "dola-thuong-mai": "Gói và credit", "dola-quan-tri": "Quản trị",
         "dola-tich-hop": "Tích hợp", "bat-dau": "Onboarding", "tinh-nang": "Tính năng", "ai": "AI", "trien-khai-ai": "Triển khai AI",
         "quan-tri": "Quản trị", "ho-tro": "Hỗ trợ"}


def nav(label, ids, when):
    hide = "" if when == "" else " off"
    navs.append(f'<a class="nav-item{hide}" href="#{ids[0]}" data-nav="{ids[0]}" data-when="{when}" data-ids="{" ".join(ids)}">{esc(label)}</a>')


of = {p: [g["id"] for g in data["groups"] if g.get("product") == p] for p in ("dola", "lark")}
nav("Giá trị", ["gia-tri"], "")
nav("Dola", of["dola"], "")
nav("Lark", of["lark"], "")
for p, ids in of.items():
    nav("Giá trị", ["gia-tri"], p)
    for i in ids:
        nav(SHORT[i], [i], p)
for g in data["groups"]:
    cls = " ".join(
        filter(
            None,
            [
                "section",
                "tint" if g.get("tint") else "",
                "dark" if g["template"] == "dark" else "",
            ],
        )
    )
    sections.append(
        f"""  <section class="{cls}" id="{esc(g['id'])}">
    <div class="wrap">
      <div class="sec-head">
        {f'<span class="badge p-{g["product"]}">{esc(PRODUCT[g["product"]])}</span><br>' if g.get("product") else ""}<h2>{esc(g['name'])}</h2>
        <p class="lead">{esc(g['lead'])}</p>
      </div>
{TEMPLATES[g['template']](g)}    </div>
  </section>
"""
    )

all_docs = [d for g in data["groups"] for d in docs_of(g)]
COUNT = {p: sum(p in d["products"] for d in all_docs) for p in PRODUCT}
switch = '<a class="sw on" href="#" data-set="" aria-current="true">Tất cả</a>' + "".join(
    f'<a class="sw" href="#{p}" data-set="{p}">{f'<img src="{DOLA}" alt="">' if p == "dola" else ""}{esc(l)}</a>' for p, l in PRODUCT.items()
)
doors = "".join(
    f'<a class="door d-{p["id"]}" href="#{p["id"]}" data-set="{p["id"]}"><b><img class="{p["id"]}-ico" src="{DOLA if p["id"] == "dola" else LOGO}" alt="">{esc(p["title"])}</b>'
    f'<span>{esc(p["door"])}</span><i>{COUNT[p["id"]]} tài liệu →</i></a>'
    for p in data["products"]
)

HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light only">
<meta name="description" content="{esc(meta['subtitle'])}">
<meta property="og:title" content="{esc(meta['title'])}">
<meta property="og:description" content="{esc(meta['subtitle'])}">
<meta property="og:type" content="website">
<link rel="icon" href="{FAVICON}">
<title>{esc(meta['title'])}</title>
<style>
:root {{
  --bg: #ffffff;
  --tint: #f3f6fc;
  --ink: #01143e;
  --text: #10162b;
  --muted: #5b6273;
  --line: #e6e9f0;
  --line-soft: #eef1f7;
  --brand: #3370ff;
  --brand-dk: #1d54e0;
  --brand-soft: #eaf0ff;
  --warn: #b5271f;
  --warn-soft: #fdeceb;
  --r-sm: 8px;
  --r-md: 14px;
  --r-full: 999px;
}}
* {{ box-sizing: border-box; margin: 0; }}
html {{ scroll-behavior: smooth; background: var(--bg); }}
{CURSOR_CSS}
body {{
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", Roboto, Helvetica, Arial, sans-serif;
  font-size: 15px; line-height: 1.62; -webkit-font-smoothing: antialiased;
}}
a {{ color: inherit; text-decoration: none; }}
.wrap {{ max-width: 1140px; margin: 0 auto; padding: 0 24px; }}

:focus-visible {{ outline: 2px solid var(--brand); outline-offset: 2px; border-radius: var(--r-sm); }}
.section.dark :focus-visible {{ outline-color: #7ea3ff; }}

/* ============ header ============ */
header {{
  position: sticky; top: 0; z-index: 30; background: rgba(255,255,255,.92);
  backdrop-filter: saturate(180%) blur(12px); border-bottom: 1px solid var(--line);
}}
.head-in {{ display: flex; align-items: center; gap: 28px; height: 62px; }}
.logo {{ font-size: 16px; font-weight: 700; letter-spacing: -.02em; white-space: nowrap; }}
.logo b {{ color: var(--brand); }}
nav {{ display: flex; gap: 22px; overflow-x: auto; flex: 1; scrollbar-width: none; }}
nav::-webkit-scrollbar {{ display: none; }}
.nav-item {{
  position: relative; font-size: 13.5px; font-weight: 500; color: var(--muted);
  white-space: nowrap; padding: 20px 0; transition: color .2s;
}}
.nav-item::before {{
  content: ""; position: absolute; right: 0; bottom: 16px; width: 0; height: 2px;
  background: var(--brand); transition: width .35s ease;
}}
.nav-item:hover {{ color: var(--text); }}
.nav-item:hover::before, .nav-item.on::before {{ width: 100%; left: 0; }}
.nav-item.on {{ color: var(--brand); font-weight: 600; }}

/* ============ hero (huong A: Sky Studio) ============ */
.hero-band {{
  background: radial-gradient(900px 520px at 85% -8%, #8fc6ff 0, transparent 62%),
    linear-gradient(180deg, #d4e8ff, #f3f8ff 78%, #fff);
  overflow: hidden;
}}
.hero {{ padding-block: 64px 46px; }}
.hero-grid {{ display: grid; grid-template-columns: .95fr 1.25fr; gap: 40px; align-items: center; perspective: 1500px; }}
.eyebrow {{
  display: inline-block; padding: 6px 14px; border-radius: var(--r-full); background: #fff;
  font-size: 13px; font-weight: 600; color: var(--brand); box-shadow: 0 6px 16px -8px rgba(30,70,190,.4);
}}
.hero h1 {{ font-size: 58px; line-height: 1; letter-spacing: -.035em; font-weight: 800; margin: 18px 0 16px; }}
.hero h1 em {{
  font-style: normal; background: linear-gradient(90deg, var(--brand), #19c3b0);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}}
.hero p {{ font-size: 16px; color: #3f4f78; max-width: 46ch; }}
.hero-cta {{ display: flex; gap: 18px; align-items: center; margin-top: 26px; font-size: 14px; color: #3f4f78; }}
.cta {{
  display: inline-flex; padding: 12px 22px; border-radius: var(--r-full); background: var(--brand); color: #fff;
  font-weight: 600; font-size: 15px; box-shadow: 0 10px 0 -4px #1f4fc9, 0 18px 28px -10px rgba(36,84,220,.55);
  transition: transform .15s, box-shadow .15s;
}}
.cta:hover {{ transform: translateY(-2px); }}
.cta:active {{ transform: translateY(4px); box-shadow: 0 4px 0 -4px #1f4fc9; }}
.kvwrap {{
  position: relative; transform-style: preserve-3d;
  transform: rotateY(calc(-9deg + var(--ry, 0deg))) rotateX(calc(3deg + var(--rx, 0deg)));
  transition: transform .18s ease-out;
}}
.kv {{
  border-radius: 36px; overflow: hidden; aspect-ratio: 4/3;
  box-shadow: 0 50px 70px -30px rgba(25,60,170,.6), 0 0 0 8px rgba(255,255,255,.65);
}}
.kv img {{ width: 100%; height: 100%; object-fit: cover; display: block; transform: scale(1.12); transform-origin: 30% 20%; }}
.chip {{
  position: absolute; display: flex; align-items: center; gap: 10px; padding: 10px 16px; border-radius: 20px;
  background: rgba(255,255,255,.84); backdrop-filter: blur(10px); font-weight: 600; font-size: 14px;
  box-shadow: 0 22px 34px -14px rgba(20,50,150,.5); color: var(--ink);
}}
.chip img {{ width: 30px; height: 24px; object-fit: contain; }}
.c1 {{ left: -34px; top: 36px; transform: translateZ(90px); }}
.dot {{ width: 10px; height: 10px; border-radius: 50%; background: #ff7a3d; }}
.dot.t {{ background: #19c3b0; }}

/* ============ section shell ============ */
.section {{ padding: 74px 0; scroll-margin-top: 62px; }}
.section.tint {{ background: var(--tint); }}
.sec-head {{ margin-bottom: 34px; max-width: 70ch; }}
.sec-head h2 {{
  font-size: 27px; font-weight: 700; letter-spacing: -.025em; position: relative;
  display: inline-block; padding-bottom: 9px;
}}
.sec-head h2::before {{
  content: ""; position: absolute; left: 0; right: 42%; bottom: 0; height: 2px; background: var(--brand);
}}
.lead {{ margin-top: 10px; font-size: 14.5px; color: var(--muted); }}

/* shared bits */
.badges {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.badge {{ font-size: 10.5px; font-weight: 600; padding: 3px 8px; border-radius: var(--r-sm); white-space: nowrap; }}
.lv1 {{ background: var(--brand-soft); color: var(--brand-dk); }}
.lv2 {{ background: #d6e4ff; color: #1a49c4; }}
.lv3 {{ background: var(--brand-dk); color: #fff; }}
.lang {{ background: #eef1f7; color: var(--muted); }}
.lock {{ background: var(--warn-soft); color: var(--warn); }}
.time {{ font-size: 12px; color: var(--muted); white-space: nowrap; }}
.go {{ font-size: 12.5px; font-weight: 600; color: var(--brand); }}
.arrow {{ color: var(--muted); font-size: 17px; transition: transform .2s, color .2s; }}

/* ============ pair (nhom dau) ============ */
.feature {{
  display: flex; flex-direction: column; gap: 12px; padding: 34px 34px 30px;
  background: var(--ink); border-radius: var(--r-md); color: #fff;
  transition: transform .22s;
}}
.feature:hover {{ transform: translateY(-3px); }}
.feature h3 {{ font-size: 25px; line-height: 1.25; letter-spacing: -.02em; }}
.feature p {{ font-size: 14px; color: #c2ccdf; line-height: 1.65; flex: 1; }}
.feature-foot {{ display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }}
.feature .badge {{ background: rgba(255,255,255,.16); color: #e4ebfa; }}
.feature .lv3 {{ background: #4a80ff; color: #fff; }}
.feature .lock {{ background: rgba(255,150,144,.22); color: #ffc0bc; }}
.feature .time {{ color: #9aa6bf; }}
.btn {{
  align-self: flex-start; margin-top: 6px; padding: 10px 20px; border-radius: var(--r-sm);
  background: var(--brand); color: #fff; font-size: 13px; font-weight: 600;
  transition: background .2s;
}}
.feature:hover .btn {{ background: #4a80ff; }}

/* ============ grid (cac nhom giua) ============ */
.tabs {{ display: flex; flex-wrap: wrap; gap: 6px 22px; margin-bottom: 22px; }}
.tab {{
  -webkit-appearance: none; appearance: none; background: none; border: none; font: inherit;
  padding: 0 0 5px; font-size: 13.5px; font-weight: 600; color: var(--muted);
  border-bottom: 2px solid transparent; transition: color .2s, border-color .2s;
}}
.tab:hover {{ color: var(--text); }}
.tab.on {{ color: var(--brand); border-bottom-color: var(--brand); }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(258px, 1fr)); gap: 22px; }}
.card {{
  display: flex; flex-direction: column; gap: 9px; padding: 22px 22px 17px; background: #fff;
  border: 1px solid rgba(255,255,255,.9); border-radius: 28px; position: relative; overflow: hidden;
  box-shadow: 0 26px 36px -22px rgba(25,60,170,.45), 0 0 0 1px var(--line-soft);
}}
.card::after {{
  content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0; transition: opacity .2s;
  background: radial-gradient(240px circle at var(--mx, 50%) var(--my, 0%), rgba(51,112,255,.14), transparent 60%);
}}
.card:hover {{
  box-shadow: 0 40px 50px -24px rgba(25,60,170,.6), 0 0 0 1px #d3ddf5;
}}
.card:hover::after {{ opacity: 1; }}
.card h3 {{ font-size: 16px; letter-spacing: -.015em; line-height: 1.35; }}
.card p {{
  font-size: 13.5px; color: var(--muted); flex: 1;
  display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden;
}}
.card-foot {{ display: flex; justify-content: space-between; align-items: center; padding-top: 11px; border-top: 1px solid var(--line-soft); }}
.card .go {{ opacity: 0; transform: translateX(-4px); transition: opacity .2s, transform .2s; }}
.card:hover .go {{ opacity: 1; transform: none; }}

/* ============ dark band (nhom cuoi) ============ */
.section.dark {{ background: var(--ink); color: #fff; }}
.section.dark .lead {{ color: #aeb9cf; }}
.section.dark h2::before {{ background: #7ea3ff; }}
.dark-grid {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 44px; }}
.chans {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-content: start; }}
.chan {{
  padding: 18px 18px 16px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
  border-radius: var(--r-md);
}}
.chan-n {{
  display: inline-flex; align-items: center; justify-content: center; width: 22px; height: 22px;
  border-radius: var(--r-full); background: rgba(126,163,255,.2); color: #a9c2ff; font-size: 11.5px; font-weight: 700;
  margin-bottom: 8px;
}}
.chan b {{ display: block; font-size: 14.5px; margin: 0 0 5px; }}
.chan span {{ font-size: 12.5px; color: #aeb9cf; line-height: 1.55; }}
.dsub {{ font-size: 12.5px; font-weight: 600; color: #9db2d8; margin-bottom: 12px; }}
.dlink {{
  display: grid; grid-template-columns: 1fr auto; align-items: center; gap: 10px;
  padding: 13px 0; border-bottom: 1px solid rgba(255,255,255,.1); transition: transform .2s;
}}
.dlink:hover {{ transform: translateX(6px); }}
.dlink-t {{ grid-column: 1; grid-row: 1; font-size: 14.5px; font-weight: 600; }}
.dlink-d {{
  grid-column: 1; grid-row: 2; font-size: 12.5px; color: #aeb9cf; line-height: 1.5;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}
.dlink .arrow {{ grid-column: 2; grid-row: 1 / 3; align-self: center; color: #8ea0c0; }}
.dlink:hover .arrow {{ color: #fff; }}

/* ============ footer ============ */
footer {{ background: #000c26; color: #97a1b8; padding: 34px 0; font-size: 12.5px; line-height: 1.75; }}
footer b {{ color: #cbd3e2; }}
.empty {{ display: none; padding: 70px 0; text-align: center; color: var(--muted); font-size: 14.5px; }}
.hide {{ display: none !important; }}

/* ============ responsive ============ */
@media (max-width: 900px) {{
  .hero-grid {{ grid-template-columns: 1fr; gap: 44px; }}
  .hero h1 {{ font-size: 38px; }}
  .kvwrap {{ transform: none; }}
  .c1 {{ left: -8px; }}
  .dark-grid {{ grid-template-columns: 1fr; }}
  .section {{ padding: 54px 0; }}
}}
@media (max-width: 600px) {{
  .wrap {{ padding: 0 16px; }}
  .head-in {{ gap: 16px; }}
  .grid {{ grid-template-columns: 1fr; }}
  .chans {{ grid-template-columns: 1fr; }}
  .feature {{ padding: 26px 22px 24px; }}
  .feature h3 {{ font-size: 21px; }}
  .card .go {{ opacity: 1; transform: none; }}
}}

@media (prefers-reduced-motion: reduce) {{
  html {{ scroll-behavior: auto; }}
  *, *::before, *::after {{
    transition-duration: .001ms !important;
    animation-duration: .001ms !important;
    animation-iteration-count: 1 !important;
  }}
}}
</style>
</head>
<body>

<header>
  <div class="wrap head-in">
    <a class="logo" href="#" data-set="">Thư viện <b>Lark và Dola</b></a>
    <nav aria-label="Mục">{''.join(navs)}</nav>
    <div class="switch" role="group" aria-label="Chọn sản phẩm">{switch}</div>
  </div>
</header>

<div class="hero-band">
<div class="wrap hero">
  <div class="hero-grid" id="hero">
    <div>
      <span class="eyebrow">Dành cho partner và khách hàng tại Việt Nam</span>
      <h1><span id="h1p">Thư viện Lark và Dola</span> <em>tiếng Việt</em></h1>
      <p>{esc(meta['subtitle'])}</p>
      <div class="doors">{doors}</div>
    </div>
    <div class="kvwrap" id="kvwrap" aria-hidden="true">
      <div class="kv"><img src="{KV}" alt=""></div>
      <div class="chip c1"><img src="{LOGO}" alt="">Lark</div>
      <div class="chip c2"><img class="dola-ico" src="{DOLA}" alt="">Dola</div>
    </div>
  </div>
  <!--RING-->
</div>
</div>

{''.join(sections)}
<div class="wrap"><div class="empty" id="empty">Chưa có tài liệu nào ở đây.</div></div>

<footer>
  <div class="wrap">
    {esc(meta['credit'])}.<br>
    Nội dung chi tiết nằm trong tài liệu gốc trên Lark, trang này chỉ là mục lục.{('<br>' + LOCK_NOTE) if LOCK_NOTE else ''}
  </div>
</footer>

<script>
(function () {{
  var sets = [].slice.call(document.querySelectorAll('[data-set]')), h1 = document.getElementById('h1p');
  var NAMES = {{ '': 'Thư viện Lark\\u00a0và\\u00a0Dola', lark: 'Thư viện Lark', dola: 'Thư viện Dola' }};
  var tabs = [].slice.call(document.querySelectorAll('.tab'));
  var items = [].slice.call(document.querySelectorAll('.item'));
  var sections = [].slice.call(document.querySelectorAll('.section'));
  var navs = [].slice.call(document.querySelectorAll('.nav-item'));
  var empty = document.getElementById('empty');
  var product = '';

  function apply() {{
    var shown = 0;
    items.forEach(function (el) {{
      var okT = !product || !el.dataset.p || el.dataset.p.split(' ').indexOf(product) > -1;
      var sec = el.closest('.section'), tab = sec.dataset.tab || 'all';
      var okG = !el.dataset.sg || tab === 'all' || el.dataset.sg === tab;
      var on = okT && okG;
      el.classList.toggle('hide', !on);
      if (on) shown++;
    }});
    sections.forEach(function (s) {{
      s.classList.toggle('hide', s.querySelectorAll('.item:not(.hide)').length === 0);
    }});
    navs.forEach(function (n) {{
      n.classList.toggle('off', n.dataset.when !== product);
      var all = n.dataset.ids.split(' ').every(function (id) {{
        var sec = document.getElementById(id);
        return !sec || sec.classList.contains('hide');
      }});
      n.classList.toggle('hide', all);
    }});
    if (window.ringBuild) window.ringBuild(product);
    empty.style.display = shown === 0 ? 'block' : 'none';
  }}

  // #lark and #dola are shareable links that open the page filtered to one product.
  function choose(p) {{
    if (p === product) return;
    product = p;
    sections.forEach(function (s) {{ delete s.dataset.tab; }});
    tabs.forEach(function (o) {{ o.classList.toggle('on', o.dataset.tab === 'all'); }});
    h1.textContent = NAMES[p];
    sets.forEach(function (o) {{
      var on = o.dataset.set === p;
      o.classList.toggle('on', on);
      if (on && !o.classList.contains('logo')) o.setAttribute('aria-current', 'true'); else o.removeAttribute('aria-current');
    }});
    apply();
  }}
  sets.forEach(function (b) {{
    b.addEventListener('click', function (e) {{
      e.preventDefault();
      choose(b.dataset.set);
      try {{ history.replaceState(null, '', b.dataset.set ? '#' + b.dataset.set : location.pathname + location.search); }} catch (_) {{}}
      if (b.classList.contains('door')) document.getElementById('ring').scrollIntoView({{ block: 'center' }});
      else scrollTo(0, 0);
    }});
  }});
  function fromHash() {{
    var h = location.hash.slice(1), sec = h && document.getElementById(h);
    if (h === 'lark' || h === 'dola') choose(h);
    else if (sec && sec.classList.contains('hide')) {{ choose(''); sec.scrollIntoView(); }}
  }}
  addEventListener('hashchange', fromHash);
  addEventListener('DOMContentLoaded', fromHash);
  tabs.forEach(function (t) {{
    t.addEventListener('click', function () {{
      var sec = t.closest('.section');
      sec.dataset.tab = t.dataset.tab;
      tabs.forEach(function (o) {{ if (sec.contains(o)) o.classList.toggle('on', o === t); }});
      apply();
    }});
  }});

  var io = new IntersectionObserver(function (es) {{
    es.forEach(function (e) {{
      if (!e.isIntersecting) return;
      navs.forEach(function (n) {{ n.classList.toggle('on', n.dataset.ids.split(' ').indexOf(e.target.id) > -1); }});
    }});
  }}, {{ rootMargin: '-20% 0px -70% 0px' }});
  sections.forEach(function (s) {{ io.observe(s); }});
}})();
(function () {{
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  var hero = document.getElementById('hero'), kv = document.getElementById('kvwrap');
  hero.addEventListener('pointermove', function (e) {{
    var r = hero.getBoundingClientRect();
    kv.style.setProperty('--ry', (((e.clientX - r.left) / r.width - .5) * 14).toFixed(2) + 'deg');
    kv.style.setProperty('--rx', (-((e.clientY - r.top) / r.height - .5) * 10).toFixed(2) + 'deg');
  }});
  hero.addEventListener('pointerleave', function () {{ kv.style.setProperty('--ry', '0deg'); kv.style.setProperty('--rx', '0deg'); }});
}})();
(function () {{
  if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  var c =document.createElement('div');
  c.id = 'lc'; c.setAttribute('aria-hidden', 'true'); c.innerHTML = '<i><b></b></i>';
  document.body.appendChild(c);
  document.documentElement.classList.add('lc-on');
  var x = 0, y = 0, raf = 0;
  function draw() {{ raf = 0; c.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)'; }}
  addEventListener('pointermove', function (e) {{
    x = e.clientX; y = e.clientY;
    if (!c.classList.contains('on')) {{ draw(); c.classList.add('on'); }}
    else if (!raf) raf = requestAnimationFrame(draw);
    c.classList.toggle('hot', !!(e.target.closest && e.target.closest('a.item')));
  }}, {{ passive: true }});
  document.addEventListener('mouseleave', function () {{ c.classList.remove('on', 'hot'); }});
  addEventListener('blur', function () {{ c.classList.remove('on', 'hot'); }});
}})();
</script>
</body>
</html>
"""

# Huong D (Ring Shelf): hero xanh + vong xoay 3D o tren, cac nhom bai van nam ben duoi. Day la thiet ke chinh thuc.
D_CSS = """
.hero-band { background: radial-gradient(800px 500px at 20% 0, #4d82f5, transparent 65%), linear-gradient(180deg, #2c5fe0, #2756d6); color: #fff; }
.hero h1 { color: #fff; } .hero h1 em { background: none; color: #ffd7bd; -webkit-text-fill-color: #ffd7bd; }
.hero p, .hero-cta { color: #dbe5ff; }
.eyebrow { background: rgba(255,255,255,.18); color: #fff; box-shadow: none; }
.cta { background: #ff8a4c; color: #2a1608; box-shadow: 0 7px 0 #c25a21, 0 16px 24px -8px rgba(0,0,0,.4); }
.cta:active { box-shadow: 0 2px 0 #c25a21; }
.kv { box-shadow: 0 0 0 8px rgba(255,255,255,.22), 0 40px 50px -26px rgba(0,10,80,.7); }
.chip { color: #0c1b52; }
.ring-gap { height: 44px; }
.ring { position: relative; touch-action: pan-y; user-select: none; -webkit-user-select: none; }
.spin { position: absolute; inset: 0; perspective: 1300px; }
/* xoe bai: moi the la mot khoi rieng, .e1-.e4 la cac lop tao do day, .s la lop to toi khi the lui ra sau */
.rc { position: absolute; left: 50%; top: 50%; width: 290px; height: 240px; margin: -120px 0 0 -145px; display: block; color: #0c1b52; transform-style: preserve-3d; will-change: transform; -webkit-user-drag: none; }
.rc > * { position: absolute; inset: 0; border-radius: 24px; }
.rc .e { background: #a9bbee; }
.rc .e1 { transform: translateZ(-12px); background: #8ea5e6; box-shadow: 0 30px 44px -14px rgba(0,10,80,.5); }
.rc .e2 { transform: translateZ(-9px); }
.rc .e3 { transform: translateZ(-6px); }
.rc .e4 { transform: translateZ(-3px); background: #c9d5f7; }
.rc .s { background: #17338f; opacity: 0; pointer-events: none; transform: translateZ(.5px); }
.rf { background: #fff; display: flex; flex-direction: column; gap: 9px; padding: 20px; overflow: hidden; }
.rf h3 { font-size: 18px; line-height: 1.28; letter-spacing: -.015em; }
.rf p { font-size: 13px; line-height: 1.55; color: #46557f; display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; }
.rf .time { margin-top: auto; color: #1d54e0; font-weight: 600; }
/* bouncing hover */
@keyframes bounce { 0% { translate: 0 0; } 28% { translate: 0 -16px; } 50% { translate: 0 2px; } 68% { translate: 0 -7px; } 84% { translate: 0 1px; } 100% { translate: 0 0; } }
@media (prefers-reduced-motion: no-preference) {
  .feature:hover, .dlink:hover { animation: bounce .7s ease-out; }
}
.deco { position: absolute; inset: 0; pointer-events: none; z-index: 0; }
.di { position: absolute; height: auto; will-change: transform; }
@media (max-width: 1000px) { .deco { display: none; } }
.rnav {
  position: absolute; top: 46%; width: 52px; height: 52px; margin-top: -26px; border: 0; border-radius: 50%; z-index: 200;
  background: #fff; color: #0c1b52; font-size: 24px; font-weight: 700; box-shadow: 0 7px 0 #aebfee, 0 16px 20px -8px rgba(0,10,80,.6);
}
.rnav:active { transform: translateY(4px); box-shadow: 0 3px 0 #aebfee; }
.rnav.l { left: 4px; } .rnav.r { right: 4px; }
header { background: rgba(23,59,158,.84); border-bottom: 1px solid rgba(255,255,255,.14); }
.logo { color: #fff; } .logo b { color: #ffd7bd; }
.nav-item { color: #dbe5ff; } .nav-item:hover { color: #fff; } .nav-item::before { background: #ff8a4c; }
.nav-item.on { color: #fff; }
header :focus-visible { outline-color: #fff; }
html { background: #173b9e; }
body { background: linear-gradient(180deg, #2756d6 0, #1f4cc4 45%, #173b9e 100%); }
.section { color: #fff; }
.section.tint { background: rgba(0,10,80,.2); }
.sec-head h2 { color: #fff; }
.sec-head h2::before { background: #ff8a4c; height: 3px; border-radius: 2px; }
.lead { color: #dbe5ff; }
.tabs { gap: 10px; margin-bottom: 26px; }
.tab { padding: 9px 18px; color: #fff; background: rgba(255,255,255,.16); border-radius: 999px; border-bottom: 0; box-shadow: 0 5px 0 rgba(0,20,100,.35); transition: transform .12s, box-shadow .12s, background .12s; }
.tab:hover { color: #fff; background: rgba(255,255,255,.26); }
.tab:active { transform: translateY(3px); box-shadow: 0 2px 0 rgba(0,20,100,.35); }
.tab.on { background: #fff; color: #0c1b52; box-shadow: 0 5px 0 #aebfee; }
.card { background: #fff; border: 0; border-radius: 28px; box-shadow: 0 10px 0 #9db3ee, 0 34px 36px -20px rgba(0,10,80,.7); color: #0c1b52; }
.card::after { display: none; }
.card h3 { color: #0c1b52; }
.card:hover { box-shadow: 0 10px 0 #9db3ee, 0 46px 46px -20px rgba(0,10,80,.8); }
.card:active { box-shadow: 0 5px 0 #9db3ee, 0 34px 36px -20px rgba(0,10,80,.7); }
.feature { background: #fff; color: #0c1b52; border-radius: 28px; box-shadow: 0 12px 0 #9db3ee, 0 38px 40px -20px rgba(0,10,80,.7); }
.feature p { color: #46557f; }
.feature .badge { background: var(--brand-soft); color: var(--brand-dk); }
.feature .lv3 { background: var(--brand-dk); color: #fff; }
.feature .lang { background: #eef1f7; color: #5b6273; }
.feature .lock { background: var(--warn-soft); color: var(--warn); }
.feature .time { color: #5b6273; }
.btn { background: #ff8a4c; color: #2a1608; border-radius: 999px; padding: 11px 22px; box-shadow: 0 5px 0 #c25a21; }
.feature:hover .btn { background: #ff9a62; }
.section.dark { background: #0b1a52; }
.empty { color: #dbe5ff; }
.hero p.ring-hint { text-align: center; font-size: 13px; color: #dbe5ff; max-width: none; margin: 0; padding-bottom: 30px; }
.card.soon { background: rgba(255,255,255,.14); color: #fff; box-shadow: inset 0 0 0 2px rgba(255,255,255,.4); min-height: 140px; }
.card.soon h3 { color: #fff; } .card.soon p { color: #dbe5ff; }
.card.soon .badge { background: rgba(255,255,255,.2); color: #fff; }
.card.soon:hover { transform: none; box-shadow: inset 0 0 0 2px rgba(255,255,255,.4); }
/* khoang cach gon hon */
.hero { padding-block: 40px 16px; }
.ring-gap { height: 20px; }
.ring { height: 350px; }
.rnav { top: 50%; }
.hero p.ring-hint { padding-bottom: 20px; }
.section { padding: 48px 0; }
.sec-head { margin-bottom: 24px; }
.sec-head h2 { font-size: 25px; }
.tabs { margin-bottom: 18px; }
.grid { gap: 20px; }
.dark-grid { gap: 32px; }
.feature { padding: 28px 28px 24px; }
footer { padding: 26px 0; }
@media (max-width: 900px) { .hero { padding-block: 28px 12px; } .section { padding: 36px 0; } }
/* ============ Lark + Dola ============ */
:root { --dola: #6b3fc4; --dola-soft: #efe6ff; --dola-edge: #bf94ff; }
.door b { display: flex; align-items: center; gap: 8px; }
.door b img { width: 28px; height: 28px; object-fit: contain; border-radius: 8px; }
.chip img.dola-ico { width: 30px; height: 30px; border-radius: 9px; }
.sw { display: flex; align-items: center; gap: 6px; }
.sw img { width: 20px; height: 20px; border-radius: 6px; }
.grid { grid-template-columns: repeat(auto-fit, minmax(min(100%, 310px), 1fr)); }
.badge.p-lark { background: var(--brand-dk); color: #fff; }
.badge.p-dola { background: var(--dola); color: #fff; }
.lv3 { background: #c3d5ff; color: #143a9e; } .feature .lv3 { background: #c3d5ff; color: #143a9e; }
.feature .badge.p-lark { background: var(--brand-dk); color: #fff; }
.feature .badge.p-dola { background: var(--dola); color: #fff; }
.card[data-p="dola"], .card[data-p="dola"]:hover { box-shadow: 0 10px 0 var(--dola-edge), 0 34px 36px -20px rgba(0,10,80,.7); }
.feature[data-p="dola"] { box-shadow: 0 12px 0 var(--dola-edge), 0 38px 40px -20px rgba(0,10,80,.7); }
.rc.dola .e { background: #d3baff; } .rc.dola .e1 { background: var(--dola-edge); } .rc.dola .e4 { background: #e6d9ff; }
.pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 20px; }
.feature-foot { justify-content: space-between; margin-top: 4px; }
.btn { margin-top: 0; }
.whens { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; margin-top: 40px; }
.when { border-top: 3px solid #a9c2ff; padding-top: 14px; }
.when.w-dola { border-color: #c9a6ff; } .when.w-both { border-color: #ff8a4c; }
.when h3 { font-size: 17px; margin-bottom: 8px; }
.when ul { padding-left: 18px; color: #dbe5ff; font-size: 14.5px; }
.when li + li { margin-top: 6px; }
.hero h1 { font-size: 52px; line-height: 1.06; }
.hero h1 em { display: block; }
.doors { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 26px; }
.door { display: flex; flex-direction: column; gap: 4px; padding: 16px 18px; border-radius: 22px; background: #fff; color: #0c1b52; box-shadow: 0 7px 0 #9db3ee, 0 18px 24px -10px rgba(0,10,80,.5); transition: transform .15s, box-shadow .15s; }
.door b { font-size: 17px; letter-spacing: -.01em; }
.door span { font-size: 13px; line-height: 1.45; color: #46557f; flex: 1; }
.door i { font-style: normal; font-size: 13px; font-weight: 600; color: var(--brand-dk); margin-top: 6px; }
.door.d-dola { box-shadow: 0 7px 0 var(--dola-edge), 0 18px 24px -10px rgba(0,10,80,.5); }
.door.d-dola i { color: var(--dola); }
.door:hover { transform: translateY(-2px); } .door:active { transform: translateY(4px); }
.door.on { outline: 3px solid #ff8a4c; outline-offset: 3px; }
.c2 { right: -14px; bottom: 34px; transform: translateZ(70px); }
.head-in { gap: 24px; }
nav { gap: 20px; }
.switch { display: flex; flex: none; padding: 3px; border-radius: 999px; background: rgba(0,15,90,.35); }
.sw { padding: 7px 14px; border-radius: 999px; font-size: 13.5px; font-weight: 600; color: #dbe5ff; white-space: nowrap; }
.sw:hover { color: #fff; }
.sw.on { background: #fff; color: #0c1b52; }
.section { scroll-margin-top: 62px; }
.nav-item.off { display: none; }
.sec-head .badge { display: inline-block; margin-bottom: 8px; }
@media (max-width: 1080px) {
  .head-in { flex-wrap: wrap; height: auto; gap: 0 16px; padding-top: 10px; }
  .switch { margin-left: auto; }
  nav { order: 3; flex: 1 0 100%; }
  .nav-item { padding: 12px 0 14px; } .nav-item::before { bottom: 8px; }
  .section { scroll-margin-top: 100px; }
}
@media (max-width: 900px) {
  .hero h1 { font-size: 38px; }
  .c1 { left: 12px; top: 14px; } .c2 { right: 12px; bottom: 14px; }
  .kvwrap { margin: 0 8px; }
  .whens { grid-template-columns: 1fr; gap: 24px; }
}
@media (max-width: 600px) {
  .ring { height: 390px; } .spin { bottom: 60px; }
  .rnav { top: auto; bottom: 0; width: 46px; height: 46px; } .rnav.l { left: calc(50% - 58px); } .rnav.r { right: calc(50% - 58px); }
  .hero p.ring-hint { margin-top: 20px; }
}
@media (max-width: 420px) { .sw img { display: none; } .logo { font-size: 14.5px; } .sw { padding: 7px 11px; font-size: 13px; } .hero h1 { font-size: 34px; } .door { padding: 14px; } }
"""
D_JS = """
(function () {{
  var DATA = __RING__, spin = document.getElementById('spin'), ring = document.getElementById('ring');
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var list = [], cards = [], n = 0, loop = false;
  function esc(t) {{ return t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }}
  /* lo xo: tinh theo thoi gian that nen 60Hz hay 120Hz deu nhu nhau */
  function Spring(v, k, r) {{ this.x = this.t = v; this.v = 0; this.k = k; this.c = 2 * r * Math.sqrt(k); }}
  Spring.prototype.step = function (dt) {{
    if (calm) {{ this.x = this.t; this.v = 0; return false; }}
    for (var m = Math.max(1, Math.ceil(dt * 240)), h = dt / m; m--;) {{ this.v += (this.k * (this.t - this.x) - this.c * this.v) * h; this.x += this.v * h; }}
    if (Math.abs(this.v) < .002 && Math.abs(this.t - this.x) < .0005) {{ this.x = this.t; this.v = 0; return false; }}
    return true;
  }};
  var pos = new Spring(0, 130, .74), tx = new Spring(0, 140, .85), ty = new Spring(0, 140, .85), lift = new Spring(0, 170, .7);
  var W = ring.clientWidth, drag = null, moved = 0, raf = 0, last = 0, shown = 0;
  window.ringBuild = function (p) {{
    list = DATA.filter(function (d) {{ return !p || d.p.indexOf(p) > -1; }}).slice(0, 8);
    n = list.length; loop = n >= 5;
    spin.innerHTML = list.map(function (d, i) {{
      return '<a class="rc' + (d.p[0] === 'dola' ? ' dola' : '') + '" draggable="false" href="' + d.u + '" target="_blank" rel="noopener" data-i="' + i + '"><i class="e e1"></i><i class="e e2"></i><i class="e e3"></i><i class="e e4"></i><div class="rf">' +
        '<div class="badges">' + d.p.map(function (p) {{ return '<span class="badge p-' + p + '">' + (p === 'dola' ? 'Dola' : 'Lark') + '</span>'; }}).join('') + '<span class="badge ' + d.lv + '">' + esc(d.l) + '</span></div><h3>' + esc(d.t) + '</h3><p>' + esc(d.d) +
        '</p><span class="time">' + d.m + ' phút đọc</span></div><i class="s"></i></a>';
    }}).join('');
    cards = [].map.call(spin.children, function (el) {{ return {{ el: el, s: el.lastChild, kids: [].slice.call(el.children, 0, -1), z: null, o: 1 }}; }});
    pos.x = pos.t = pos.v = shown = 0; draw(); decorate();
  }};
  /* vi tri cua the cach the chinh d buoc: lech ngang, ha thap dan, nghieng dan */
  function pose(d) {{
    var a = Math.abs(d), t = Math.sin(Math.min(a, 1) * Math.PI / 2), f = Math.min(1, Math.max(.5, W / 900));
    return {{ x: d * 122 * f, y: a * a * 9 - (1 - t) * 12, z: -a * 46, rz: d * 6.5, sh: Math.min(.4, a * .13), o: 1 - Math.max(0, Math.min(1, (a - 2.3) / .6)) }};
  }}
  function off(i) {{ var d = i - pos.x; if (loop) d = ((d + n / 2) % n + n) % n - n / 2; return d; }}
  function draw() {{
    cards.forEach(function (c, i) {{
      var d = off(i), p = pose(d), near = Math.max(0, 1 - Math.abs(d) * 1.6);
      c.el.style.transform = 'translate3d(' + p.x.toFixed(2) + 'px,' + (p.y - lift.x * near * 8).toFixed(2) + 'px,' + (p.z + lift.x * near * 26).toFixed(2) + 'px) rotateZ(' + p.rz.toFixed(3) + 'deg) rotateY(' + (ty.x * near).toFixed(3) + 'deg) rotateX(' + (tx.x * near).toFixed(3) + 'deg)';
      var z = 100 - Math.round(Math.abs(d) * 10);
      if (z !== c.z) c.el.style.zIndex = c.z = z;
      c.s.style.opacity = p.sh.toFixed(3);
      if (p.o !== c.o) {{ c.o = p.o; c.kids.forEach(function (k) {{ k.style.opacity = p.o; }}); c.el.style.visibility = p.o < .01 ? 'hidden' : ''; }}
      if (p.o < 1) c.s.style.opacity = (p.sh * p.o).toFixed(3);
    }});
  }}
  function frame(now) {{
    var dt = Math.min(.05, (now - last) / 1000 || .016); last = now;
    var busy = [pos, tx, ty, lift].map(function (s) {{ return s.step(dt); }}).some(Boolean);
    draw();
    if (Math.abs(pos.t - pos.x) < .06 && !drag && Math.round(pos.t) !== shown) {{ shown = Math.round(pos.t); decorate(); }}
    raf = busy || drag ? requestAnimationFrame(frame) : 0;
  }}
  function wake() {{ if (!raf) {{ last = performance.now(); raf = requestAnimationFrame(frame); }} }}
  function clamp(t) {{ return loop ? t : Math.max(0, Math.min(n - 1, t)); }}
  function go(k) {{ pos.t = clamp(Math.round(pos.t) + k); wake(); }}

  /* bieu tuong: chi doi khi the da dung han */
  var ICONS = __ICONS__, lastSet = [];
  // 10 vi tri co dinh (% cua vong): 5 ben trai, 5 ben phai doi xung, nam ngoai pham vi bo bai.
  var SLOTS = [[8.4,20],[10.8,35],[8.4,50],[10.8,65],[8.4,80],[91.6,20],[89.2,35],[91.6,50],[89.2,65],[91.6,80]], box = document.getElementById('deco');
  box.innerHTML = SLOTS.map(function (s, j) {{ var z = [32, 40, 48][j % 3]; return '<img class="di" alt="" style="width:' + z + 'px;left:' + s[0] + '%;top:' + s[1] + '%;margin:-' + z / 2 + 'px 0 0 -' + z / 2 + 'px">'; }}).join('');
  function decorate() {{
    var pool = ICONS.map(function (_, i) {{ return i; }}).filter(function (i) {{ return lastSet.indexOf(i) < 0; }}).sort(function () {{ return Math.random() - .5; }});
    lastSet = pool.slice(0, 10);
    [].forEach.call(box.children, function (im, j) {{
      var rot = 'rotate(' + Math.round(Math.random() * 30 - 15) + 'deg)', src = ICONS[lastSet[j]];
      if (calm || !im.src) {{ im.src = src; im.style.transform = rot; return; }}
      im.animate([{{ transform: im.style.transform, opacity: 1 }}, {{ transform: im.style.transform + ' scale(.6)', opacity: 0 }}], {{ duration: 160, delay: j * 22, easing: 'ease-in', fill: 'both' }}).onfinish = function () {{
        this.cancel(); im.src = src; im.style.transform = rot;
        im.animate([{{ transform: rot + ' scale(.6)', opacity: 0 }}, {{ transform: rot, opacity: 1 }}], {{ duration: 420, easing: 'cubic-bezier(.2,.9,.25,1.15)' }});
      }};
    }});
  }}

  document.getElementById('rprev').onclick = function () {{ go(-1); }};
  document.getElementById('rnext').onclick = function () {{ go(1); }};
  ring.addEventListener('dragstart', function (e) {{ e.preventDefault(); }});
  ring.addEventListener('pointerdown', function (e) {{
    if (e.button || e.target.closest('.rnav')) return;
    drag = {{ id: e.pointerId, x: e.clientX, p: pos.x, h: [[performance.now(), e.clientX]] }}; moved = 0; pos.t = pos.x; pos.v = 0;
  }});
  function unit() {{ return 150 * Math.min(1, Math.max(.6, W / 900)); }}
  addEventListener('pointermove', function (e) {{
    if (drag && e.pointerId === drag.id) {{
      var dx = e.clientX - drag.x; moved = Math.max(moved, Math.abs(dx));
      var q = drag.p - dx / unit(), k = clamp(q); q = k + (q - k) * .3;
      pos.x = pos.t = q; pos.v = 0;
      drag.h.push([performance.now(), e.clientX]); if (drag.h.length > 6) drag.h.shift();
      tx.t = ty.t = lift.t = 0; wake(); return;
    }}
    if (e.pointerType !== 'mouse') return;
    var r = ring.getBoundingClientRect(), x = (e.clientX - r.left - r.width / 2) / 145, y = (e.clientY - r.top - r.height / 2) / 120, on = Math.abs(x) < 1 && Math.abs(y) < 1;
    if (!on && !lift.t) return;
    ty.t = on ? x * 7 : 0; tx.t = on ? -y * 6 : 0; lift.t = on ? 1 : 0; wake();
  }}, {{ passive: true }});
  function up(e) {{
    if (!drag || e.pointerId !== drag.id) return;
    var h = drag.h, a = h[0], b = h[h.length - 1], fresh = performance.now() - b[0] < 80, v = fresh && b[0] > a[0] ? -(b[1] - a[1]) / (b[0] - a[0]) * 1000 / unit() : 0;
    drag = null; if (moved <= 6) v = 0;
    v = Math.max(-14, Math.min(14, v));
    pos.t = clamp(Math.round(pos.x + v * .16)); pos.v = v; wake();
  }}
  addEventListener('pointerup', up); addEventListener('pointercancel', up);
  ring.addEventListener('click', function (e) {{
    var a = e.target.closest('.rc'); if (!a) return;
    if (moved > 6 && e.detail) {{ e.preventDefault(); moved = 0; return; }}
    var i = +a.dataset.i, d = i - Math.round(pos.t); if (loop) d = ((d + n / 2) % n + n) % n - n / 2;
    if (d) {{ e.preventDefault(); go(d); }}
  }});
  var wt = 0;
  ring.addEventListener('wheel', function (e) {{
    if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
    e.preventDefault(); pos.t = clamp(pos.t + e.deltaX / unit() * .7); wake();
    clearTimeout(wt); wt = setTimeout(function () {{ pos.t = Math.round(pos.t); wake(); }}, 110);
  }}, {{ passive: false }});

  /* the trong luoi: do vi tri mot lan luc chuot vao, nghieng va nhac len bang lo xo */
  var live = [];
  function gridFrame(now) {{
    var dt = Math.min(.05, (now - gridFrame.t) / 1000 || .016); gridFrame.t = now;
    live = live.filter(function (g) {{
      var b = [g.a, g.b, g.l].map(function (s) {{ return s.step(dt); }}).some(Boolean);
      g.el.style.transform = b || g.l.t ? 'perspective(900px) translate3d(0,' + (-7 * g.l.x).toFixed(2) + 'px,0) rotateX(' + g.a.x.toFixed(3) + 'deg) rotateY(' + g.b.x.toFixed(3) + 'deg)' : '';
      if (!b) g.on = false; return b;
    }});
    gridFrame.r = live.length ? requestAnimationFrame(gridFrame) : 0;
  }}
  function run(g) {{ if (!g.on) {{ g.on = true; live.push(g); }} if (!gridFrame.r) {{ gridFrame.t = performance.now(); gridFrame.r = requestAnimationFrame(gridFrame); }} }}
  [].forEach.call(document.querySelectorAll('.card:not(.soon)'), function (el) {{
    var g = {{ el: el, a: new Spring(0, 150, .8), b: new Spring(0, 150, .8), l: new Spring(0, 190, .62), on: false }}, r = null;
    el.addEventListener('pointerenter', function (e) {{ if (calm || e.pointerType !== 'mouse') return; if (!r || !g.on) {{ var q = el.getBoundingClientRect(); r = {{ x: q.left + scrollX, y: q.top + scrollY, w: q.width, h: q.height }}; }} g.l.t = 1; run(g); }});
    el.addEventListener('pointermove', function (e) {{
      if (!r || !g.l.t) return;
      g.b.t = Math.max(-.5, Math.min(.5, (e.pageX - r.x) / r.w - .5)) * 9; g.a.t = -Math.max(-.5, Math.min(.5, (e.pageY - r.y) / r.h - .5)) * 8; run(g);
    }}, {{ passive: true }});
    el.addEventListener('pointerleave', function () {{ g.l.t = g.a.t = g.b.t = 0; run(g); }});
  }});

  spin.addEventListener('focusin', function (e) {{
    var a = e.target.closest('.rc'); if (!a || !a.matches(':focus-visible')) return;
    var d = off(+a.dataset.i) + pos.x - Math.round(pos.t); go(Math.round(loop ? ((d + n / 2) % n + n) % n - n / 2 : d));
  }});
  addEventListener('resize', function () {{ W = ring.clientWidth; draw(); }});
  window.ringBuild('');
}})();
"""
# Featured docs first (they alternate Dola and Lark), then newest first.
_ring = sorted(all_docs, key=doc_order, reverse=True)
_ring.sort(key=lambda d: FEATURED.index(d["token"]) if d["token"] in FEATURED else len(FEATURED))
RING_JSON = json.dumps(
    [{"t": d["title"], "d": d["desc"], "u": WIKI + d["token"], "p": d["products"],
      "m": d["minutes"], "l": d["level"], "lv": LEVEL.get(d["level"], "lv1")} for d in _ring],
    ensure_ascii=False,
).replace("</", "<\\/")
import glob
ICON_JSON = json.dumps([_png("emoji-src/" + pathlib.Path(p).name) for p in sorted(glob.glob(str(HERE / "assets" / "emoji-src" / "emoji_*.png")))])
D_RING = f"""<div class="ring-gap"></div>
<div class="ring" id="ring"><div class="deco" id="deco"></div><div class="spin" id="spin"></div>
<button type="button" class="rnav l" id="rprev" aria-label="Thẻ trước">‹</button><button type="button" class="rnav r" id="rnext" aria-label="Thẻ sau">›</button></div>
<p class="ring-hint">Kéo để lật bài · bấm thẻ bên cạnh để đưa ra trước · bấm thẻ chính để mở tài liệu. Các bài đầy đủ nằm bên dưới.</p>"""

HTML = HTML.replace('<!--RING-->', D_RING, 1)
HTML = HTML.replace("</style>", D_CSS.replace("{{", "{").replace("}}", "}") + "</style>", 1)
HTML = HTML.replace("</script>\n</body>", "</script>\n<script>" + D_JS.replace("{{", "{").replace("}}", "}").replace("__RING__", RING_JSON).replace("__ICONS__", ICON_JSON) + "</script>\n</body>", 1)
out = HERE / "index.html"
out.write_text(HTML, encoding="utf-8")
tpl = ", ".join(g["template"] for g in data["groups"])
print(f"wrote {out} ({len(HTML)} bytes) docs={total_docs}\nlayout: {tpl}")
