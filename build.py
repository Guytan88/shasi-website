#!/usr/bin/env python3
"""
בונה את אתר Shasi מתוך content/ אל התיקייה site/.
אין צורך בהתקנות — רק Python 3.

הוספת מאמר חדש:
  1. העתק קובץ קיים מ-content/articles/ ושנה את הנתונים בראשו (בין השורות ---).
  2. כתוב את גוף המאמר ב-HTML מתחת לשורת --- השנייה.
  3. הרץ:  python3 build.py
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

# ---------- הגדרות: עדכן כאן ----------
SITE_URL = "https://www.shasi.co.il"  # הדומיין הסופי, בלי / בסוף
SITE_NAME = "Shasi"
APP_STORE_URL = "https://apps.apple.com/us/app/shasi/id6799770868"
PLAY_STORE_URL = "https://play.google.com/store/apps/details?id=com.shasi.app"
CONTACT_EMAIL = "shasi.contact@gmail.com"
# מדריכים שמוצגים ראשונים בדף הבית (לפי חיפושים ב-Search Console)
FEATURED = ["car-insurance-types-israel", "car-chassis-shasi-explained",
            "motorcycle-oil-change-interval", "ev-home-charging-basics"]
# ----------------------------------------

ROOT = Path(__file__).parent
CONTENT = ROOT / "content" / "articles"
STATIC = ROOT / "static"
OUT = ROOT / "site"

HEB_MONTHS = ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי",
              "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"]


def heb_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} ב{HEB_MONTHS[d.month - 1]} {d.year}"


def esc(s):
    return html.escape(s, quote=True)


def parse_article(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"חסר בלוק נתונים בראש הקובץ: {path}")
    meta = json.loads(m.group(1))
    meta["body"] = m.group(2).strip()
    meta.setdefault("updated", meta["date"])
    meta.setdefault("faq", [])
    meta.setdefault("related", [])
    return meta


def store_buttons(extra_class=""):
    return f"""<div class="stores {extra_class}">
  <a class="store" href="{APP_STORE_URL}" rel="noopener">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.4 2-3.6 2.1-3.7-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9-.8 0-1.9-.9-3.2-.8-1.6 0-3.1 1-4 2.4-1.7 3-.4 7.3 1.2 9.7.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8 1.5 0 1.9.8 3.2.8 1.3 0 2.2-1.2 3-2.4.9-1.4 1.3-2.7 1.3-2.8 0 0-2.5-1-2.5-3.8zM14 5.5c.7-.8 1.1-1.9 1-3-1 0-2.1.7-2.8 1.5-.6.7-1.2 1.8-1 2.9 1.1.1 2.1-.6 2.8-1.4z"/></svg>
    <span><small>הורידו מ-</small>App Store</span>
  </a>
  <a class="store" href="{PLAY_STORE_URL}" rel="noopener">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3.6 2.3c-.3.3-.4.7-.4 1.2v17c0 .5.1.9.4 1.2l9.5-9.7-9.5-9.7zm10.6 10.8 2.7 2.8-11.4 6.5c-.3.2-.7.2-1 .1l9.7-9.4zm0-2.2L4.5 1.5c.3-.1.7-.1 1 .1l11.4 6.5-2.7 2.8zm3.9-1.6 3 1.7c.9.5.9 1.4 0 1.9l-3 1.7-3-3 3-2.3z"/></svg>
    <span><small>הורידו מ-</small>Google Play</span>
  </a>
</div>"""


def cta_box(title="רוצים שמישהו יזכור את זה בשבילכם?",
            text="Shasi שולחת תזכורת לפני כל טיפול, טסט וחידוש ביטוח, לפי מספר הרישוי של הרכב שלכם. חינם."):
    return f"""<aside class="cta">
  <div class="cta-text">
    <strong>{title}</strong>
    <p>{text}</p>
  </div>
  {store_buttons("compact")}
</aside>"""


def layout(title, description, path, body, extra_head="", og_type="website"):
    url = SITE_URL + path
    return f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="google-site-verification" content="CywJvihHGLlhyb0uN-OGHKCgNbpAsrkANYx0iIL78e0" />
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:image" content="{SITE_URL}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{SITE_URL}/og-image.jpg">
<meta name="theme-color" content="#f9f9f9">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{extra_head}
</head>
<body>
<header class="topbar">
  <div class="wrap topbar-inner">
    <a class="brand" href="/" aria-label="Shasi – דף הבית">
      <img src="/logo.png" alt="" width="36" height="36"><span>SHASI</span>
    </a>
    <nav>
      <a href="/car-check">בדיקת רכב</a>
      <a href="/blog">מדריכים</a>
      <a href="/about">על Shasi</a>
      <a class="nav-cta" href="/#download">הורדה חינם</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="footer">
  <div class="wrap footer-inner">
    <div>
      <a class="brand" href="/"><img src="/logo.png" alt="" width="32" height="32"><span>SHASI</span></a>
      <p>שאסי – תזכורות לטיפולים, טסט וביטוח – לפי מספר הרישוי.</p>
    </div>
    <nav>
      <a href="/car-check">בדיקת רכב לפי מספר רישוי</a>
      <a href="/fuel-calculator">מחשבון דלק</a>
      <a href="/blog">מדריכים</a>
      <a href="/about">על Shasi</a>
      <a href="/privacy">מדיניות פרטיות</a>
      <a href="mailto:{CONTACT_EMAIL}">צור קשר</a>
    </nav>
  </div>
  <p class="wrap fineprint">המידע באתר הוא כללי ואינו מחליף את הוראות היצרן, משרד התחבורה או מוסך מורשה. © {date.today().year} Shasi</p>
</footer>
</body>
</html>
"""


def article_card(a):
    return f"""<a class="card" href="/blog/{a['slug']}">
  <span class="tag">{esc(a.get('tag', 'מדריך'))}</span>
  <h3>{esc(a['title'])}</h3>
  <p>{esc(a['description'])}</p>
  <span class="more">לקריאה ←</span>
</a>"""


def render_article(a, by_slug):
    path = f"/blog/{a['slug']}"
    # תיבת ה-CTA מוחלפת במקום הסימון <!--CTA-->
    body = a["body"].replace("<!--CTA-->", cta_box())

    faq_html = ""
    faq_ld = ""
    if a["faq"]:
        items = "\n".join(
            f"<details><summary>{esc(q['q'])}</summary><p>{q['a']}</p></details>"
            for q in a["faq"])
        faq_html = f'<section class="faq"><h2>שאלות נפוצות</h2>{items}</section>'
        faq_ld = json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q["q"],
                            "acceptedAnswer": {"@type": "Answer",
                                               "text": re.sub("<[^>]+>", "", q["a"])}}
                           for q in a["faq"]]}, ensure_ascii=False)

    related = [by_slug[s] for s in a["related"] if s in by_slug]
    related_html = ""
    if related:
        related_html = ('<section class="related"><h2>עוד מדריכים</h2><div class="grid">'
                        + "".join(article_card(r) for r in related) + "</div></section>")

    article_ld = json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["title"], "description": a["description"],
        "datePublished": a["date"], "dateModified": a["updated"],
        "inLanguage": "he-IL", "mainEntityOfPage": SITE_URL + path,
        "publisher": {"@type": "Organization", "name": SITE_NAME}}, ensure_ascii=False)

    head = f'<script type="application/ld+json">{article_ld}</script>'
    if faq_ld:
        head += f'\n<script type="application/ld+json">{faq_ld}</script>'

    content = f"""<article class="article wrap narrow">
  <nav class="crumbs"><a href="/">ראשי</a> / <a href="/blog">מדריכים</a></nav>
  <span class="tag">{esc(a.get('tag', 'מדריך'))}</span>
  <h1>{esc(a['title'])}</h1>
  <p class="meta">עודכן: {heb_date(a['updated'])} · {esc(a.get('read', '5'))} דקות קריאה</p>
  <div class="prose">
{body}
  </div>
  {faq_html}
  {cta_box("Shasi – לא לפספס אף טיפול", "מכניסים מספר רישוי ומקבלים לוח טיפולים מותאם לדגם, ותזכורות לטסט ולביטוח לפני שהם פגים.")}
  {related_html}
</article>"""
    return layout(f"{a['title']} | {SITE_NAME}", a["description"], path, content, head, "article")


def render_home(articles):
    by_slug = {a["slug"]: a for a in articles}
    home = [by_slug[s] for s in FEATURED if s in by_slug]
    home += [a for a in articles if a not in home]
    cards = "".join(article_card(a) for a in home[:6])
    body = f"""<section class="hero">
  <div class="wrap hero-inner">
    <div class="hero-text">
      <div class="wordmark"><img src="/logo.png" alt="" width="72" height="72"><span>SHASI</span></div>
      <h1><span class="h1-brand">שאסי (Shasi) – אפליקציה לניהול הרכב</span>כל מה שהרכב שלכם צריך,<br><em>באפליקציה אחת</em></h1>
      <p class="lead">מכניסים מספר רישוי, ו-Shasi (שאסי) בונה לוח טיפולים מותאם לדגם שלכם ושולחת תזכורת לפני כל טיפול, טסט וחידוש ביטוח.</p>
      <div id="download">{store_buttons()}</div>
      <p class="hero-note">חינם · לכל רכב בישראל · הנתונים ממאגר משרד התחבורה</p>
    </div>
    <div class="phones" aria-hidden="true">
      <div class="phone back"><img src="/app-plate.jpg" alt="" loading="eager"></div>
      <div class="phone front"><img src="/app-dashboard.jpg" alt="מסך הרכב באפליקציית Shasi: טסט, ביטוח, צמיגים, מצבר ולוח טיפולים" loading="eager"></div>
    </div>
  </div>
</section>

<section class="wrap tool-promo">
  <a class="tool-promo-box" href="/car-check">
    <div><strong>בדיקת רכב לפי מספר רישוי – חינם</strong><p>מתי הטסט הבא, כמה יד, ק"מ בטסט האחרון וריקולים פתוחים. ישירות ממאגרי משרד התחבורה.</p></div>
    <span class="btn">לבדיקה ←</span>
  </a>
  <a class="tool-promo-box" href="/fuel-calculator">
    <div><strong>מחשבון דלק – כמה תעלה הנסיעה?</strong><p>מרחק, ק"מ לליטר ומחיר הדלק, והעלות מוכנה. כולל הלוך-חזור וחלוקה בין נוסעים.</p></div>
    <span class="btn">לחישוב ←</span>
  </a>
</section>

<section class="showcase wrap">
  <div class="show-row">
    <div class="show-text">
      <span class="step">1</span>
      <h2>מכניסים מספר רישוי</h2>
      <p>בלי להקליד דגם, שנה ומנוע. Shasi מושכת את פרטי הרכב ממאגר משרד התחבורה ומזהה בדיוק איזה רכב יש לכם.</p>
    </div>
    <div class="phone"><img src="/app-plate.jpg" alt="מסך הזנת מספר רישוי באפליקציית Shasi" loading="lazy"></div>
  </div>
  <div class="show-row reverse">
    <div class="show-text">
      <span class="step">2</span>
      <h2>כל המועדים במסך אחד</h2>
      <p>כמה ימים נשארו לטסט ולביטוח, מתי הוחלפו הצמיגים והמצבר, ומה הטיפול הבא. ירוק זה בסדר, אדום זה הזמן לטפל.</p>
    </div>
    <div class="phone"><img src="/app-dashboard.jpg" alt="מסך הרכב באפליקציית Shasi" loading="lazy"></div>
  </div>
  <div class="show-row">
    <div class="show-text">
      <span class="step">3</span>
      <h2>לוח טיפולים מותאם לרכב</h2>
      <p>שמן, נוזל קירור, רצועות ותיבת הילוכים, כל אחד עם דד-ליין לפי ק"מ ולפי זמן. אפשר לעדכן ולהתאים לפי מה שהמוסך אמר.</p>
    </div>
    <div class="phone"><img src="/app-schedule.jpg" alt="לוח הטיפולים באפליקציית Shasi" loading="lazy"></div>
  </div>
</section>

<section class="wrap latest">
  <div class="section-head">
    <h2>מדריכים לבעלי רכב</h2>
    <a href="/blog">לכל המדריכים ←</a>
  </div>
  <div class="grid">{cards}</div>
</section>

<section class="wrap partners">
  <div class="partners-box">
    <div>
      <h2>בואו לעבוד איתנו</h2>
      <p>חברות ביטוח, טרייד-אין, חלפים וצמיגים ועוד – Shasi מגיעה לבעלי רכב בדיוק ברגע שהם מחפשים שירות לרכב שלהם. מתעניינים בפרסום בתשלום באפליקציה ובאתר?</p>
    </div>
    <a class="partners-email" href="mailto:{CONTACT_EMAIL}?subject={quote("פרסום בתשלום ב-Shasi")}">{CONTACT_EMAIL}</a>
  </div>
</section>
"""
    names = {"name": SITE_NAME, "alternateName": ["שאסי", "SHASI"]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/",
         "inLanguage": "he-IL", **names},
        {"@type": "Organization", "@id": SITE_URL + "/#org", "url": SITE_URL + "/",
         "logo": SITE_URL + "/logo.png", "email": CONTACT_EMAIL,
         "sameAs": [APP_STORE_URL, PLAY_STORE_URL], **names},
        {"@type": "MobileApplication", **names, "url": SITE_URL + "/",
         "description": "אפליקציה חינמית לניהול הרכב: לוח טיפולים מותאם לדגם לפי מספר רישוי, ותזכורות לטסט ולביטוח.",
         "operatingSystem": "iOS, Android",
         "applicationCategory": "UtilitiesApplication",
         "publisher": {"@id": SITE_URL + "/#org"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ILS"}}]},
        ensure_ascii=False)
    return layout("Shasi (שאסי) – תזכורות לטיפולים, טסט וביטוח לפי מספר רישוי",
                  "שאסי (Shasi) – אפליקציה חינמית לניהול הרכב: לוח טיפולים מותאם לדגם לפי מספר רישוי, ותזכורות לטסט ולביטוח.",
                  "/", body, f'<script type="application/ld+json">{ld}</script>')


def render_blog(articles):
    cards = "".join(article_card(a) for a in articles)
    body = f"""<section class="wrap page-head">
  <h1>מדריכים לבעלי רכב</h1>
  <p class="lead">תשובות ברורות לשאלות על טיפולים, טסט ותחזוקה – בלי ז׳רגון של מוסכים.</p>
</section>
<section class="wrap"><div class="grid">{cards}</div></section>"""
    return layout(f"מדריכים לבעלי רכב | {SITE_NAME}",
                  "מדריכים על טיפולים, טסט ותחזוקת רכב: מה עושים כשהרכב לא עובר טסט, מתי מחליפים רצועת טיימינג ועוד.",
                  "/blog", body)


def render_about():
    body = f"""<section class="wrap narrow page-head">
  <h1>על Shasi (שאסי)</h1>
  <div class="prose">
    <p>שאסי (Shasi) נולדה מתוך תסכול פשוט: כמעט כל בעל רכב שכח פעם טיפול, גילה שהטסט פג רק כשעצר אותו שוטר, או שילם יותר על ביטוח כי לא השווה בזמן.</p>
    <p>האפליקציה עושה דבר אחד וטוב: מכניסים מספר רישוי, והיא בונה לוח טיפולים מותאם לדגם ושולחת תזכורת לפני כל מועד חשוב – טיפול, טסט, ביטוח. היא חינמית לשימוש.</p>
    <p>השם בא מהמילה "שאסי" – השלדה שמחזיקה את כל הרכב (<a href="/blog/car-chassis-shasi-explained">מה זה שאסי ברכב</a>). כך גם האפליקציה: מקום אחד שמחזיק את כל מה שקשור לתחזוקת הרכב.</p>
    <p>במדריכים באתר אנחנו מסבירים בשפה פשוטה את מה שכל בעל רכב צריך לדעת. המידע כללי, ובכל מקרה של ספק כדאי לבדוק בספר הרכב, אצל היבואן או במוסך מורשה.</p>
    <p>שאלות, הצעות או שיתופי פעולה: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
  </div>
  {cta_box()}
</section>"""
    return layout(f"על Shasi (שאסי) | {SITE_NAME}", "מי אנחנו ומה שאסי (Shasi) עושה: תזכורות לטיפולים, טסט וביטוח לפי מספר רישוי.", "/about", body)


def render_privacy():
    updated = heb_date(date.today().isoformat())
    body = f"""<section class="wrap narrow page-head">
  <h1>מדיניות פרטיות</h1>
  <div class="prose">
    <p class="note">מדיניות זו מנוסחת בלשון זכר מטעמי נוחות בלבד ופונה לכל המגדרים. היא נכתבה כדי לשקף בשקיפות את האופן שבו Shasi אוספת ומשתמשת במידע, אך אינה מהווה ייעוץ משפטי – לפני הסתמכות משפטית עליה (למשל במחלוקת מול משתמש או רגולטור) מומלץ להעביר אותה לבדיקת עורך דין המתמחה בפרטיות ובדיני מאגרי מידע.</p>
    <p class="meta">עודכן לאחרונה: {updated}</p>

    <h2>1. כללי</h2>
    <p>מדיניות פרטיות זו חלה על אפליקציית Shasi ועל אתר האינטרנט shasi.co.il ("השירות"), המופעלים על ידי Shasi ("אנחנו"). המדיניות מסבירה אילו נתונים אנחנו אוספים, לשם מה, עם מי הם משותפים, וכיצד אפשר לממש זכויות ביחס אליהם. שימוש בשירות מהווה הסכמה לתנאי מדיניות זו.</p>

    <h2>2. אילו נתונים אנחנו אוספים</h2>
    <ul>
      <li><strong>פרטי הרשמה והתחברות:</strong> כתובת אימייל, ובמידה ונרשמתם דרך Apple או Google – מזהה חשבון שמועבר אלינו מאותו ספק, בהתאם להרשאות שאישרתם מולו. אנחנו לא רואים ולא שומרים את הסיסמה שלכם בשירותי ההתחברות החיצוניים.</li>
      <li><strong>מספר רישוי ונתוני הרכב:</strong> מספר הרישוי שהזנתם, ופרטי הרכב שנשלפים לפיו ממאגר משרד התחבורה (gov.il) – יצרן, דגם, שנתון, תאריך טסט ועוד – לצורך בניית לוח טיפולים מותאם ושליחת תזכורות.</li>
      <li><strong>נתונים שאתם מזינים ידנית:</strong> קילומטראז׳, טיפולים שבוצעו ומחירם (אם בחרתם לתעד מחיר), תאריכי ביטוח, ופרטים נוספים שהוספתם לרכב בגראז׳ שלכם באפליקציה.</li>
      <li><strong>נתוני שיתוף רכב:</strong> אם הזמנתם משתמש נוסף לשתף רכב, אנחנו שומרים את כתובת האימייל שהזמנתם ואת הסטטוס של ההזמנה.</li>
      <li><strong>טפסי פנייה מרצון:</strong> אם מילאתם טופס לקבלת הצעת מחיר (לדוגמה ביטוח או טרייד-אין), אנחנו אוספים את הפרטים שמילאתם בו – לרוב שם מלא, טלפון, מספר רישוי ופרטי הרכב – ואת אישורכם המפורש (checkbox הסכמה) להעברתם לגורם הרלוונטי.</li>
      <li><strong>נתוני התראות:</strong> אם אישרתם קבלת התראות Push, אנחנו שומרים מזהה מכשיר טכני (לא את תוכן המכשיר) כדי לשלוח תזכורות על טיפולים, טסט וביטוח קרובים.</li>
      <li><strong>נתוני שימוש טכניים:</strong> זמן כניסה אחרון לשירות, אירועי שימוש בסיסיים (כגון יצירת לוח טיפולים), וקליקים אנונימיים על מוצרים מומלצים – לצורך תחזוקת השירות ושיפורו. קליקים על מוצרים מומלצים אינם משויכים לזהות המשתמש הספציפי.</li>
      <li><strong>עוגיות באתר (shasi.co.il):</strong> האתר משתמש בעוגיות טכניות בסיסיות ובגופנים חיצוניים (Google Fonts) לצורך תצוגה תקינה. לא מופעל באתר מעקב פרסומי.</li>
    </ul>

    <h2>3. לשם מה אנחנו משתמשים במידע</h2>
    <ul>
      <li>בניית לוח טיפולים מותאם לרכב שלכם, ושליחת תזכורות לפני טיפול, טסט וחידוש ביטוח.</li>
      <li>אפשור שיתוף רכב בין משתמשים, לפי בקשתכם המפורשת.</li>
      <li>מענה לפניות תמיכה ולשאלות שהפניתם אלינו.</li>
      <li>כאשר ביקשתם זאת במפורש בטופס פנייה – העברת פרטיכם לגורם המקצועי הרלוונטי (למשל סוכן ביטוח) כדי שיחזור אליכם בהצעת מחיר.</li>
      <li>שיפור השירות, איתור תקלות, ומניעת שימוש לרעה באפליקציה.</li>
    </ul>

    <h2>4. עם מי המידע משותף</h2>
    <p>איננו מוכרים מידע אישי לאף גורם. מידע מועבר לצדדים הבאים, רק ככל שנדרש להפעלת השירות:</p>
    <ul>
      <li><strong>ספקי תשתית:</strong> מסד הנתונים והאחסון שלנו מופעלים על ידי Supabase, ושליחת התראות Push מתבצעת דרך OneSignal. ספקים אלו מעבדים את המידע מטעמנו ובהתאם להוראותינו בלבד, ואינם רשאים להשתמש בו למטרות משלהם.</li>
      <li><strong>בינה מלאכותית ליצירת לוח טיפולים:</strong> בניית לוח הטיפולים המותאם מתבצעת באמצעות מודל AI של Google (Gemini), שאליו מועברים פרטי הרכב (יצרן, דגם, שנתון) לצורך יצירת ההמלצה – ללא פרטים מזהים אישיים כמו שם או אימייל.</li>
      <li><strong>מאגר משרד התחבורה (gov.il):</strong> כאשר אתם מזינים מספר רישוי, אנחנו שולפים את נתוני הרכב הציבוריים מהמאגר הממשלתי הפתוח לצורך כך.</li>
      <li><strong>גורמים מקצועיים שבחרתם לפנות אליהם:</strong> רק אם מילאתם טופס לידים (כגון ביטוח או טרייד-אין) ואישרתם זאת – פרטיכם מועברים לגורם הספציפי שמתואר בטופס, לצורך יצירת קשר מולכם.</li>
      <li><strong>רשויות, כאשר נדרש בחוק:</strong> במקרה של דרישה חוקית תקפה מרשות מוסמכת.</li>
    </ul>

    <h2>5. העברת מידע אל מחוץ לישראל</h2>
    <p>חלק מספקי התשתית שלנו (כגון Supabase ו-OneSignal) עשויים לאחסן או לעבד מידע בשרתים מחוץ לישראל, כולל במדינות החברות באיחוד האירופי או בארצות הברית. במקרים אלו אנו פועלים מול ספקים שמחויבים להסכמי עיבוד נתונים ולסטנדרטים מקובלים להגנת מידע.</p>

    <h2>6. אבטחת מידע</h2>
    <p>אנחנו נוקטים באמצעי אבטחה מקובלים – לרבות הצפנת תעבורה (HTTPS), בקרת הרשאות גישה למסד הנתונים, והפרדה בין משתמשים ברמת בסיס הנתונים – כדי להגן על המידע מפני גישה, שימוש או חשיפה בלתי מורשים. עם זאת, אין אפשרות להבטיח אבטחה מוחלטת באינטרנט, ואנו ממליצים לא לשתף את פרטי ההתחברות שלכם עם אחרים.</p>

    <h2>7. תקופת שמירת המידע</h2>
    <p>אנחנו שומרים את המידע כל עוד החשבון שלכם פעיל, ולתקופה נוספת לאחר מכן ככל שנדרש למטרות חוקיות, ליישוב מחלוקות או לאכיפת תנאי השימוש. בעת מחיקת חשבון, המידע האישי המזהה נמחק או הופך לאנונימי בתוך פרק זמן סביר, למעט מידע שחובה לשמור על פי דין.</p>

    <h2>8. זכויות המשתמש</h2>
    <p>בהתאם לחוק הגנת הפרטיות, תשמ"א-1981, כל משתמש רשאי:</p>
    <ul>
      <li>לעיין במידע שנשמר עליו אצלנו.</li>
      <li>לבקש לתקן מידע שגוי או לא מעודכן.</li>
      <li>לבקש למחוק את חשבונו ואת המידע הנלווה אליו.</li>
      <li>להתנגד לשימוש במידע למטרות שאינן הפעלת השירות עצמו, ולבטל בכל עת את הסכמתו לקבלת פניות משיווק של גורמים חיצוניים (כגון הצעות ביטוח).</li>
    </ul>
    <p>לכל בקשה כאמור, אפשר לפנות אלינו בכתובת <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>. נשתדל להשיב בתוך זמן סביר ולא יאוחר מהקבוע בדין.</p>

    <h2>9. קטינים</h2>
    <p>השירות מיועד למשתמשים בגיל 18 ומעלה (בעלי רישיון נהיגה ורכב). איננו אוספים ביודעין מידע מקטינים, ואם נודע לנו כי נאסף מידע כאמור, נפעל למחיקתו.</p>

    <h2>10. שינויים במדיניות</h2>
    <p>אנחנו עשויים לעדכן מדיניות זו מעת לעת, בין היתר בעקבות שינויים בשירות או בדין. נעדכן את תאריך "עודכן לאחרונה" בראש העמוד, ובמקרה של שינוי מהותי נשתדל להודיע למשתמשים הרשומים באפליקציה.</p>

    <h2>11. יצירת קשר</h2>
    <p>לשאלות, בקשות או תלונות בנוגע לפרטיות: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
  </div>
</section>"""
    return layout(f"מדיניות פרטיות | {SITE_NAME}", "מדיניות הפרטיות של Shasi: אילו נתונים נאספים, למה משתמשים בהם, עם מי הם משותפים וכיצד לממש את זכויותיכם.", "/privacy", body)


def faq_block(faq, title):
    items = "\n".join(f"<details><summary>{esc(q['q'])}</summary><p>{q['a']}</p></details>" for q in faq)
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                     "mainEntity": [{"@type": "Question", "name": q["q"],
                                     "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", q["a"])}}
                                    for q in faq]}, ensure_ascii=False)
    return (f'<section class="faq"><h2>{esc(title)}</h2>{items}</section>',
            f'<script type="application/ld+json">{ld}</script>')


def tool_ld(name, path, description, lang):
    return json.dumps({"@context": "https://schema.org", "@type": "WebApplication",
                       "name": name, "url": SITE_URL + path, "description": description,
                       "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
                       "inLanguage": lang, "isAccessibleForFree": True,
                       "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD" if lang == "en-US" else "ILS"},
                       "publisher": {"@type": "Organization", "name": SITE_NAME}}, ensure_ascii=False)


CAR_CHECK_FAQ = [
    {"q": "האם בדיקת רכב לפי מספר רישוי עולה כסף?", "a": "לא. הבדיקה כאן חינמית לגמרי, בלי הרשמה. כל הנתונים מגיעים מהמאגרים הפתוחים של משרד התחבורה, שמפרסם אותם לציבור."},
    {"q": "איך יודעים מתי הטסט הבא של הרכב?", "a": "מכניסים את מספר הרישוי למעלה. תאריך \"תוקף רישיון\" הוא היום האחרון שבו הרכב יכול לנסוע בלי טסט חדש. כדי לקבל תזכורת לפני שהוא מגיע, אפשר להוסיף את הרכב לאפליקציית Shasi."},
    {"q": "אפשר לראות כמה יד הרכב?", "a": "כן, לרוב. בחלק \"היסטוריית בעלויות\" מופיעה כל העברת בעלות שנרשמה, עם החודש וסוג הבעלות (פרטי, ליסינג, השכרה, סוחר). מעבר דרך סוחר נרשם גם הוא כשורה נפרדת."},
    {"q": "מה זה ריקול פתוח?", "a": "ריקול (קריאת שירות) הוא תקלה שהיצרן הודיע עליה ומחייבת תיקון. \"פתוח\" אומר שלפי המאגר הרכב הזה עוד לא תוקן. התיקון ניתן בחינם אצל היבואן, ושווה לתאם אותו כמה שיותר מהר."},
    {"q": "האם רואים כאן תאונות קודמות?", "a": "לא. משרד התחבורה לא מפרסם היסטוריית תאונות. רואים \"שינוי מבנה\" אם נרשם כזה, אבל תאונה שתוקנה בלי שינוי רישום לא מופיעה. לפני קניית רכב, תמיד כדאי <a href=\"/blog/used-car-buying-checklist\">בדיקה במוסך עצמאי</a>."},
    {"q": "למה הרכב שלי לא נמצא?", "a": "ודאו שהקלדתם רק ספרות. רכבים חדשים מאוד נכנסים למאגר באיחור של כמה שבועות, ורכבים מיוחדים (צבאיים, דיפלומטיים) לא מופיעים בכלל."},
]


def render_car_check():
    path = "/car-check"
    desc = "בדיקת רכב לפי מספר רישוי, חינם ובלי הרשמה: מועד הטסט הבא, ק\"מ בטסט האחרון, כמה יד, ריקולים פתוחים, מספר שלדה ומפרט הדגם. ישירות ממאגרי משרד התחבורה."
    faq_html, faq_ld = faq_block(CAR_CHECK_FAQ, "שאלות נפוצות")
    head = (f'<script type="application/ld+json">{tool_ld("בדיקת רכב לפי מספר רישוי", path, desc, "he-IL")}</script>\n'
            f'{faq_ld}\n<script src="/app-promo.js" defer></script>\n<script src="/car-check.js" defer></script>')
    body = f"""<section class="tool wrap narrow">
  <h1>בדיקת רכב לפי מספר רישוי</h1>
  <p class="lead">מכניסים מספר רישוי ורואים מיד מתי הטסט הבא, כמה ק"מ נרשמו בטסט האחרון, כמה יד הרכב ואם יש לו ריקול פתוח. חינם, בלי הרשמה, ישירות ממאגרי משרד התחבורה.</p>
  <form id="plate-form" class="tool-form" autocomplete="off">
    <label for="plate-input" class="sr-only">מספר רישוי</label>
    <div class="plate-field" dir="ltr">
      <span class="il-flag" aria-hidden="true">IL</span>
      <input id="plate-input" name="plate" inputmode="numeric" maxlength="10" placeholder="12-345-67" required>
    </div>
    <button class="btn" type="submit">בדיקה</button>
  </form>
  <div id="plate-result" class="tool-result" aria-live="polite"></div>
  <template id="store-buttons">{store_buttons("compact")}</template>

  <div class="prose tool-info">
    <h2>מה רואים בבדיקה</h2>
    <ul>
      <li><strong>טסט ורישוי:</strong> תוקף הרישיון (הטסט הבא), תאריך הטסט האחרון, והקילומטראז' שנרשם בו.</li>
      <li><strong>פרטי הרכב:</strong> יצרן, דגם, שנת ייצור, צבע, סוג דלק, דגם מנוע, מידות צמיגים ומספר שלדה (VIN).</li>
      <li><strong>היסטוריית בעלויות:</strong> כל העברת בעלות לפי חודש, ואם הרכב היה פרטי, ליסינג, השכרה או אצל סוחר.</li>
      <li><strong>שינויים שנרשמו:</strong> שינוי מבנה, התקנת גז, שינוי צבע או מידת צמיגים.</li>
      <li><strong>ריקולים פתוחים:</strong> תקלות שהיצרן הודיע עליהן ועדיין לא תוקנו ברכב הזה, עם הטלפון של היבואן.</li>
      <li><strong>מפרט הדגם:</strong> כוח סוס, כריות אוויר, רמת אבזור בטיחותי וקבוצת אגרה.</li>
      <li><strong>סטטוס מיוחד:</strong> רכב שירד מהכביש, יבוא אישי או תג חניה לנכה.</li>
    </ul>
    <p>קונים רכב יד שנייה? הבדיקה הזו היא צעד ראשון טוב, אבל לא מחליפה בדיקה במוסך. ראו את <a href="/blog/used-car-buying-checklist">הרשימה המלאה לפני קניית רכב משומש</a>.</p>
  </div>
  {faq_html}
</section>"""
    return layout(f"בדיקת רכב לפי מספר רישוי – חינם, טסט, יד וריקולים | {SITE_NAME}", desc, path, body, head)


FUEL_FAQ = [
    {"q": "איך מחשבים עלות דלק לנסיעה?", "a": "מחלקים את אורך הנסיעה בק\"מ בצריכת הדלק של הרכב (ק\"מ לליטר), ומכפילים במחיר הליטר. לדוגמה: 150 ק\"מ ברכב שעושה 15 ק\"מ לליטר צורכים 10 ליטר, וב-7.80 ₪ לליטר זה 78 ₪."},
    {"q": "איך יודעים כמה ק\"מ לליטר הרכב שלי עושה?", "a": "הכי מדויק: ממלאים מיכל עד הסוף, מאפסים את מד המרחק (Trip), ובתדלוק הבא מחלקים את הק\"מ שנסעתם בליטרים שנכנסו. רוב הרכבים מציגים גם צריכה ממוצעת במחשב הדרך, אבל היא נוטה להיות קצת אופטימית."},
    {"q": "מה ההבדל בין ק\"מ לליטר לבין ליטר ל-100 ק\"מ?", "a": "אלה שתי דרכים לומר את אותו הדבר. בק\"מ לליטר מספר גבוה יותר עדיף; בליטר ל-100 ק\"מ מספר נמוך יותר עדיף. להמרה מחלקים 100 במספר: 15 ק\"מ לליטר הם 6.7 ליטר ל-100 ק\"מ. במחשבון אפשר לבחור את היחידה, והמספר מומר אוטומטית."},
    {"q": "מה מחיר הדלק בישראל?", "a": "מחיר בנזין 95 בשירות עצמי נקבע בכל חודש על ידי משרד האנרגיה, ובאילת הוא נמוך יותר כי אין מע\"מ. המחשבון ממולא במחיר משוער; כדאי לעדכן אותו לפי המחיר בתחנה שבה אתם מתדלקים."},
    {"q": "איך אפשר להוריד את הוצאות הדלק?", "a": "לחץ אוויר נכון בצמיגים, מסנן אוויר נקי וטיפולים בזמן חוסכים כמה אחוזים בצריכה. גם נהיגה רגועה, בלי האצות ובלימות חדות, ופריקת משקל מיותר מתא המטען עוזרות. <a href=\"/#download\">Shasi</a> מזכירה לכם מתי הטיפול הבא, כדי שהרכב יישאר חסכוני."},
]


def render_fuel_calc():
    path = "/fuel-calculator"
    desc = "מחשבון דלק חינם: כמה תעלה הנסיעה לפי מרחק, צריכת הדלק של הרכב (ק\"מ לליטר) ומחיר הליטר. כולל הלוך-חזור, חלוקה בין נוסעים ועלות חודשית."
    faq_html, faq_ld = faq_block(FUEL_FAQ, "שאלות נפוצות")
    config = {
        "locale": "he-IL",
        "units": [
            {"id": "kmpl", "system": "metric", "dist": "ק״מ", "dist1": "ק״מ", "vol": "ליטר", "priceLabel": "₪ לליטר", "currency": "ILS"},
            {"id": "l100", "system": "metric", "dist": "ק״מ", "dist1": "ק״מ", "vol": "ליטר", "priceLabel": "₪ לליטר", "currency": "ILS"},
        ],
        "t": {
            "fill": "הכניסו מרחק וצריכת דלק כדי לראות את העלות.",
            "distance": "מרחק כולל", "fuel": "דלק נדרש",
            "total": "עלות הדלק לנסיעה", "totalRound": "עלות הדלק הלוך וחזור",
            "perPerson": "לכל אחד מ-{n} נוסעים", "perDist": "עלות ל{unit}",
            "monthly": "אם נוסעים כך בכל יום עבודה (22 בחודש)",
            "noPrice": "דלק נדרש. הוסיפו מחיר לליטר כדי לראות את העלות.",
            "note": "החישוב לפי הצריכה שהזנתם. בפקקים, במזגן ובמהירות גבוהה הצריכה בפועל עולה.",
            "remind": "רכב מטופל צורך פחות דלק. קבלו תזכורת לטיפול הבא, חינם",
            "bar": {"title": "Shasi – תזכורות לטיפולים, טסט וביטוח", "text": "לפי מספר הרישוי שלכם, חינם", "button": "להורדה", "close": "סגירה"},
        },
    }
    cfg_json = json.dumps(config, ensure_ascii=False).replace("</", "<\/")
    head = (f'<script type="application/ld+json">{tool_ld("מחשבון דלק", path, desc, "he-IL")}</script>\n'
            f'{faq_ld}\n<script src="/app-promo.js" defer></script>\n<script src="/fuel-calc.js" defer></script>')
    body = f"""<section class="tool wrap narrow">
  <h1>מחשבון דלק לנסיעה</h1>
  <p class="lead">כמה תעלה לכם הנסיעה? מכניסים מרחק, כמה הרכב עושה לליטר ומחיר הדלק, ורואים מיד את העלות, גם הלוך-חזור ומחולק בין הנוסעים.</p>
  <form id="fuel-form" class="fuel-form" autocomplete="off" novalidate>
    <div class="fuel-field">
      <label for="fuel-distance">מרחק הנסיעה</label>
      <div class="fuel-input"><input id="fuel-distance" type="number" inputmode="decimal" min="0" step="any" value="100"><span class="fuel-suffix" id="fuel-distance-unit">ק״מ</span></div>
    </div>
    <label class="fuel-check"><input id="fuel-round" type="checkbox"> הלוך וחזור</label>
    <div class="fuel-field">
      <label for="fuel-consumption">צריכת דלק</label>
      <div class="fuel-input"><input id="fuel-consumption" type="number" inputmode="decimal" min="0" step="any" value="14">
        <select id="fuel-unit" class="fuel-unit-select" aria-label="יחידת צריכה"><option value="kmpl" selected>ק״מ לליטר</option><option value="l100">ליטר ל-100 ק״מ</option></select></div>
    </div>
    <div class="fuel-field">
      <label for="fuel-price">מחיר הדלק</label>
      <div class="fuel-input"><input id="fuel-price" type="number" inputmode="decimal" min="0" step="0.01" value="7.80"><span class="fuel-suffix" id="fuel-price-unit">₪ לליטר</span></div>
    </div>
    <div class="fuel-field">
      <label for="fuel-people">מתחלקים בין</label>
      <div class="fuel-input"><input id="fuel-people" type="number" inputmode="numeric" min="1" max="9" step="1" value="1"><span class="fuel-suffix">נוסעים</span></div>
    </div>
  </form>
  <div id="fuel-result" class="tool-result" aria-live="polite"></div>
  <script type="application/json" id="fuel-config">{cfg_json}</script>
  <template id="store-buttons">{store_buttons("compact")}</template>

  <div class="prose tool-info">
    <h2>איך המחשבון עובד</h2>
    <p>הנוסחה פשוטה: <strong>מרחק ÷ ק"מ לליטר × מחיר לליטר</strong>. אם בחרתם ליטר ל-100 ק"מ, החישוב הוא מרחק × צריכה ÷ 100 × מחיר. מחיר ברירת המחדל הוא בערך מחיר בנזין 95 בשירות עצמי; עדכנו אותו לפי התחנה, או למחיר הסולר אם יש לכם רכב דיזל.</p>
    <h2>כמה רכב צורך בממוצע?</h2>
    <ul>
      <li><strong>רכב קטן או משפחתי בנזין:</strong> בערך 13–17 ק"מ לליטר.</li>
      <li><strong>היברידי:</strong> בערך 18–24 ק"מ לליטר, בעיקר בעיר.</li>
      <li><strong>ג'יפון או SUV:</strong> בערך 9–13 ק"מ לליטר.</li>
    </ul>
    <p>הצריכה בפועל תלויה בסגנון הנהיגה, בעומס ובמצב הרכב. צמיגים בלחץ נמוך ומסנן אוויר סתום מעלים אותה. רוצים לבדוק את הרכב שלכם? <a href="/car-check">בדיקת רכב לפי מספר רישוי</a>.</p>
  </div>
  {faq_html}
</section>"""
    return layout(f"מחשבון דלק – כמה תעלה הנסיעה? חישוב לפי ק\"מ לליטר | {SITE_NAME}", desc, path, body, head)


def render_404():
    body = """<section class="wrap narrow page-head center">
  <h1>הדף לא נמצא</h1>
  <p class="lead">אולי חיפשתם את אחד המדריכים?</p>
  <p><a class="btn" href="/blog">למדריכים</a></p>
</section>"""
    return layout("הדף לא נמצא | Shasi", "הדף לא נמצא.", "/404", body)


def write(rel, content):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for f in STATIC.iterdir():
        shutil.copy(f, OUT / f.name)

    articles = [parse_article(p) for p in sorted(CONTENT.glob("*.html"))]
    articles.sort(key=lambda a: a["date"], reverse=True)
    by_slug = {a["slug"]: a for a in articles}

    write("index.html", render_home(articles))
    write("blog/index.html", render_blog(articles))
    write("about/index.html", render_about())
    write("privacy/index.html", render_privacy())
    write("car-check/index.html", render_car_check())
    write("fuel-calculator/index.html", render_fuel_calc())
    write("404.html", render_404())
    for a in articles:
        write(f"blog/{a['slug']}/index.html", render_article(a, by_slug))

    today = date.today().isoformat()
    urls = [("/", today), ("/car-check", today), ("/fuel-calculator", today), ("/blog", today), ("/about", today), ("/privacy", today)]
    urls += [(f"/blog/{a['slug']}", a["updated"]) for a in articles]
    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n'
                         f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"נבנו {len(articles)} מאמרים אל {OUT}")


if __name__ == "__main__":
    main()
