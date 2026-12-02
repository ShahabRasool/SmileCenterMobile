#!/usr/bin/env python3
"""Step 2 – build every page of the local Smile Center site from content.json.

Usage:  python3 _tools/build.py
Writes index.html, <page>.html and blog/<post>.html in the project root.
Header, footer and shared blocks live here, so one change updates every page.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
C = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf8'))
PAGES, POSTS, REVIEWS = C['pages'], C['posts'], C['reviews']
REVIEW_COUNT = C.get('review_count') or '1281'
POSTS.sort(key=lambda p: p['date'], reverse=True)

PHONE, TEL, EMAIL = '(251) 494-6187', 'tel:+12514946187', 'info@smilecentermobile.com'
ADDR1, ADDR2 = '1080 Montlimar Dr', 'Mobile, AL 36609'
MAPS = 'https://maps.app.goo.gl/psnx4z1XzdaiFLZZ8'
GREVIEW = 'http://search.google.com/local/writereview?placeid=ChIJhyd4Mm1NmogRJR2aC_izlmw'
FB = 'https://facebook.com/Smile%20Center,%20Inc.%20-%20Dr%20Alex%20White,%20DDS-144096832378455'
IG = 'https://www.instagram.com/smilecentermobile'
YELP = 'https://www.yelp.com/biz/smile-center-mobile-6'
MAP_EMBED = 'https://www.google.com/maps?q=1080+Montlimar+Dr,+Mobile,+AL+36609&amp;output=embed'
HOURS = [(1, 'Monday', '8:00 am – 5:00 pm'), (2, 'Tuesday', '9:00 am – 7:00 pm'), (3, 'Wednesday', '8:00 am – 5:00 pm'),
         (4, 'Thursday', '9:00 am – 7:00 pm'), (5, 'Friday', '8:00 am – 5:00 pm'),
         (6, 'Saturday <small>(one a month)</small>', '8:00 am – 1:00 pm'), (0, 'Sunday', 'Closed')]

# slug, name, icon, short text (from the live home page)
SERVICES = [
    ('general-dentistry', 'General Dentistry', 'dentistry-8.png', 'We prefer to provide more minor, preventive care than to see patients suffer with more intensive treatments from a problem that was not managed in time.'),
    ('cosmetic-dentistry', 'Cosmetic Dentistry', 'tooth-whitening-14.png', 'A beautiful smile is one of the most sought after cosmetic features in the world.'),
    ('pediatric-dentistry', 'Pediatric Dentistry', 'children-7.png', 'Our dentists and entire staff understand the importance of good oral health for young children.'),
    ('dental-implants', 'Dental Implants', 'implant-9.png', 'When you have missing teeth, an alternative solution to dentures is dental implants.'),
    ('orthodontics', 'Orthodontics', '007-braces.png', 'Diagnosing, preventing, and treating malocclusions and other irregularities in the teeth and jaws.'),
    ('root-canal-therapy', 'Root Canal Therapy', '017-clear.png', 'Removing diseased nerve tissue from inside the tooth to save it from extraction and stop infection spreading.'),
    ('advanced-technology', 'Advanced Technology', '019-dentist-chair.png', 'Computerized imaging lets us understand your oral health and tailor treatment plans with utmost accuracy.'),
    ('laughing-gas', 'Laughing Gas', '026-happy.png', 'Nitrous oxide offers patients a unique blend of relaxation and comfort during dental procedures.'),
    ('oral-cancer-screening', 'Oral Cancer Screening', '031-dentist-day.png', 'Regular oral cancer screenings are crucial for early detection and timely treatment.'),
    ('dentures', 'Dentures', 'denture.png', 'Custom-made prosthetics that help you eat, speak, and smile with confidence.'),
    ('family-dentistry', 'Family Dentistry', 'family.png', 'Regular check-ups and cleanings for the whole family catch issues early, when they are easier to treat.'),
    ('anxiety-free-dentistry', 'Anxiety Free Dentistry', '027-happy.png', 'In addition to our sedatives, we also offer a comfort menu and beverages.'),
    ('gum-therapy', 'Gum Therapy', 'gums.png', 'Gum disease damages the soft tissue around teeth. We treat it early to protect the bone that supports your teeth.'),
]
SVC = {s[0]: s for s in SERVICES}

ABOUT_MENU = [('about', 'About Us'), ('meet-the-doctor', 'Meet The Doctor'), ('community-outreach', 'Community Outreach'),
              ('office-tour', 'Office Tour'), ('reviews', 'Reviews'), ('media', 'Media')]
PATIENT_MENU = [('new-patients', 'New Patients'), ('appointments', 'Appointments'), ('financial', 'Financial'),
                ('patient-forms', 'Patient Forms'), ('educational-videos', 'Educational Videos'), ('blog', 'Blog'),
                ('covid-19', 'COVID-19')]


def e(s):
    return html.escape(s, quote=True)


def svg(name, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<svg{c} aria-hidden="true"><use href="#i-{name}"/></svg>'


SPRITE = open(os.path.join(HERE, 'sprite.svg'), encoding='utf8').read()


def hours_rows():
    return ''.join(f'<tr data-day="{d}"{" class=closed" if d == 0 else ""}><td>{n}</td><td>{h}</td></tr>' for d, n, h in HOURS)


# ---------------------------------------------------------------- layout
def head(title, desc, R, image='assets/images/Smile-Center-1.jpg', canonical=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc[:300])}">
<meta name="theme-color" content="#0d2954">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc[:300])}">
<meta property="og:image" content="{R}{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{R}assets/images/logo-white.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}assets/css/style.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Dentist","name":"Smile Center","url":"https://smilecentermobile.com/","telephone":"+1-251-494-6187","email":"{EMAIL}","image":"https://smilecentermobile.com/wp-content/uploads/2025/10/Smile-Center-1.jpg","address":{{"@type":"PostalAddress","streetAddress":"{ADDR1}","addressLocality":"Mobile","addressRegion":"AL","postalCode":"36609","addressCountry":"US"}},"openingHours":["Mo 08:00-17:00","Tu 09:00-19:00","We 08:00-17:00","Th 09:00-19:00","Fr 08:00-17:00"]}}</script>
</head>
'''


def header(R, active=''):
    def act(*slugs):
        return ' class="active"' if active in slugs else ''
    svc_links = ''.join(f'<a href="{R}{s}.html"><img src="{R}assets/icons/{i}" alt="">{n}</a>' for s, n, i, _ in SERVICES)
    about_links = ''.join(f'<a href="{R}{s}.html">{n}</a>' for s, n in ABOUT_MENU)
    pat_links = ''.join(f'<a href="{R}{s}.html">{n}</a>' for s, n in PATIENT_MENU)
    m_svc = ''.join(f'<a href="{R}{s}.html">{n}</a>' for s, n, _, _ in SERVICES)
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
{SPRITE}
<div class="topbar">
  <div class="container">
    <div class="topbar-info">
      <a class="addr" href="{MAPS}" target="_blank" rel="noopener">{svg('pin')}{ADDR1}, {ADDR2}</a>
      <a href="mailto:{EMAIL}">{svg('mail')}{EMAIL}</a>
      <span class="open-status" data-open-status>{svg('clock')}Mon–Fri 8 AM–5 PM · Tue &amp; Thu until 7 PM</span>
    </div>
    <div class="topbar-right">
      <a class="rate" href="{GREVIEW}" target="_blank" rel="noopener">{svg('star')} Rate Us</a>
      <div class="socials">
        <a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{svg('fb')}</a>
        <a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{svg('ig')}</a>
        <a href="{YELP}" target="_blank" rel="noopener" aria-label="Yelp">{svg('yelp')}</a>
      </div>
    </div>
  </div>
</div>
<header class="header">
  <div class="container">
    <a href="{R}index.html" class="logo" aria-label="Smile Center home"><img src="{R}assets/images/logo.png" alt="Smile Center" width="740" height="410"></a>
    <ul class="nav">
      <li><a href="{R}index.html"{act('home')}>Home</a></li>
      <li><a href="{R}services.html"{act('services', *SVC)}>Services {svg('chev', 'chev')}</a>
        <div class="dropdown mega">{svc_links}<a class="all" href="{R}services.html">View all services →</a></div></li>
      <li><a href="{R}about.html"{act(*[s for s, _ in ABOUT_MENU])}>About {svg('chev', 'chev')}</a>
        <div class="dropdown single">{about_links}</div></li>
      <li><a href="{R}new-patients.html"{act(*[s for s, _ in PATIENT_MENU], 'post')}>Patient Info {svg('chev', 'chev')}</a>
        <div class="dropdown single">{pat_links}</div></li>
      <li><a href="{R}contact.html"{act('contact', 'hiring-info')}>Contact {svg('chev', 'chev')}</a>
        <div class="dropdown single"><a href="{R}contact.html">Contact Us</a><a href="{R}hiring-info.html">Hiring Info</a></div></li>
    </ul>
    <div class="header-cta">
      <a href="{TEL}" class="header-phone"><span class="ic">{svg('phone')}</span><span><small>Need help? Call us</small><strong>{PHONE}</strong></span></a>
      <a href="{R}appointments.html" class="btn btn-primary btn-book">{svg('calendar')}Book Appointment</a>
      <button class="burger" aria-label="Open menu" aria-expanded="false"><span></span></button>
    </div>
  </div>
</header>
<div class="mobile-menu" aria-label="Mobile menu">
  <div class="mobile-panel">
    <button class="close" aria-label="Close menu">&times;</button>
    <img class="logo-m" src="{R}assets/images/logo.png" alt="Smile Center">
    <nav>
      <a href="{R}index.html">Home</a>
      <details><summary>Services</summary><a href="{R}services.html">All Services</a>{m_svc}</details>
      <details><summary>About</summary>{about_links}</details>
      <details><summary>Patient Information</summary>{pat_links}</details>
      <a href="{R}contact.html">Contact</a>
      <a href="{R}hiring-info.html">Hiring Info</a>
    </nav>
    <a href="{R}appointments.html" class="btn btn-primary">{svg('calendar')}Book Appointment</a>
    <a href="{TEL}" class="btn btn-ghost">{svg('phone')}Call {PHONE}</a>
  </div>
</div>
<main id="main">
'''


def cta_band(R):
    return f'''<section class="cta">
  <div class="container">
    <div class="cta-card reveal">
      <div>
        <span class="eyebrow light">Appointments</span>
        <h2>We will do our best to accommodate your busy schedule.</h2>
        <p>Request an appointment today! New patients: $79 comprehensive exam and x-rays.</p>
      </div>
      <div class="actions">
        <a href="{R}appointments.html" class="btn btn-primary">{svg('calendar')}Request Appointment</a>
        <a href="{TEL}" class="btn btn-outline-white">{svg('phone')}{PHONE}</a>
      </div>
    </div>
  </div>
</section>
'''


def footer(R):
    svc = ''.join(f'<li><a href="{R}{s}.html">{n}</a></li>' for s, n, _, _ in SERVICES[:7])
    return f'''</main>
<footer class="footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <a href="{R}index.html" class="flogo"><img src="{R}assets/images/logo.png" alt="Smile Center"></a>
        <p>At Smile Center, we help you achieve the smile you dream of having — with preventative, restorative, and cosmetic dental care in Mobile, AL.</p>
        <div class="socials">
          <a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{svg('fb')}</a>
          <a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{svg('ig')}</a>
          <a href="{YELP}" target="_blank" rel="noopener" aria-label="Yelp">{svg('yelp')}</a>
          <a href="{GREVIEW}" target="_blank" rel="noopener" aria-label="Google reviews">{svg('star')}</a>
        </div>
      </div>
      <div>
        <h4>Useful Links</h4>
        <ul>
          <li><a href="{R}index.html">Home</a></li><li><a href="{R}about.html">About</a></li>
          <li><a href="{R}new-patients.html">New Patients</a></li><li><a href="{R}appointments.html">Appointments</a></li>
          <li><a href="{R}financial.html">Financial</a></li><li><a href="{R}patient-forms.html">Patient Forms</a></li>
          <li><a href="{R}blog.html">Blog</a></li><li><a href="{R}hiring-info.html">Hiring Info</a></li>
          <li><a href="{R}contact.html">Contact</a></li>
        </ul>
      </div>
      <div>
        <h4>Services</h4>
        <ul>{svc}<li><a href="{R}services.html">All Services →</a></li></ul>
      </div>
      <div>
        <h4>Contact Us</h4>
        <ul class="footer-contact">
          <li>{svg('pin')}<a href="{MAPS}" target="_blank" rel="noopener">{ADDR1}<br>{ADDR2}</a></li>
          <li>{svg('phone')}<a href="{TEL}">{PHONE}</a></li>
          <li>{svg('mail')}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li>{svg('clock')}<span>Mon, Wed, Fri 8 AM – 5 PM<br>Tue &amp; Thu 9 AM – 7 PM<br>One Saturday a month 8 AM – 1 PM</span></li>
        </ul>
        <a href="{R}appointments.html" class="btn btn-primary btn-sm">Request Appointment</a>
      </div>
    </div>
  </div>
  <div class="container footer-bottom">
    <p>© Copyright <span class="year">2026</span> Smile Center. All rights reserved.</p>
    <nav><a href="{R}sitemap.html">Sitemap</a><a href="{R}accessibility.html">Accessibility</a><a href="{R}privacy-policy.html">Privacy Policy</a><a href="{R}terms-and-conditions.html">Terms &amp; Conditions</a></nav>
  </div>
</footer>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Photo viewer">
  <button class="lb-close" aria-label="Close">&times;</button>
  <button class="lb-prev" aria-label="Previous photo">&#8249;</button>
  <img src="" alt="">
  <button class="lb-next" aria-label="Next photo">&#8250;</button>
</div>
<div class="video-modal" role="dialog" aria-modal="true" aria-label="Video player">
  <button class="vm-close" aria-label="Close video">&times;</button>
  <div class="vm-frame"></div>
</div>
<div class="mobile-bar">
  <a href="{TEL}">{svg('phone')}Call</a>
  <a href="sms:+12514946187">{svg('sms')}Text</a>
  <a href="{R}appointments.html">{svg('calendar')}Book</a>
</div>
<button class="to-top" aria-label="Back to top">{svg('up')}</button>
<script src="{R}assets/js/main.js"></script>
</body>
</html>
'''


def page_hero(R, title, crumbs, sub='', image='assets/images/Smile-Center-5.jpg'):
    bc = f'<a href="{R}index.html">Home</a>' + ''.join(
        f'<span>/</span><a href="{R}{h}">{e(n)}</a>' if h else f'<span>/</span><b>{e(n)}</b>' for n, h in crumbs)
    s = f'<p class="ph-sub">{sub}</p>' if sub else ''
    return f'''<section class="page-hero">
  <div class="ph-bg"><img src="{R}{image}" alt=""></div>
  <div class="container">
    <nav class="breadcrumb" aria-label="Breadcrumb">{bc}</nav>
    <h1>{e(title)}</h1>
    {s}
  </div>
  <svg class="ph-wave" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80V40C240 0 480 0 720 30s480 50 720 10v40z" fill="#fff"/></svg>
</section>
'''


def sidebar(R, current=''):
    links = ''.join(f'<a href="{R}{s}.html"{" class=current" if s == current else ""}><img src="{R}assets/icons/{i}" alt="">{n}{svg("arrow")}</a>'
                    for s, n, i, _ in SERVICES)
    return f'''<aside class="sidebar">
  <div class="side-card side-services"><h3>Our Services</h3>{links}</div>
  <div class="side-card side-offer">
    <span class="eyebrow light">New Patient Special</span>
    <strong class="big">$79</strong>
    <p>Comprehensive exam and x-rays</p>
    <a href="{R}appointments.html" class="btn btn-white">{svg('calendar')}Book Appointment</a>
    <a href="{TEL}" class="side-phone">{svg('phone')}{PHONE}</a>
  </div>
  <div class="side-card"><h3>Office Hours</h3><table class="hours">{hours_rows()}</table></div>
</aside>
'''


def prose(body, R):
    return body.replace('{{R}}', R)


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf8').write(content)


def first_text(h, n=160):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    return t[:n].rsplit(' ', 1)[0] + '…' if len(t) > n else t


def page(slug, title, body, R='', active=None, desc='', image='assets/images/Smile-Center-1.jpg'):
    write(slug + '.html' if '/' not in slug else slug,
          head(f'{title} | Smile Center – Dentist in Mobile, AL', desc or first_text(body), R, image)
          + header(R, active or slug) + body + footer(R))


# ---------------------------------------------------------------- shared blocks
def review_cards(R, items):
    out = []
    for r in items:
        ini = r['name'][:1].upper()
        out.append(f'''<article class="g-review reveal">
  <header><span class="av">{e(ini)}</span><div><strong>{e(r['name'])}</strong><small>Google review</small></div>{svg('google', 'g-ico')}</header>
  <div class="stars">{svg('star') * 5}</div>
  <p>{e(r['text'])}</p>
</article>''')
    return ''.join(out)


VIDEOS = [
    ('assets/uploads/2026/06/5Video-Five.mp4', 'Meet Dr. Alex White', 'assets/images/Smile-Center-15.jpg'),
    ('assets/uploads/2025/07/Smile-Center-Testimonial.mp4', 'Patient testimonial', 'assets/images/Smile-Center-5.jpg'),
    ('assets/uploads/2025/07/testimonials-videoDentist-Mobile-AL.mp4', 'Patient testimonial', 'assets/images/Smile-Center-10.jpg'),
    ('assets/uploads/2025/07/testimonialsAirport-Blvd.mp4', 'Patient testimonial', 'assets/images/Smile-Center-6.jpg'),
    ('assets/uploads/2025/07/testimonialsAirport-Blvd_2.mp4', 'Patient testimonial', 'assets/images/Smile-Center-12.jpg'),
    ('assets/uploads/2026/06/7-Video-Seven-Testimonial.mp4', 'Patient testimonial', 'assets/images/Smile-Center-4.jpg'),
    ('assets/uploads/2026/06/2-Video-Two-Commerical-Testimonial.mp4', 'Smile Center commercial', 'assets/images/Smile-Center-2.jpg'),
    ('assets/uploads/2026/06/3-Video-Three-Commerical-Testimonial.mp4', 'Smile Center commercial', 'assets/images/Smile-Center-7.jpg'),
]


def video_card(R, src, label, poster, cls=''):
    return f'''<button class="video-card {cls}" type="button" data-video="{R}{src}">
  <img src="{R}{poster}" alt="" loading="lazy"><span class="play">{svg('play')}</span><span class="vc-label">{e(label)}</span>
</button>'''


def yt_card(vid, label):
    return f'''<a class="video-card reveal" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener" data-youtube="{vid}">
  <img src="https://img.youtube.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"><span class="play">{svg('play')}</span><span class="vc-label">{e(label)}</span>
</a>'''


def blog_card(R, p):
    d = format_date(p['date'])
    img = p['image'].replace('{{R}}', R) or R + 'assets/images/Smile-Center-5.jpg'
    return f'''<a class="post-card reveal" href="{R}blog/{p['slug']}.html" data-title="{e(p['title'].lower())}">
  <div class="pc-img"><img src="{img}" alt="" loading="lazy"><span class="pc-date">{d}</span></div>
  <div class="pc-body"><h3>{e(p['title'])}</h3><p>{e(p['excerpt'])}</p><span class="more"><i>{svg('arrow')}</i>Read article</span></div>
</a>'''


def format_date(iso):
    y, m, d = iso.split('-')
    months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    return f'{months[int(m) - 1]} {int(d)}, {y}'


def appointment_form(R, kind='appointment'):
    """Same fields as the live Gravity Forms form."""
    appt = kind == 'appointment'
    extra = f'''
      <div class="field"><label for="f-date">Preferred Date</label><input id="f-date" name="preferred_date" type="date"></div>
      <div class="field"><label for="f-time">Preferred Time</label>
        <select id="f-time" name="preferred_time"><option>Morning</option><option>Afternoon</option><option>Evening</option></select></div>''' if appt else ''
    sms = f'''
      <fieldset class="field full sms">
        <legend>SMS Opt-in or Opt-out</legend>
        <label class="radio"><input type="radio" name="sms" value="Opt into receiving SMS"> Opt into receiving SMS</label>
        <label class="radio"><input type="radio" name="sms" value="Opt out of receiving SMS"> Opt out of receiving SMS</label>
        <small>By providing my phone number, I consent to receive SMS text messages for appointment reminders, marketing messages, and general two-way communication. Msg frequency varies. Msg&amp;data rates may apply. Reply HELP for support. Reply STOP to opt out. <a href="{R}privacy-policy.html">Privacy Policy</a> | <a href="{R}terms-and-conditions.html">Terms and Conditions</a></small>
      </fieldset>''' if appt else ''
    note = ('Please use this form for general information purposes only. DO NOT send personal health information through this form. Specific patient care must be addressed during your appointment.'
            + ('<br><br>Please complete the following form to request an appointment. Please also note that availability will vary depending on your request. Your appointment will be confirmed by phone by a member of our staff. Thank you!' if appt else ''))
    return f'''<form class="sc-form" data-form="{kind}" action="{R}form-handler.php" method="post" novalidate>
  <p class="form-note">{note}</p>
  <div class="form-grid">
    <div class="hp" aria-hidden="true"><label>Leave empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
    <div class="field"><label for="f-name">Name <b>*</b></label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="field"><label for="f-phone">Phone <b>*</b></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" placeholder="(999) 999-9999" required></div>
    <div class="field full"><label for="f-email">Email <b>*</b></label><input id="f-email" name="email" type="email" autocomplete="email" required></div>{extra}
    <div class="field full"><label for="f-msg">Message <b>*</b></label><textarea id="f-msg" name="message" rows="5" required></textarea></div>{sms}
  </div>
  <input type="hidden" name="form" value="{kind}">
  <button type="submit" class="btn btn-primary btn-lg">{svg('send')}{'Request Appointment' if appt else 'Send Message'}</button>
  <div class="form-status" role="status" aria-live="polite"></div>
</form>'''


# ---------------------------------------------------------------- pages
def build_home():
    R = ''
    body = open(os.path.join(HERE, 'home.html'), encoding='utf8').read()
    svc_cards = ''.join(
        f'<a class="svc reveal" href="{s}.html"><span class="svc-ic"><img src="assets/icons/{i}" alt=""></span><h3>{n}</h3><p>{t}</p><span class="more"><i>{svg("arrow")}</i>Learn More</span></a>'
        for s, n, i, t in SERVICES[1:])
    marquee = ''.join(f'<span>{n}</span>{svg("sparkle")}' for _, n, _, _ in SERVICES)
    ins = re.findall(r'<li>(.*?)</li>', PAGES['financial']['html'])
    ins_html = ''.join(f'<span>{x}</span>' for x in ['CareCredit', 'Smile Center Dental Savings Plan'] + ins)
    vids = ''.join(video_card(R, *v) for v in VIDEOS[1:4])
    body = (body.replace('{{SERVICE_CARDS}}', svc_cards).replace('{{MARQUEE}}', marquee * 2)
            .replace('{{REVIEWS}}', review_cards(R, REVIEWS[:6])).replace('{{REVIEW_COUNT}}', REVIEW_COUNT)
            .replace('{{VIDEOS}}', vids).replace('{{INSURANCE}}', ins_html * 2)
            .replace('{{POSTS}}', ''.join(blog_card(R, p) for p in POSTS[:3]))
            .replace('{{HOURS}}', hours_rows()))
    body = re.sub(r'\{\{svg:(\w+)\}\}', lambda m: svg(m.group(1)), body)
    write('index.html', head('Dentist in Mobile, AL | Smile Center – Dr. Alex White, DDS',
                             'Smile Center is a family and cosmetic dentist in Mobile, AL led by Dr. Alex White, DDS. New patient special: $79 comprehensive exam and x-rays. Call (251) 494-6187.', R)
          + header(R, 'home') + body + cta_band(R) + footer(R))


def build_service(slug):
    R = ''
    s = SVC[slug]
    p = PAGES[slug]
    img = re.search(r'<img src="\{\{R\}\}([^"]+)"', p['html'])
    idx = [x[0] for x in SERVICES].index(slug)
    related = [SERVICES[(idx + k) % len(SERVICES)] for k in (1, 2, 3)]
    rel = ''.join(f'<a class="svc reveal" href="{r[0]}.html"><span class="svc-ic"><img src="assets/icons/{r[2]}" alt=""></span><h3>{r[1]}</h3><p>{r[3]}</p><span class="more"><i>{svg("arrow")}</i>Learn More</span></a>' for r in related)
    body = (page_hero(R, p['title'], [('Services', 'services.html'), (s[1], '')], s[3], img.group(1) if img else 'assets/images/Smile-Center-5.jpg')
            + f'''<section class="section inner">
  <div class="container with-sidebar">
    <article class="prose service-prose reveal">{prose(p['html'], R)}</article>
    {sidebar(R, slug)}
  </div>
</section>
<section class="section related">
  <div class="container">
    <div class="section-head reveal"><span class="eyebrow">Explore More</span><h2 class="h2">Related <em>services</em></h2></div>
    <div class="svc-grid three">{rel}</div>
  </div>
</section>
''' + cta_band(R))
    page(slug, p['title'], body, R, slug, s[3], img.group(1) if img else '')


def build_generic(slug, crumbs=None, sub='', wide=False, image='assets/images/Smile-Center-5.jpg', extra=''):
    R = ''
    p = PAGES[slug]
    t = p['title']
    body = (page_hero(R, t, crumbs or [(t, '')], sub, image)
            + f'''<section class="section inner">
  <div class="container{' narrow' if not wide else ''}">
    <article class="prose reveal">{prose(p['html'], R)}</article>
    {extra}
  </div>
</section>
''' + cta_band(R))
    page(slug, t, body, R, slug)


def build_services():
    R = ''
    cards = ''.join(f'<a class="svc reveal" href="{s}.html"><span class="svc-ic"><img src="assets/icons/{i}" alt=""></span><h3>{n}</h3><p>{t}</p><span class="more"><i>{svg("arrow")}</i>Learn More</span></a>' for s, n, i, t in SERVICES)
    body = (page_hero(R, 'Our Dental Services', [('Services', '')], 'You and your family can take advantage of a full range of dental services here at Smile Center.', 'assets/uploads/2025/06/dentalservices_img.jpg')
            + f'''<section class="section inner">
  <div class="container">
    <div class="split-intro reveal">
      <img src="assets/uploads/2025/06/dentalservices_img.jpg" alt="Dental services in Mobile, AL">
      <div><span class="eyebrow">What We Offer</span><h2 class="h2">Complete care for <em>every smile</em></h2>
      <p class="lead">You and your family can take advantage of a full range of dental services here at Smile Center. During each visit, you will be treated by trained professionals who will provide top quality care to prevent dental problems and treat current conditions.</p>
      <a href="appointments.html" class="btn btn-primary">{svg('calendar')}Request an Appointment</a></div>
    </div>
    <div class="svc-grid">{cards}</div>
  </div>
</section>
''' + cta_band(R))
    page('services', 'Services', body, R, 'services', 'Full range of general, cosmetic, pediatric and restorative dental services in Mobile, AL.')


def build_doctor():
    R = ''
    body = (page_hero(R, 'Meet The Doctor', [('About', 'about.html'), ('Meet The Doctor', '')], 'Committed to excellence in dental care', 'assets/images/Smile-Center-4.jpg')
            + f'''<section class="section doctor-page">
  <div class="container doctor-grid">
    <div class="doc-photo reveal">
      <img class="sun" src="assets/images/logo-white.png" alt="" aria-hidden="true">
      <div class="frame"><img src="assets/images/Smile-Center-15.jpg" alt="Dr. Alex White, DDS"></div>
      <div class="award"><span class="ic">{svg('award')}</span><div><strong>America’s Best Dentist</strong><small>Named in 2021</small></div></div>
    </div>
    <div class="reveal">
      <span class="eyebrow">Meet the Doctor</span>
      <h2 class="h2">Dr. Alex White, DDS</h2>
      <p class="role">Committed to Excellence in Dental Care</p>
      <div class="prose">
        <p>Dr. Alex White, a graduate of the University of Oklahoma College of Dentistry, has been providing exceptional care since 1991. Prior to dentistry, he served as a crew member aboard the Boeing E-3 AWACS aircraft after graduating from the U.S. Air Force Academy in 1982.</p>
        <p>Dr. White specializes in a range of dental services, including teeth whitening, root canals, dental implants, and orthodontics. He was named “America’s Best Dentist” in 2021 and is an active member of the AGD, ALDA, ADA and NDA. He also contributes to local civic and social groups in Mobile, Alabama.</p>
        <p>Dr. White has been married since 1993 and has three children. His dedication to both patient care and community service is at the heart of everything he does.</p>
      </div>
      <div class="timeline light">
        <div><strong>1982</strong><small>U.S. Air Force Academy graduate</small></div>
        <div><strong>1991</strong><small>Began practicing dentistry</small></div>
        <div><strong>2021</strong><small>Named “America’s Best Dentist”</small></div>
      </div>
      <div class="memberships light"><span>AGD</span><span>ALDA</span><span>ADA</span><span>NDA</span></div>
    </div>
  </div>
</section>
<section class="section video-section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow center">Watch</span><h2 class="h2">Hear from <em>Dr. White</em></h2></div>
    <div class="video-feature reveal">{video_card(R, *VIDEOS[0], cls='big')}</div>
  </div>
</section>
''' + cta_band(R))
    page('meet-the-doctor', 'Meet The Doctor', body, R, 'meet-the-doctor', 'Dr. Alex White, DDS – graduate of the University of Oklahoma College of Dentistry, providing exceptional care in Mobile, AL since 1991.', 'assets/images/Smile-Center-15.jpg')


def gallery_page(slug, title, sub, images, intro=''):
    R = ''
    items = ''.join(f'<button class="g-item reveal" type="button"><img src="{src}" alt="{e(alt)}" loading="lazy"><span>{e(alt)}</span></button>' for src, alt in images)
    body = (page_hero(R, title, [('About', 'about.html'), (title, '')], sub, images[0][0])
            + f'''<section class="section inner">
  <div class="container">
    {intro}
    <div class="masonry">{items}</div>
  </div>
</section>
''' + cta_band(R))
    page(slug, title, body, R, slug, sub, images[0][0])


def build_reviews():
    R = ''
    ytc = yt_card('ZXBv5e35J_I', 'Patient testimonial') + yt_card('40Cj61BGUCc', 'Smile Center commercial')
    vids = ''.join(video_card(R, *v) for v in VIDEOS[1:5])
    body = (page_hero(R, 'Patient Reviews', [('About', 'about.html'), ('Reviews', '')], 'Kind words from our patients', 'assets/images/Smile-Center-6.jpg')
            + f'''<section class="section inner">
  <div class="container">
    <div class="rating-summary reveal">
      <div class="rs-left">{svg('google', 'rs-g')}<div><strong>EXCELLENT</strong><div class="stars">{svg('star') * 5}</div><small>Based on <b>{REVIEW_COUNT}</b> Google reviews</small></div></div>
      <p>We greatly value the kind words shared by our patients. Their positive experiences reflect our commitment to excellent care.</p>
      <a href="{GREVIEW}" class="btn btn-primary" target="_blank" rel="noopener">{svg('star')}Write a Review</a>
    </div>
    <div class="review-grid">{review_cards(R, REVIEWS)}</div>
  </div>
</section>
<section class="section video-section">
  <div class="container">
    <div class="section-head center reveal"><span class="eyebrow center">Video Testimonials</span><h2 class="h2">Our patients, <em>in their words</em></h2></div>
    <div class="video-grid">{ytc}{vids}</div>
  </div>
</section>
''' + cta_band(R))
    page('reviews', 'Reviews', body, R, 'reviews', f'Read {REVIEW_COUNT} Google reviews and watch video testimonials from Smile Center patients in Mobile, AL.')


def build_media():
    R = ''
    yt = yt_card('SDk5mGoXHro', 'Smile Center on YouTube')
    vids = ''.join(video_card(R, *v) for v in VIDEOS[5:8])
    body = (page_hero(R, 'Media', [('About', 'about.html'), ('Media', '')], 'Smile Center in the spotlight', 'assets/images/Smile-Center-2.jpg')
            + f'''<section class="section inner"><div class="container"><div class="video-grid">{yt}{vids}</div></div></section>''' + cta_band(R))
    page('media', 'Media', body, R, 'media', 'Videos and media features from Smile Center, Mobile AL.')


def build_contact():
    R = ''
    body = (page_hero(R, 'Contact Your Mobile Dentist', [('Contact', '')], 'We invite you to contact us today to discuss your care.', 'assets/images/Smile-Center-7.jpg')
            + f'''<section class="section inner">
  <div class="container">
    <div class="contact-tiles">
      <a class="tile reveal" href="{MAPS}" target="_blank" rel="noopener"><span class="ic">{svg('pin')}</span><small>Visit us</small><strong>{ADDR1}<br>{ADDR2}</strong></a>
      <a class="tile reveal" href="{TEL}"><span class="ic">{svg('phone')}</span><small>Call us</small><strong>{PHONE}</strong></a>
      <a class="tile reveal" href="mailto:{EMAIL}"><span class="ic">{svg('mail')}</span><small>Email us</small><strong>{EMAIL}</strong></a>
    </div>
    <div class="form-layout">
      <div class="form-card reveal"><span class="eyebrow">Send Us A Message</span><h2 class="h2 sm">How can we <em>help?</em></h2>{appointment_form(R, 'contact')}</div>
      <div class="form-side reveal">
        <div class="side-card"><h3>Office Hours</h3><table class="hours">{hours_rows()}</table></div>
        <div class="map-card"><iframe title="Map to Smile Center" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
      </div>
    </div>
  </div>
</section>
''')
    page('contact', 'Contact', body, R, 'contact', 'Contact Smile Center at 1080 Montlimar Dr, Mobile, AL 36609. Call (251) 494-6187.')


def build_appointments():
    R = ''
    body = (page_hero(R, 'Request An Appointment', [('Patient Info', 'new-patients.html'), ('Appointments', '')], 'We will do our best to accommodate your busy schedule.', 'assets/images/Smile-Center-10.jpg')
            + f'''<section class="section inner">
  <div class="container form-layout">
    <div class="form-card reveal"><span class="eyebrow">Book Online</span><h2 class="h2 sm">Request your <em>visit</em></h2>{appointment_form(R, 'appointment')}</div>
    <div class="form-side reveal">
      <div class="side-card side-offer">
        <span class="eyebrow light">New Patient Special</span><strong class="big">$79</strong>
        <p>Comprehensive exam and x-rays</p>
        <a href="{TEL}" class="btn btn-white">{svg('phone')}Prefer to call? {PHONE}</a>
      </div>
      <div class="side-card"><h3>Office Hours</h3><table class="hours">{hours_rows()}</table></div>
      <div class="side-card steps"><h3>What happens next?</h3>
        <ol><li><b>1</b><span>Send your request with your preferred date and time.</span></li>
        <li><b>2</b><span>A member of our staff confirms your appointment by phone.</span></li>
        <li><b>3</b><span>Fill out your <a href="patient-forms.html">patient forms</a> online before your visit.</span></li></ol>
      </div>
    </div>
  </div>
</section>
''')
    page('appointments', 'Appointments', body, R, 'appointments', 'Request an appointment at Smile Center in Mobile, AL. New patient special: $79 comprehensive exam and x-rays.')


def build_blog():
    R = ''
    cards = ''.join(blog_card(R, p) for p in POSTS)
    body = (page_hero(R, 'Our Blog', [('Blog', '')], 'Dental tips, treatments and news from Smile Center', 'assets/images/Smile-Center-4.jpg')
            + f'''<section class="section inner">
  <div class="container">
    <div class="blog-tools reveal">
      <label class="search">{svg('search')}<input type="search" placeholder="Search {len(POSTS)} articles…" data-blog-search aria-label="Search articles"></label>
    </div>
    <div class="post-grid" data-blog-grid>{cards}</div>
    <p class="no-results" hidden>No articles match your search.</p>
    <div class="center-btn"><button class="btn btn-navy" data-load-more>Load more articles</button></div>
  </div>
</section>
''' + cta_band(R))
    page('blog', 'Blog', body, R, 'blog', 'Dental health articles and tips from Smile Center in Mobile, AL.')
    for i, p in enumerate(POSTS):
        R = '../'
        img = p['image'].replace('{{R}}', R)
        recent = ''.join(f'<a href="{q["slug"]}.html" class="recent"><img src="{q["image"].replace("{{R}}", R)}" alt="" loading="lazy"><span>{e(q["title"])}<small>{format_date(q["date"])}</small></span></a>'
                         for q in POSTS[:6] if q['slug'] != p['slug'][:5])
        prev_p = POSTS[i + 1] if i + 1 < len(POSTS) else None
        next_p = POSTS[i - 1] if i > 0 else None
        nav = '<nav class="post-nav">' + (f'<a href="{prev_p["slug"]}.html"><small>← Previous</small>{e(prev_p["title"])}</a>' if prev_p else '<span></span>') + \
              (f'<a class="next" href="{next_p["slug"]}.html"><small>Next →</small>{e(next_p["title"])}</a>' if next_p else '') + '</nav>'
        body = (page_hero(R, p['title'], [('Blog', 'blog.html'), (format_date(p['date']), '')], '', img[3:] if img.startswith('../') else 'assets/images/Smile-Center-4.jpg')
                + f'''<section class="section inner">
  <div class="container with-sidebar">
    <article class="prose post reveal">
      {f'<img class="feature" src="{img}" alt="">' if img else ''}
      {prose(p['html'], R)}
      {nav}
    </article>
    <aside class="sidebar">
      <div class="side-card side-offer"><span class="eyebrow light">New Patient Special</span><strong class="big">$79</strong><p>Comprehensive exam and x-rays</p><a href="{R}appointments.html" class="btn btn-white">{svg('calendar')}Book Appointment</a><a href="{TEL}" class="side-phone">{svg('phone')}{PHONE}</a></div>
      <div class="side-card"><h3>Recent Articles</h3>{recent}</div>
    </aside>
  </div>
</section>
''' + cta_band(R))
        write(f'blog/{p["slug"]}.html', head(f'{p["title"]} | Smile Center Blog', p['excerpt'], R, img[3:] if img else '')
              + header(R, 'post') + body + footer(R))


def build_sitemap():
    R = ''
    grp = [('Main', [('index', 'Home'), ('about', 'About'), ('meet-the-doctor', 'Meet The Doctor'), ('office-tour', 'Office Tour'),
                     ('community-outreach', 'Community Outreach'), ('reviews', 'Reviews'), ('media', 'Media'), ('contact', 'Contact'), ('hiring-info', 'Hiring Info')]),
           ('Services', [('services', 'All Services')] + [(s, n) for s, n, _, _ in SERVICES]),
           ('Patients', [(s, n) for s, n in PATIENT_MENU]),
           ('Legal', [('privacy-policy', 'Privacy Policy'), ('terms-and-conditions', 'Terms & Conditions'), ('accessibility', 'Accessibility')])]
    cols = ''.join(f'<div class="side-card"><h3>{g}</h3><ul>' + ''.join(f'<li><a href="{s}.html">{e(n)}</a></li>' for s, n in items) + '</ul></div>' for g, items in grp)
    posts = ''.join(f'<li><a href="blog/{p["slug"]}.html">{e(p["title"])}</a></li>' for p in POSTS)
    body = page_hero(R, 'Sitemap', [('Sitemap', '')]) + f'''<section class="section inner"><div class="container">
<div class="sitemap-grid">{cols}</div>
<div class="side-card" style="margin-top:24px"><h3>Blog Articles</h3><ul class="cols-2">{posts}</ul></div>
</div></section>'''
    page('sitemap', 'Sitemap', body, R, 'sitemap', 'All pages on the Smile Center website.')


def main():
    build_home()
    for s in SVC:
        build_service(s)
    build_services()
    build_doctor()
    build_generic('about', [('About', '')], 'A smile tells a thousand words.', image='assets/images/Smile-Center-4.jpg',
                  extra='<div class="cta-inline reveal"><a href="meet-the-doctor.html" class="btn btn-navy">Meet Dr. White</a><a href="office-tour.html" class="btn btn-ghost">Take the Office Tour</a></div>')
    build_generic('new-patients', [('Patient Info', ''), ('New Patients', '')], 'New patient special: $79 comprehensive exam and x-rays.', image='assets/images/Smile-Center-6.jpg')
    build_generic('financial', [('Patient Info', 'new-patients.html'), ('Financial', '')], 'CareCredit, in-house savings plan and most major insurance.', image='assets/images/Smile-Center-12.jpg')
    build_generic('patient-forms', [('Patient Info', 'new-patients.html'), ('Patient Forms', '')], 'Fill out your forms from the comfort of home.', image='assets/images/Smile-Center-11.jpg')
    build_generic('covid-19', [('Patient Info', 'new-patients.html'), ('COVID-19', '')], 'Our commitment to keeping you safe.')
    build_generic('educational-videos', [('Patient Info', 'new-patients.html'), ('Educational Videos', '')], 'Learn about treatments with our video library.', wide=True)
    build_generic('hiring-info', [('Hiring Info', '')], 'Join the Smile Center team.', wide=True, image='assets/images/Smile-Center-13.jpg')
    for s in ('privacy-policy', 'terms-and-conditions', 'accessibility'):
        build_generic(s)
    gallery_page('office-tour', 'Office Tour', 'Step inside our brand new office in Mobile, AL.',
                 [(f'assets/images/Smile-Center-{n}.jpg', a) for n, a in [(2, 'Our building'), (5, 'Patient lounge'), (10, 'Treatment room'), (6, 'Front desk'), (12, 'Treatment room'), (8, 'Welcome wall'),
                                                                          (14, 'Digital imaging'), (4, 'Lounge seating'), (13, 'Clinical area'), (11, 'Treatment room'), (9, 'Consultation office'), (7, 'Reception'), (1, 'Montlimar Dr entrance'), (3, 'Easy parking')]])
    co = ['community_outreach01.webp', 'IMG_5474.webp', 'community_outreach02.webp', 'IMG_5483.webp', 'community_outreach1.jpg', 'IMG_5498.webp', 'community_outreach2.webp',
          'IMG_5955.webp', 'community_outreach3.jpg', 'IMG_5503.webp', 'community_outreach4.webp', 'IMG_5929.webp', 'community_outreach5.webp', 'IMG_5471.webp',
          'community_outreach6.webp', 'IMG_5479.webp', 'community_outreach7.jpg', 'IMG_20240.webp', 'community_outreach8.webp', 'imagejpeg.webp', 'imagejpeg-1.webp']
    gallery_page('community-outreach', 'Community Outreach', 'Giving back to Mobile, Alabama.',
                 [(f'assets/uploads/photo-gallery/imported_from_media_libray/{f}', 'Smile Center in the community') for f in co],
                 intro='<p class="lead center-text reveal">Dr. White and the Smile Center team proudly contribute to local civic and social groups across Mobile, Alabama — from school visits to toy drives and community events.</p>')
    build_reviews()
    build_media()
    build_contact()
    build_appointments()
    build_blog()
    build_sitemap()
    print('built', sum(len(f) for _, _, f in os.walk(ROOT) if True) and 'ok')


if __name__ == '__main__':
    main()
