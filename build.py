"""Static site generator for the portfolio. No dependencies: python build.py
Writes HTML pages, sitemap.xml and robots.txt into docs/ (served by GitHub Pages from /docs),
and copies the Inventory Control Tower dashboard unchanged from its own project.
All content lives in content.py; every number there must trace to a dataset or to the owner."""
import html, json, os, shutil
from content import SITE, PERSON, UI, PROJECTS

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
LANGS = ("en", "ar")
BY_SLUG = {p["slug"]: p for p in PROJECTS}
DEMO_HREF = "/" + SITE["demo_path"].replace("index.html", "")


def e(x):
    return html.escape(x, quote=True)


def tr(v, lang):
    """A value is either a plain string (same in both languages) or {'en':..,'ar':..}."""
    return v if isinstance(v, str) else v[lang]


def url(lang, slug=None):
    return SITE["url"] + ("ar/" if lang == "ar" else "") + (f"projects/{slug}/" if slug else "")


def rel(lang, slug=None):
    return "/" + ("ar/" if lang == "ar" else "") + (f"projects/{slug}/" if slug else "")


def num(v, lang):
    """Numbers stay LTR inside Arabic text; translated words follow the page direction."""
    d = ' dir="ltr"' if isinstance(v, str) else ""
    return f'<span class="num"{d}>{e(tr(v, lang))}</span>'


# ------------------------------------------------------------------ layout pieces

def head(lang, title, desc, slug=None, image=None, jsonld=(), preload=None):
    other = "ar" if lang == "en" else "en"
    img = SITE["url"] + (image or SITE["og_image"])
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in jsonld)
    pre = f'<link rel="preload" as="image" href="{preload}" type="image/webp">' if preload else ""
    gv = SITE.get("google_verify")
    if gv and not slug:
        pre += f'<meta name="google-site-verification" content="{e(gv)}">'
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url(lang, slug)}">
<link rel="alternate" hreflang="{lang}" href="{url(lang, slug)}">
<link rel="alternate" hreflang="{other}" href="{url(other, slug)}">
<link rel="alternate" hreflang="x-default" href="{url('en', slug)}">
<meta property="og:type" content="{'article' if slug else 'profile'}">
<meta property="og:site_name" content="{e(PERSON['name'][lang])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(lang, slug)}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{'ar_EG' if lang == 'ar' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img}">
<meta name="theme-color" content="#0f5f5a">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
<script>try{{if(localStorage.getItem("theme")==="dark")document.documentElement.dataset.theme="dark"}}catch(_){{}}</script>
<script src="/assets/js/site.js" defer></script>
{pre}{ld}
</head>
<body>
<a class="skip" href="#main">{UI['skip'][lang]}</a>"""


def header(lang, slug=None):
    other = "ar" if lang == "en" else "en"
    home = rel(lang)
    items = [("projects", "nav_projects"), ("about", "nav_about"), ("services", "nav_services"), ("contact", "nav_contact")]
    links = "".join(f'<li><a href="{home}#{a}">{UI[k][lang]}</a></li>' for a, k in items)
    return f"""<header class="site-header"><div class="wrap bar">
<a class="brand" href="{home}"><span class="brand-mark" aria-hidden="true"></span>{e(PERSON['name'][lang])}</a>
<nav aria-label="{UI['nav_label'][lang]}"><ul>{links}
<li><a class="lang" href="{rel(other, slug)}" hreflang="{other}" lang="{other}">{UI['switch'][lang]}</a></li>
<li><button class="theme-toggle" type="button" aria-pressed="false" data-dark="{UI['theme_dark'][lang]}" data-light="{UI['theme_light'][lang]}" aria-label="{UI['theme_dark'][lang]}" title="{UI['theme_dark'][lang]}"><span aria-hidden="true"></span></button></li>
</ul></nav></div></header>"""


def section_head(eyebrow, title, lead=None):
    return (f'<div class="section-head"><p class="eyebrow">{e(eyebrow)}</p><h2>{e(title)}</h2>'
            + (f'<p class="lead">{e(lead)}</p>' if lead else "") + "</div>")


def contact_block(lang):
    p = PERSON
    t = UI
    form = f"""<form class="project-form" action="https://wa.me/{p['whatsapp_intl']}" method="get" target="_blank" data-wa="{p['whatsapp_intl']}" data-mail="{p['email']}" data-hello="{e(t['f_hello'][lang])}" data-from="{e(t['f_from'][lang])}" data-subject="{e(t['f_subject'][lang])}">
<h3>{t['form_title'][lang]}</h3><p class="form-lead">{t['form_lead'][lang]}</p>
<div class="f-row"><label>{t['f_name'][lang]}<input name="name" autocomplete="name" required maxlength="80"></label>
<label>{t['f_company'][lang]}<input name="company" autocomplete="organization" maxlength="80"></label></div>
<label>{t['f_msg'][lang]}<textarea name="text" rows="4" required maxlength="1500" placeholder="{e(t['f_msg_ph'][lang])}"></textarea></label>
<div class="f-actions"><button class="btn" type="submit" value="wa">{t['f_wa'][lang]}</button><button class="btn ghost" type="submit" value="mail" formaction="mailto:{p['email']}">{t['f_mail'][lang]}</button></div>
</form>"""
    return f"""<section id="contact" class="section contact"><div class="wrap contact-inner">
<div><h2>{UI['contact_title'][lang]}</h2><p class="lead">{UI['contact_lead'][lang]}</p>
<p class="direct-label">{t['or_direct'][lang]}</p>
<ul class="contact-list">
<li><a class="btn" href="https://wa.me/{p['whatsapp_intl']}" rel="noopener">{UI['whatsapp'][lang]} <span dir="ltr">{p['whatsapp_local']}</span></a></li>
<li><a class="btn ghost" href="mailto:{p['email']}">{UI['email'][lang]} <span dir="ltr">{p['email']}</span></a></li>
<li><a class="btn ghost" href="{p['linkedin']}" rel="noopener me">LinkedIn</a></li>
<li><a class="btn ghost" href="{p['github']}" rel="noopener me">GitHub</a></li>
</ul></div>
{form}
</div></section>"""


def footer(lang):
    return f"""<footer class="site-footer"><div class="wrap"><p>© 2026 {e(PERSON['name'][lang])} · {UI['footer'][lang]}</p></div></footer>
</body></html>"""


def todo(text):
    return f'<div class="todo" role="note">[TODO: {e(text)}]</div>'


def badges(p, lang):
    real = p["group"] == "real"
    out = f'<span class="badge {"real" if real else "practice"}">{UI["type_real" if real else "type_portfolio"][lang]}</span>'
    if p.get("synthetic"):
        out += f'<span class="badge soft">{UI["synthetic"][lang]}</span>'
    if p.get("demo"):
        out += f'<span class="badge soft live">{UI["live_demo"][lang]}</span>'
    return f'<p class="badges">{out}</p>'


def flow(v, lang, compact=False):
    def step(a, b):
        return f"<li><strong>{e(a[lang])}</strong>" + ("" if compact else f"<span>{e(b[lang])}</span>") + "</li>"
    steps = "".join(step(a, b) for a, b in v["steps"])
    return f'<ol class="flow{" compact" if compact else ""}" aria-label="{e(v["caption"][lang])}">{steps}</ol>'


def figure(p, lang, eager=False):
    v = p["visual"]
    if v["kind"] == "img":
        load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        return f"""<figure class="shot"><div class="shot-frame"><img src="/assets/img/{v['src']}" width="{v['w']}" height="{v['h']}" alt="{e(v['alt'][lang])}" {load}></div>
<figcaption>{e(v['caption'][lang])}</figcaption></figure>"""
    return f'<figure class="flow-fig">{flow(v, lang)}<figcaption>{e(v["caption"][lang])}</figcaption></figure>'


def metric_list(p, lang, limit=None, cls="metrics"):
    items = p["metrics"][:limit] if limit else p["metrics"]
    return f'<ul class="{cls}">' + "".join(f'<li>{num(v, lang)}<span class="lbl">{e(l[lang])}</span></li>' for v, l in items) + "</ul>"


def tool_list(p, lang):
    return f'<ul class="tools" aria-label="{UI["tools"][lang]}">' + "".join(f"<li>{e(x)}</li>" for x in p["tools"]) + "</ul>"


def demo_button(lang, cls="btn"):
    return f'<a class="{cls}" href="{DEMO_HREF}" target="_blank" rel="noopener">{UI["open_demo"][lang]} <span aria-hidden="true">↗</span></a>'


def card(p, lang, large=False, i=None):
    link = rel(lang, p["slug"])
    v = p["visual"]
    if v["kind"] == "img":
        media = (f'<a class="card-media" href="{link}" tabindex="-1" aria-hidden="true">'
                 f'<img src="/assets/img/{v["src"]}" width="{v["w"]}" height="{v["h"]}" alt="" loading="lazy" decoding="async"></a>')
    else:
        media = f'<div class="card-media flow-media">{flow(v, lang, compact=True)}</div>'
    demo = " " + demo_button(lang, "btn small ghost") if p.get("demo") else ""
    st = f' style="--i:{i}"' if i is not None else ""
    return f"""<article class="card{' large' if large else ''}"{st}>
{media}<div class="card-body">
{badges(p, lang)}
<h3><a href="{link}">{e(p['title'][lang])}</a></h3>
<p class="card-summary">{e(p['summary'][lang])}</p>
{metric_list(p, lang, 3 if large else 2, "metrics small")}
{tool_list(p, lang)}
<p class="card-actions"><a class="btn small" href="{link}">{UI['read_case'][lang]}</a>{demo}</p>
</div></article>"""


# ------------------------------------------------------------------ pages

def person_ld():
    p = PERSON
    return {
        "@context": "https://schema.org", "@type": "Person",
        "name": p["name"]["en"], "alternateName": p["name"]["ar"],
        "jobTitle": "Warehouse Manager", "description": p["headline"]["en"], "url": SITE["url"],
        "image": SITE["url"] + "assets/img/abdullah-ahmed.webp",
        "email": "mailto:" + p["email"], "telephone": "+" + p["whatsapp_intl"],
        "worksFor": {"@type": "Organization", "name": "High Art"},
        "sameAs": [p["linkedin"], p["github"]], "knowsAbout": p["knows_about"],
        "address": {"@type": "PostalAddress", "addressCountry": "EG"},
    }


def home(lang):
    p, t = PERSON, UI
    hero_img = "/assets/img/abdullah-ahmed-cutout.webp"
    first, _, last = p["name"][lang].partition(" ")
    problems = "".join(f"<li>{e(x[lang])}</li>" for x in p["problems"])
    proof = "".join(f'<li><span class="proof-num">{e(a[lang])}</span><span class="proof-lbl">{e(b[lang])}</span></li>' for a, b in p["proof"])
    real = [x for x in PROJECTS if x["group"] == "real"]
    practice = [x for x in PROJECTS if x["group"] == "practice"]
    real_html = '<div class="stack-cards">' + "".join(card(x, lang, True, i) for i, x in enumerate(real)) + "</div>"
    practice_html = '<div class="stack-cards">' + "".join(card(x, lang, True, i) for i, x in enumerate(practice)) + "</div>"
    about = "".join(f"<p>{e(x[lang])}</p>" for x in p["about"])
    exp = ""
    for r, c, d, n in p["experience"]:
        exp += (f'<li><p class="exp-role">{e(r[lang])}</p><p class="exp-co">{e(c[lang])}</p>'
                + (f'<p class="exp-date">{e(d[lang])}</p>' if d else "")
                + (f'<p class="exp-note">{e(n[lang])}</p>' if n else "") + "</li>")
    core = "".join(f"<li><h4>{e(a[lang])}</h4><p>{e(b[lang])}</p></li>" for a, b in p["core"])
    tools = ""
    for group, items in p["tools"]:
        chips = "".join(f'<li><a href="{rel(lang, s[0])}" title="{e(BY_SLUG[s[0]]["title"][lang])}" dir="ltr">{e(name)}</a></li>'
                        for name, s in items)
        tools += f'<div class="tool-group"><h4>{e(group[lang])}</h4><ul class="chips">{chips}</ul></div>'
    services = ""
    for a, b, c, d in p["services"]:
        services += (f'<li class="service"><h3>{e(a[lang])}</h3><dl>'
                     f'<div><dt>{t["problem"][lang]}</dt><dd>{e(b[lang])}</dd></div>'
                     f'<div><dt>{t["solution"][lang]}</dt><dd>{e(c[lang])}</dd></div>'
                     f'<div class="val"><dt>{t["value"][lang]}</dt><dd>{e(d[lang])}</dd></div></dl></li>')
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": p["name"]["en"], "url": SITE["url"], "inLanguage": ["en", "ar"]}
    return head(lang, f"{p['name'][lang]} | {p['headline'][lang]}", p["meta_desc"][lang],
                jsonld=[person_ld(), site_ld], preload=hero_img) + header(lang) + f"""
<main id="main">
<section class="hero"><div class="wrap hero-stage">
<p class="eyebrow hero-eyebrow">{e(p['current_role'][lang])}</p>
<h1 class="hero-name"><span class="n1">{e(first)}</span> <span class="n2">{e(last)}</span></h1>
<img class="hero-photo" src="{hero_img}" width="600" height="800" alt="{e(p['photo_alt'][lang])}" fetchpriority="high">
<p class="hero-role">{e(p['headline'][lang])}</p>
</div>
<div class="wrap hero-under">
<div class="hero-copy"><p class="statement">{e(p['hero_statement'][lang])}</p>
<p class="lead">{e(p['value_line'][lang])}</p></div>
<div class="hero-side"><p class="problems-label">{e(p['problems_label'][lang])}</p>
<ul class="problems">{problems}</ul>
<p class="cta"><a class="btn" href="#projects">{t['cta_projects'][lang]}</a> <a class="btn ghost" href="#contact">{t['cta_contact'][lang]}</a></p></div>
</div>
</section>

<section class="intro"><div class="wrap">
<p class="eyebrow">{t['intro_eyebrow'][lang]}</p>
<p class="reveal">{e(p['intro'][lang])}</p>
<ul class="proof">{proof}</ul>
</div></section>

<section id="projects" class="section"><div class="wrap">
{section_head(t['projects_eyebrow'][lang], t['projects_title'][lang], t['projects_lead'][lang])}
<div class="group"><div class="group-head"><h3>{t['group_real'][lang]}</h3><p>{t['group_real_lead'][lang]}</p></div>{real_html}</div>
<div class="group"><div class="group-head"><h3>{t['group_practice'][lang]}</h3><p>{t['group_practice_lead'][lang]}</p></div>{practice_html}</div>
</div></section>

<section id="about" class="section alt"><div class="wrap about-grid">
<div class="about-photo"><img class="photo" src="/assets/img/abdullah-ahmed.webp" width="600" height="800" alt="{e(p['photo_alt'][lang])}" loading="lazy" decoding="async"></div>
<div class="about-text">{section_head(t['about_eyebrow'][lang], t['about_title'][lang])}{about}
<p class="cert">{e(p['certs'][lang])}</p></div>
<div class="about-exp"><h3>{t['experience_title'][lang]}</h3><ol class="timeline">{exp}</ol></div>
</div></section>

<section id="skills" class="section"><div class="wrap">
{section_head(t['skills_eyebrow'][lang], t['skills_title'][lang])}
<div class="skills-grid">
<div><h3>{t['core_title'][lang]}</h3><ul class="core">{core}</ul></div>
<div><h3>{t['tools_title'][lang]}</h3><p class="muted">{t['tools_note'][lang]}</p>{tools}</div>
</div></div></section>

<section id="services" class="section alt"><div class="wrap">
{section_head(t['services_eyebrow'][lang], t['services_title'][lang], t['services_lead'][lang])}
<ul class="services">{services}</ul>
</div></section>
{contact_block(lang)}
</main>""" + footer(lang)


def case(p, lang):
    t = UI
    def hd(key):
        return (p.get("headings", {}).get(key) or t["h_" + key])[lang]
    def paras(xs):
        return "".join(f"<p>{e(x[lang])}</p>" for x in xs)
    def lst(xs, cls=""):
        return f"<ul{cls}>" + "".join(f"<li>{e(x[lang])}</li>" for x in xs) + "</ul>"
    def sec(key, body, h=None):
        return f'<section class="case-sec" id="{key}"><h2>{e(h or hd(key))}</h2>{body}</section>'

    steps = '<ol class="steps">' + "".join(f"<li>{e(x[lang])}</li>" for x in p["approach"]) + "</ol>"
    stack = '<ul class="stack">' + "".join(f'<li><strong dir="ltr">{e(a)}</strong><span>{e(b[lang])}</span></li>' for a, b in p["stack"]) + "</ul>"
    parts = []
    if p.get("overview"):
        parts.append(sec("overview", paras(p["overview"])))
    parts.append(sec("problem", paras(p["problem"])))
    if p.get("challenge"):
        parts.append(sec("challenge", paras(p["challenge"])))
    parts.append(sec("objective", lst(p["objective"])))
    parts.append(sec("approach", steps))
    if p.get("features"):
        parts.append(sec("features", lst(p["features"])))
    parts.append(sec("findings", lst(p["findings"])))
    parts.append(sec("recs", lst(p["recommendations"])))
    parts.append(sec("value", lst(p["value"], ' class="value-list"')))
    parts.append(sec("stack", stack))
    if p.get("disclosure"):
        parts.append(sec("built", f'<p class="note">{e(p["disclosure"][lang])}</p>'))
    parts.append(sec("lessons", lst(p["lessons"])))
    parts += [todo(x) for x in p.get("todos", [])]

    demo_sec = ""
    if p.get("demo"):
        demo_sec = f"""<section class="demo-sec" id="demo"><div class="wrap">
<h2>{t['h_demo'][lang]}</h2><p class="muted">{t['demo_hint'][lang]}</p>
<div class="demo-frame"><iframe id="demo-iframe" src="{DEMO_HREF}" title="{e(t['demo_title'][lang])}" loading="lazy"></iframe></div>
<p class="demo-actions">{demo_button(lang)}</p></div></section>
<script>/* fit the same-origin demo frame to its content, so the page scrolls instead of the frame */
(function(){{var f=document.getElementById('demo-iframe');if(!f)return;
function fit(){{try{{var d=f.contentDocument;if(d&&d.body){{f.style.height=d.documentElement.scrollHeight+'px';}}}}catch(_){{}}}}
f.addEventListener('load',function(){{fit();try{{new ResizeObserver(fit).observe(f.contentDocument.body);}}catch(_){{}}}});
window.addEventListener('resize',fit);}})();</script>"""

    real = p["group"] == "real"
    glance = f"""<aside class="glance" aria-labelledby="glance-h"><h2 id="glance-h">{t['at_a_glance'][lang]}</h2><dl>
<div><dt>{t['g_type'][lang]}</dt><dd>{t['type_real' if real else 'type_portfolio'][lang]}</dd></div>
<div><dt>{t['g_date'][lang]}</dt><dd><time datetime="{p['date']}">{p['date']}</time></dd></div>
<div><dt>{t['g_data'][lang]}</dt><dd>{e(p['data_label'][lang])}</dd></div>
<div><dt>{t['tools'][lang]}</dt><dd>{tool_list(p, lang)}</dd></div></dl>{demo_button(lang) if p.get('demo') else ''}</aside>"""

    v = p["visual"]
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["title"][lang], "description": p["summary"][lang],
          "inLanguage": lang, "dateCreated": p["date"], "url": url(lang, p["slug"]), "keywords": ", ".join(p["tools"]),
          "author": {"@type": "Person", "name": PERSON["name"]["en"], "url": SITE["url"]}}
    if v["kind"] == "img":
        ld["image"] = SITE["url"] + "assets/img/" + v["src"]
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": PERSON["name"][lang], "item": url(lang)},
        {"@type": "ListItem", "position": 2, "name": p["title"][lang], "item": url(lang, p["slug"])}]}
    og = "assets/img/" + v["og"] if v.get("og") else None
    arrow = "→" if lang == "ar" else "←"
    return head(lang, f"{p['title'][lang]} | {PERSON['name'][lang]}", p["summary"][lang], p["slug"], og, [ld, crumbs]) + header(lang, p["slug"]) + f"""
<main id="main" class="case">
<header class="case-head"><div class="wrap">
<p class="crumbs"><a href="{rel(lang)}#projects"><span aria-hidden="true">{arrow}</span> {t['back'][lang]}</a></p>
{badges(p, lang)}
<h1>{e(p['title'][lang])}</h1>
<p class="lead">{e(p['summary'][lang])}</p>
<p class="note">{e(p['data_note'][lang])}</p>
{metric_list(p, lang)}
</div></header>
<div class="wrap">{figure(p, lang, eager=True)}</div>
<div class="wrap case-grid"><article class="case-body">{''.join(parts)}</article>{glance}</div>
{demo_sec}
{contact_block(lang)}
</main>""" + footer(lang)


def not_found():
    page = head("en", "Page not found | " + PERSON["name"]["en"], "This page does not exist.").replace(
        '<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex">')
    return page + header("en") + """
<main id="main" class="section"><div class="wrap narrow"><h1>Page not found</h1>
<p>The page you are looking for does not exist. <a href="/">Back to the home page</a> · <a href="/ar/" lang="ar">الصفحة الرئيسية</a></p></div></main>""" + footer("en")


# ------------------------------------------------------------------ build

def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def copy_demo():
    src, dst = SITE["demo_source"], os.path.join(OUT, SITE["demo_path"])
    if os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        return "copied from project"
    return "kept existing copy" if os.path.exists(dst) else "MISSING"


def main():
    for lang in LANGS:
        prefix = "ar/" if lang == "ar" else ""
        write(prefix + "index.html", home(lang))
        for p in PROJECTS:
            write(f"{prefix}projects/{p['slug']}/index.html", case(p, lang))
    write("404.html", not_found())
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for slug in [None] + [p["slug"] for p in PROJECTS]:
        for lang in LANGS:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l, slug)}"/>' for l in LANGS)
            xml.append(f"<url><loc>{url(lang, slug)}</loc><lastmod>{SITE['updated']}</lastmod>{alts}</url>")
    xml.append("</urlset>")
    write("sitemap.xml", "\n".join(xml) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}sitemap.xml\n")
    write(".nojekyll", "")
    print(f"built {len(LANGS) * (1 + len(PROJECTS)) + 1} pages into {OUT}; demo: {copy_demo()}")


if __name__ == "__main__":
    main()
