"""Static site builder for the Place Performance marketing website.

Generates every page (with shared header/footer, SEO meta, JSON-LD and FAQ
sections), plus sitemap.xml, robots.txt and llms.txt.

Run from anywhere:  python website/_build/build.py
"""
import json
import os
from datetime import date
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)  # website/
BASE = 'https://placeperformance.ai/'
APP_URL = 'https://placeperformance.ai/demo/'
SITE = 'Place Performance'
import sys
sys.path.insert(0, HERE)
from illus import illus  # noqa: E402
TODAY = date.today().isoformat()

# --------------------------------------------------------------------------
# Small HTML helpers
# --------------------------------------------------------------------------

def ticks(items, cls=''):
    return '<ul class="ticks %s">%s</ul>' % (cls, ''.join('<li><b>%s</b> %s</li>' % (b, t) for b, t in items))


def shot(src, alt, extra=''):
    return '<div class="shot-card %s"><img src="{R}assets/screens/%s.jpg" alt="%s" loading="lazy"></div>' % (extra, src, escape(alt))


def photo(src, alt, badge=None):
    b = '<div class="photo-badge"><b>%s</b><span>%s</span></div>' % badge if badge else ''
    return '<div class="photo-card"><img src="{R}assets/photos/%s.jpg" alt="%s" loading="lazy">%s</div>' % (src, escape(alt), b)


def split(left, right, rev=False):
    return '<div class="split %s reveal">%s%s</div>' % ('split-rev' if rev else '', left, right)


def copy(eyebrow, h3, p, extra=''):
    return '<div class="split-copy"><p class="eyebrow">%s</p><h3>%s</h3><p class="muted">%s</p>%s</div>' % (eyebrow, h3, p, extra)


def section(inner, cls='', id_=''):
    return '<section class="sec %s"%s><div class="wrap">%s</div></section>' % (cls, (' id="%s"' % id_) if id_ else '', inner)


def guide(eyebrow, h2, blocks, related, cls=''):
    """Long-form prose with contextual links, plus a related-pages aside. related: (path, title, text)."""
    art = ''.join(('<h3>%s</h3>' % h if h else '') + '<p>%s</p>' % p for h, p in blocks)
    aside = '<aside class="guide-aside"><p class="eyebrow">Related pages</p>' + ''.join(
        '<a href="{R}%s"><b>%s</b><span>%s</span></a>' % r for r in related) + '</aside>'
    return section('<div class="guide reveal"><article class="prose"><p class="eyebrow">%s</p><h2>%s</h2>%s</article>%s</div>' % (eyebrow, h2, art, aside), cls)


def in_practice(scene, h2='How it works on site.', lead='Sensors count people as they move through each space. Counting happens on the device, and the numbers appear in the platform within seconds.'):
    return section(head('In practice', h2, lead) + '<div class="illus-wide reveal">%s</div>' % illus(scene), 'sec-illus')


def head(eyebrow, h2, lead='', light=False):
    return '<div class="sec-head %s"><p class="eyebrow">%s</p><h2>%s</h2>%s</div>' % ('light' if light else '', eyebrow, h2, '<p class="sec-lead">%s</p>' % lead if lead else '')


def cards(items, cols=3):
    """items: (title, text, href or None, icon letter or None)"""
    out = []
    for it in items:
        title, text, href = it[0], it[1], it[2] if len(it) > 2 else None
        inner = '<h4>%s</h4><p>%s</p>%s' % (title, text, '<span class="link-arrow">Learn more</span>' if href else '')
        out.append(('<a class="fcard" href="%s">%s</a>' % (href, inner)) if href else '<div class="fcard">%s</div>' % inner)
    return '<div class="fgrid fgrid-%d reveal">%s</div>' % (cols, ''.join(out))


def photo_cards(items, folder='photos'):
    return '<div class="pgrid reveal">%s</div>' % ''.join(
        '<a class="pcard" href="%s"><img src="{R}assets/%s/%s.jpg" alt="%s" loading="lazy"><div><h4>%s</h4><p>%s</p><span class="link-arrow">Explore</span></div></a>' % (href, folder, img, escape(t), t, d)
        for t, d, img, href in items)


def stats(items):
    return '<div class="stats reveal">%s</div>' % ''.join('<div><b>%s</b><span>%s</span></div>' % s for s in items)


def faq_html(faqs, title='Questions &amp; answers'):
    return section(head('FAQ', title) + '<div class="faq">%s</div>' % ''.join(
        '<details class="qa"%s><summary><h3>%s</h3><i></i></summary><div class="qa-a"><p>%s</p></div></details>' % (' open' if i == 0 else '', q, a)
        for i, (q, a) in enumerate(faqs)), 'sec-faq', 'faq')


def cta_band():
    return '''<section class="cta cta-band">
  <canvas id="gradient2" class="hero-gradient" aria-hidden="true"></canvas>
  <div class="wrap cta-in cta-in-band">
    <div class="cta-copy"><h2>See your places in a new light.</h2><p>Book a 30-minute walkthrough and we'll scope a pilot for one of your sites: sensors, installation, software and insights in one agreement.</p></div>
    <div class="cta-actions"><a class="btn btn-white btn-lg" href="{R}talk-to-us/">Contact us <i class="arr"></i></a><a class="btn btn-outline btn-lg" href="{R}contact/">Book a demo</a></div>
  </div>
</section>'''


def page_hero(eyebrow, h1, lead, visual='', crumbs=None, ctas=True):
    bc = ''
    if crumbs:
        bc = '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span>/</span> '.join(
            ('<a href="%s">%s</a>' % (h, n)) if h else '<span aria-current="page">%s</span>' % n for n, h in crumbs) + '</nav>'
    btns = '<div class="hero-ctas"><a class="btn btn-dark btn-lg" href="{R}contact/">Book a demo <i class="arr"></i></a></div>' if ctas else ''
    return '''<section class="hero page-hero">
  <canvas id="gradient" class="hero-gradient" aria-hidden="true"></canvas>
  <div class="hero-skew"></div>
  <div class="wrap hero-in %s">
    <div class="hero-copy">%s<p class="eyebrow eyebrow-hero">%s</p><h1>%s</h1><p class="lead">%s</p>%s</div>
    %s
  </div>
</section>''' % ('' if visual else 'hero-in-solo', bc, eyebrow, h1, lead, btns, '<div class="page-visual">%s</div>' % visual if visual else '')


SENSOR_VIS = '<div class="sensor-vis" role="img" aria-label="LiDAR sensor counting people in and out across a count line, processed on the device">\n  <svg viewBox="0 0 420 340" preserveAspectRatio="xMidYMid slice" aria-hidden="true">\n    <defs>\n      <radialGradient id="svBlob"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>\n      <linearGradient id="svCone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#635bff" stop-opacity=".45"/><stop offset="1" stop-color="#635bff" stop-opacity=".04"/></linearGradient>\n      <pattern id="svGrid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#1e3a5f" stroke-width="1"/></pattern>\n    </defs>\n    <rect width="420" height="340" fill="#0a2540"/>\n    <rect y="30" width="420" height="310" fill="url(#svGrid)"/>\n    <path d="M210 30 L40 340 L380 340 Z" fill="url(#svCone)"/>\n    <line x1="30" y1="185" x2="390" y2="185" stroke="#f59e0b" stroke-width="2" stroke-dasharray="8 7"/>\n    <text x="34" y="176" fill="#f59e0b" font-size="11" font-weight="600" font-family="Inter,sans-serif">COUNT LINE</text>\n    <g class="sv-p"><circle cx="90" cy="0" r="13" fill="url(#svBlob)"/><circle cx="90" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 40" to="0 300" dur="6s" begin="0s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="150" cy="0" r="13" fill="url(#svBlob)"/><circle cx="150" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 300" to="0 40" dur="7.5s" begin="-3s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="215" cy="0" r="13" fill="url(#svBlob)"/><circle cx="215" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 40" to="0 300" dur="5.5s" begin="-1.5s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="270" cy="0" r="13" fill="url(#svBlob)"/><circle cx="270" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 300" to="0 40" dur="8s" begin="-5s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="330" cy="0" r="13" fill="url(#svBlob)"/><circle cx="330" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 40" to="0 300" dur="6.5s" begin="-2.2s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="120" cy="0" r="13" fill="url(#svBlob)"/><circle cx="120" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 300" to="0 40" dur="9s" begin="-6s" repeatCount="indefinite"/></g><g class="sv-p"><circle cx="300" cy="0" r="13" fill="url(#svBlob)"/><circle cx="300" cy="0" r="5" fill="#a5f3fc"/><animateTransform attributeName="transform" type="translate" from="0 40" to="0 300" dur="7s" begin="-4s" repeatCount="indefinite"/></g>\n    <rect width="420" height="30" fill="#132f4f"/>\n    <rect x="178" y="18" width="64" height="22" rx="8" fill="#e8edf5"/>\n    <circle cx="198" cy="29" r="5" fill="#0a2540"/><circle cx="222" cy="29" r="5" fill="#0a2540"/>\n    <circle cx="198" cy="29" r="2" fill="#22d3ee"/><circle cx="222" cy="29" r="2" fill="#22d3ee"/>\n  </svg>\n  <div class="sv-chip sv-in"><small>In today</small><b class="js-tick" data-base="1284" data-jitter="3">1,284</b></div>\n  <div class="sv-chip sv-out"><small>Out today</small><b class="js-tick" data-base="1197" data-jitter="3">1,197</b></div>\n  <div class="sv-badge"><b>Counted on the device</b><span>LiDAR 3D sensing &middot; no images leave the site</span></div>\n</div>'
SENSOR_VIS = illus('entrance')
PRIVACY_VIS = '<div class="privacy-vis" role="img" aria-label="What the sensor sees is anonymous depth data processed on the device; only counts leave the site">\n  <div class="pv-pane">\n    <p class="pv-label">What the sensor sees</p>\n    <svg viewBox="0 0 400 170" aria-hidden="true">\n      <defs><radialGradient id="pvB"><stop offset="0" stop-color="#22d3ee" stop-opacity=".8"/><stop offset=".55" stop-color="#635bff" stop-opacity=".35"/><stop offset="1" stop-color="#635bff" stop-opacity="0"/></radialGradient>\n      <pattern id="pvG" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#1e3a5f"/></pattern></defs>\n      <rect width="400" height="170" fill="url(#pvG)"/>\n      <g><ellipse cx="80" cy="70" rx="30" ry="26" fill="url(#pvB)"/><ellipse cx="160" cy="112" rx="30" ry="26" fill="url(#pvB)"/><ellipse cx="250" cy="60" rx="30" ry="26" fill="url(#pvB)"/><ellipse cx="320" cy="118" rx="30" ry="26" fill="url(#pvB)"/>\n      <animateTransform attributeName="transform" type="translate" values="0 0;10 4;0 0" dur="6s" repeatCount="indefinite"/></g>\n    </svg>\n    <p class="pv-note">Anonymous 3D depth from LiDAR, processed and discarded on the device</p>\n  </div>\n  <div class="pv-arrow"><span>Only numbers leave the site</span></div>\n  <ul class="pv-data">\n    <li><span>Reading Room</span><b>23 people &middot; 58%</b></li>\n    <li><span>Main entrance</span><b>In 412 &middot; Out 377</b></li>\n    <li><span>Average dwell</span><b>38 min</b></li>\n  </ul>\n  <div class="pv-tags"><span>No images</span><span>No faces</span><span>No identities</span></div>\n</div>'


# --------------------------------------------------------------------------
# Navigation
# --------------------------------------------------------------------------

SEO_TITLES = {'councils': 'People counting for councils', 'universities': 'Space utilisation for universities', 'government': 'Office occupancy for government', 'buildings': 'Occupancy analytics for buildings', 'retail': 'Footfall analytics for retail & precincts', 'parks-and-streets': 'Pedestrian & cyclist counting', 'marketing': 'Footfall and zone analytics for marketing', 'hospitality': 'Footfall and occupancy analytics for hospitality'}

SOLUTIONS = [
    ('councils', 'Councils &amp; civic', 'Libraries, civic centres, events and service desks', 'civic-event'),
    ('universities', 'Universities', 'Space utilisation across campus', 'study-hall'),
    ('government', 'Government', 'Right-size the property portfolio', 'government'),
    ('buildings', 'Buildings &amp; property', 'Run buildings on demand', 'office'),
    ('retail', 'Retail &amp; precincts', 'Turn footfall into performance', 'food-hall'),
    ('parks-and-streets', 'Parks, trails &amp; streets', 'People, cyclists and vehicles outdoors', 'parks'),
    ('marketing', 'Marketing', 'Prove what displays and activations deliver', 'food-hall'),
    ('hospitality', 'Hospitality', 'Staff for the rush and protect the guest experience', 'food-hall'),
]


def _bracket(x1, y1, x2, y2, c='#22d3ee', n=24):
    """Four L-shaped corner marks framing a detected person on a photo overlay."""
    return ('<g fill="none" stroke="%s" stroke-width="4" stroke-linecap="round">'
            '<path d="M%d %d v%d M%d %d h%d"/><path d="M%d %d v%d M%d %d h%d"/>'
            '<path d="M%d %d v%d M%d %d h%d"/><path d="M%d %d v%d M%d %d h%d"/></g>') % (
        c, x1, y1, n, x1, y1, n,  x2, y1, n, x2, y1, -n,
        x1, y2, -n, x1, y2, n,  x2, y2, -n, x2, y2, -n)


def lidar_photo():
    """A real photo (laneway) with a LiDAR field, count line, detection zone and highlighted people overlaid."""
    defs = ('<defs><linearGradient id="lb" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#22d3ee" stop-opacity=".04"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".34"/></linearGradient>'
            '<filter id="lcard" x="-20%" y="-30%" width="140%" height="170%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0a2540" flood-opacity=".35"/></filter></defs>')
    beam = '<polygon points="1200,250 852,548 870,890 560,885 648,545" fill="url(#lb)"><animate attributeName="opacity" values=".65;1;.65" dur="3s" repeatCount="indefinite"/></polygon>'
    zone = '<polygon points="648,545 852,548 870,890 560,885" fill="#22d3ee" fill-opacity=".12" stroke="#22d3ee" stroke-width="3" stroke-dasharray="12 9"/>'
    line = '<line x1="648" y1="545" x2="852" y2="548" stroke="#ffd23f" stroke-width="5"/>'
    brackets = _bracket(648, 498, 756, 892) + _bracket(798, 512, 906, 884) + _bracket(690, 452, 752, 662)
    sensor = ('<line x1="1320" y1="266" x2="1214" y2="250" stroke="#0a2540" stroke-width="6" stroke-linecap="round"/>'
              '<rect x="1150" y="210" width="88" height="48" rx="10" fill="#1f2937" stroke="#3b4656" stroke-width="2"/>'
              '<circle cx="1172" cy="234" r="5" fill="#22d3ee"/><circle cx="1216" cy="234" r="5" fill="#22d3ee"/>'
              '<g transform="translate(1194 300)"><rect x="-54" y="-22" width="108" height="26" rx="7" fill="#1f2937"/><path d="M-6 4h12l-6 7z" fill="#1f2937"/>'
              '<text x="0" y="-4" text-anchor="middle" fill="#fff" font-size="13" font-weight="600">People counter</text></g>')
    pop = '<text x="556" y="516" text-anchor="middle" font-size="26" font-weight="800" fill="#ffd23f">IN +1<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.8;1" dur="3s" repeatCount="indefinite"/></text>'
    badge = ('<g transform="translate(70 70)" filter="url(#lcard)"><rect width="252" height="66" rx="12" fill="#fff"/>'
             '<circle cx="26" cy="26" r="6" fill="#06b6d4"/><text x="44" y="30" font-size="15" fill="#6b7c93">Pedestrians today</text>'
             '<text x="26" y="52" font-size="22" font-weight="700" fill="#0a2540"><tspan class="js-tick" data-base="12408" data-jitter="6">12,408</tspan></text></g>')
    svg = ('<svg viewBox="0 0 1400 934" preserveAspectRatio="xMidYMid slice" aria-hidden="true" font-family="Inter, -apple-system, Segoe UI, sans-serif">'
           + defs + beam + zone + line + brackets + sensor + pop + badge + '</svg>')
    return ('<figure class="lidar-shot"><div class="lidar-shot-frame">'
            '<img src="{R}assets/photos/city.jpg" alt="A busy laneway with a count field and count line overlaid on the walking path" loading="lazy" width="1400" height="934">'
            + svg + '</div><figcaption>The count field and count line shown on a laneway, people are counted as anonymous shapes, with no faces or images.</figcaption></figure>')


def _diag_person(x, fy):
    return f'<g fill="#8e98a5"><circle cx="{x}" cy="{fy-78}" r="12"/><rect x="{x-14}" y="{fy-62}" width="28" height="62" rx="13"/></g>'


def _diag_cyclist(x, fy):
    return (f'<g fill="none" stroke="#8e98a5" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="{x-18}" cy="{fy-11}" r="11"/><circle cx="{x+18}" cy="{fy-11}" r="11"/>'
            f'<path d="M{x-18} {fy-11} L{x-2} {fy-34} L{x+18} {fy-11} M{x-2} {fy-34} L{x+2} {fy-11}"/></g>'
            f'<circle cx="{x+6}" cy="{fy-44}" r="7.5" fill="#8e98a5"/>')


def _diag_car(x, fy):
    return (f'<g fill="#8e98a5"><rect x="{x-36}" y="{fy-24}" width="72" height="20" rx="6"/>'
            f'<path d="M{x-24} {fy-24} Q{x-18} {fy-40} {x-2} {fy-40} L{x+12} {fy-40} Q{x+22} {fy-40} {x+28} {fy-24} Z"/></g>'
            f'<circle cx="{x-20}" cy="{fy-2}" r="8" fill="#5b6672"/><circle cx="{x+20}" cy="{fy-2}" r="8" fill="#5b6672"/>')


def _diag_speed(x, y, text):
    w = int(22 + len(text) * 6.4)
    return (f'<g transform="translate({x} {y})"><rect x="{-w//2}" y="-13" width="{w}" height="22" rx="7" fill="#fff" stroke="#e4e9f0"/>'
            f'<text x="0" y="3" text-anchor="middle" font-size="12" font-weight="600" fill="#06b6d4">{text}</text></g>')


def lidar_diagram():
    cone = '<polygon points="380,62 192,278 568,278" fill="url(#ldc)"/>'
    rays = ('<g stroke="#22d3ee" stroke-width="1.5" stroke-dasharray="4 4" opacity=".75">'
            '<line x1="380" y1="64" x2="272" y2="212"/><line x1="380" y1="64" x2="360" y2="222"/><line x1="380" y1="64" x2="448" y2="206"/></g>')
    people = _diag_person(272, 278) + _diag_person(360, 278) + _diag_person(448, 278)
    return ('<figure class="hw-diagram reveal">'
        '<svg viewBox="0 0 760 320" role="img" aria-label="Diagram of an overhead 3D depth sensor casting infrared light onto people crossing a count line and measuring the distance to each point" font-family="Inter, -apple-system, Segoe UI, sans-serif">'
        '<defs><linearGradient id="ldc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".32"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".04"/></linearGradient></defs>'
        '<rect x="0" y="36" width="760" height="9" fill="#dfe6ee"/>' + cone +
        '<rect x="344" y="45" width="72" height="22" rx="6" fill="#1f2937"/><circle cx="366" cy="56" r="3.5" fill="#22d3ee"/><circle cx="394" cy="56" r="3.5" fill="#22d3ee"/>'
        '<text x="380" y="28" text-anchor="middle" font-size="13" font-weight="600" fill="#0a2540">Overhead sensor</text>' + rays + people +
        '<line x1="44" y1="278" x2="716" y2="278" stroke="#c7d0da" stroke-width="2"/>'
        '<line x1="214" y1="278" x2="548" y2="278" stroke="#ffd23f" stroke-width="4"/>'
        '<text x="566" y="274" font-size="12" fill="#6b7c93">Count line</text>'
        '<text x="470" y="150" font-size="12.5" font-weight="600" fill="#06b6d4">Infrared depth</text>'
        '</svg><figcaption>The sensor times light pulses to measure the distance to every point below, building a live 3D view of each person.</figcaption></figure>')


def radar_diagram():
    fan = '<polygon points="672,112 120,272 660,272" fill="url(#rdf)"/>'
    waves = ('<g fill="none" stroke="#22d3ee" stroke-width="2.4" opacity=".8">'
             '<path d="M648 96 Q628 112 648 128"/><path d="M636 90 Q610 112 636 134"/><path d="M624 84 Q592 112 624 140"/></g>')
    objs = (_diag_person(548, 272) + _diag_speed(548, 168, '4 km/h') +
            _diag_cyclist(356, 272) + _diag_speed(356, 150, '18 km/h') +
            _diag_car(168, 272) + _diag_speed(168, 140, '42 km/h'))
    return ('<figure class="hw-diagram reveal">'
        '<svg viewBox="0 0 760 320" role="img" aria-label="Diagram of a pole-mounted radar sensor detecting a pedestrian, a cyclist and a vehicle at different ranges, each labelled with its speed" font-family="Inter, -apple-system, Segoe UI, sans-serif">'
        '<defs><linearGradient id="rdf" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".28"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".03"/></linearGradient></defs>'
        '<line x1="30" y1="272" x2="730" y2="272" stroke="#c7d0da" stroke-width="2"/>' + fan +
        '<rect x="676" y="118" width="8" height="154" fill="#0a2540"/>'
        '<rect x="652" y="94" width="44" height="30" rx="7" fill="#1f2937"/><circle cx="668" cy="109" r="3.5" fill="#22d3ee"/><circle cx="682" cy="109" r="3.5" fill="#22d3ee"/>'
        '<text x="674" y="84" text-anchor="middle" font-size="13" font-weight="600" fill="#0a2540">Radar sensor</text>' + waves + objs +
        '<text x="300" y="302" text-anchor="middle" font-size="12.5" font-weight="600" fill="#06b6d4">Pedestrian, cyclist and vehicle, told apart by speed</text>'
        '</svg><figcaption>Radio echoes give each object a position and a speed, so the sensor tells people, cyclists and vehicles apart and reads direction.</figcaption></figure>')


def nav(active):
    def a(slug, label):
        on = ' aria-current="page" class="on"' if active == slug else ''
        return '<a href="{R}%s/"%s>%s</a>' % (slug, on, label)
    dd = ''.join('<a href="{R}industries/%s/"><b>%s</b><span>%s</span></a>' % (s, n, d) for s, n, d, _ in SOLUTIONS)
    sol_on = ' on' if active.startswith(('industries', 'places', 'deployments')) else ''
    plat_on = ' on' if active in ('platform', 'real-time', 'ai-forecasting') else ''
    hw_on = ' on' if active == 'hardware' else ''
    return '''<header class="nav" id="nav">
  <div class="wrap nav-in">
    <a class="logo" href="{R}"><span class="logo-mark"><svg viewBox="0 0 44 44" aria-hidden="true"><rect x="4" y="6" width="34" height="6" rx="2" fill="#00d4ff"/><rect x="4" y="16" width="27" height="6" rx="2" fill="#12bfe6"/><rect x="4" y="26" width="20" height="6" rx="2" fill="#2f8fe8"/><rect x="4" y="36" width="12" height="6" rx="2" fill="#4f8dff"/></svg></span>Place Performance</a>
    <nav class="nav-links" aria-label="Main">
      <div class="nav-m-cta"><a class="btn btn-dark btn-lg" href="{R}talk-to-us/">Contact us <i class="arr"></i></a><a class="btn btn-glass btn-lg" href="https://app.placeperformance.ai/login.aspx">Log in</a></div>
      <a href="{R}#delivery">What we deliver</a>
      <div class="nav-dd"><a href="{R}sensors/" class="dd-trigger%s">Hardware</a><div class="dd-panel"><a href="{R}sensors/3d-people-counters/"><b>3D people counters</b><span>Entrances and doorways</span></a><a href="{R}sensors/lidar/"><b>LiDAR</b><span>Indoor counts with no images</span></a><a href="{R}sensors/portable-counting/"><b>Portable counting towers</b><span>Events, trials and remote sites</span></a><a href="{R}sensors/ai-cameras/"><b>AI cameras</b><span>Wide areas, vehicles and video</span></a><a href="{R}sensors/existing-cameras/"><b>Existing cameras</b><span>Add counting to your CCTV</span></a><a href="{R}sensors/radar/"><b>Radar</b><span>Paths, roads and all weather</span></a><a href="{R}sensors/building-sensors/"><b>Building sensors</b><span>Climate, doors, leaks and meters</span></a><a href="{R}sensors/event-lighting/"><b>Event lighting and power</b><span>Battery light towers</span></a><a class="dd-all" href="{R}sensors/">All hardware, side by side</a></div></div>
      <div class="nav-dd"><a href="{R}platform/" class="dd-trigger%s">Platform</a><div class="dd-panel"><a href="{R}platform/"><b>Platform overview</b><span>From the sensor to the decision</span></a><a href="{R}real-time/"><b>Real time</b><span>Live occupancy, floorplans and alerts</span></a><a href="{R}ai-forecasting/"><b>AI &amp; forecasting</b><span>Forecasts, scenarios and the Place Assistant</span></a><a href="{R}contact/"><b>Book a demo</b><span>A 30-minute walkthrough</span></a></div></div>
      <div class="nav-dd"><a href="{R}industries/" class="dd-trigger%s">Industries</a><div class="dd-panel">%s<a class="dd-all" href="{R}industries/">All industries</a><a class="dd-all dd-all-2" href="{R}places/">Browse by type of place</a><a class="dd-all dd-all-2" href="{R}deployments/">See our projects</a></div></div>
      %s
    </nav>
    <div class="nav-cta">
      <a class="nav-login" href="https://app.placeperformance.ai/login.aspx">Log in</a>
      <a class="btn btn-dark" href="{R}talk-to-us/">Contact us <i class="arr"></i></a>
    </div>
    <button class="nav-burger" aria-label="Menu" id="burger"><span></span><span></span></button>
  </div>
</header>''' % (hw_on, plat_on, sol_on, dd, a('plans', 'Plans'))


FOOTER = '''<footer class="foot">
  <div class="wrap foot-in">
    <div>
      <a class="logo" href="{R}"><span class="logo-mark"><svg viewBox="0 0 44 44" aria-hidden="true"><rect x="4" y="6" width="34" height="6" rx="2" fill="#00d4ff"/><rect x="4" y="16" width="27" height="6" rx="2" fill="#12bfe6"/><rect x="4" y="26" width="20" height="6" rx="2" fill="#2f8fe8"/><rect x="4" y="36" width="12" height="6" rx="2" fill="#4f8dff"/></svg></span>Place Performance</a>
      <p class="muted">Sensors, software and AI for places that matter.<br>Hardware, installation, support and platform, delivered by one Australian team.</p>
      <p class="foot-social"><span>See us on</span><a href="https://www.linkedin.com/company/144160579/" target="_blank" rel="noopener" aria-label="Place Performance on LinkedIn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.07 2.07 0 1 1 0-4.14 2.07 2.07 0 0 1 0 4.14zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.8 0 0 .78 0 1.73v20.54C0 23.22.8 24 1.77 24h20.45c.98 0 1.78-.78 1.78-1.73V1.73C24 .78 23.2 0 22.22 0z"/></svg></a><a href="https://www.facebook.com/placeperformanceai/" target="_blank" rel="noopener" aria-label="Place Performance on Facebook"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07c0 6.03 4.39 11.03 10.13 11.93v-8.44H7.08v-3.49h3.05V9.41c0-3.02 1.79-4.69 4.53-4.69 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.49 0-1.96.93-1.96 1.88v2.26h3.32l-.53 3.49h-2.79V24C19.61 23.1 24 18.1 24 12.07z"/></svg></a></p>
    </div>
    <div class="foot-cols">
      <div><b>What we deliver</b><a href="{R}#delivery">How we deliver</a><a href="{R}sensors/">Sensors &amp; cameras</a><a href="{R}platform/">Platform overview</a><a href="{R}real-time/">Real time</a><a href="{R}ai-forecasting/">AI &amp; forecasting</a><a href="{R}plans/">Plans</a></div>
      <div><b>Resources</b><a href="{R}compare/">Compare systems</a><a href="{R}guides/">Guides</a><a href="{R}glossary/">Glossary</a></div>
      <div><b>Industries</b>%s</div>
      <div><b>Places</b><a href="{R}places/campuses/">Campuses</a><a href="{R}places/libraries/">Libraries</a><a href="{R}places/shopping-centres/">Shopping centres</a><a href="{R}places/stadiums-and-venues/">Stadiums &amp; venues</a><a href="{R}places/streets-and-laneways/">Streets &amp; laneways</a><a href="{R}places/parks-and-foreshores/">Parks &amp; foreshores</a><a href="{R}places/office-towers/">Office towers</a><a href="{R}places/government-buildings/">Government buildings</a></div>
      <div><b>Company</b><a href="{R}about/">About us</a><a href="{R}deployments/">Projects</a><a href="{R}contact/">Book a demo</a><a href="{R}quote/">Get a quote</a><a href="{R}talk-to-us/">Contact us</a><a href="{R}privacy-by-design/">Privacy by design</a><a href="{R}faq/">FAQ</a></div>
    </div>
  </div>
  <div class="wrap foot-note">&copy; 2026 Place Performance. Photography from Unsplash.</div>
</footer>''' % ''.join('<a href="{R}industries/%s/">%s</a>' % (s, n.replace(' &amp; civic', '')) for s, n, _, _ in SOLUTIONS)

# --------------------------------------------------------------------------
# Structured data
# --------------------------------------------------------------------------

ORG = {
    '@type': 'Organization', '@id': BASE + '#org', 'name': SITE, 'url': BASE,
    'logo': BASE + 'assets/logo.png',
    'slogan': 'Sensors, software and AI for places that matter.',
    'description': 'End-to-end people counting and place analytics: privacy-safe sensors, installation, real-time analytics, alerts, reporting, forecasting and AI insights for councils, universities, government and property owners.',
    'areaServed': {'@type': 'Country', 'name': 'Australia'},
    'sameAs': ['https://www.linkedin.com/company/144160579/', 'https://www.facebook.com/placeperformanceai/'],
    'parentOrganization': [
        {'@type': 'Organization', 'name': 'Rayven', 'url': 'https://rayven.io/'},
        {'@type': 'Organization', 'name': 'ITESA', 'url': 'https://itesa.com.au/'},
    ],
    'knowsAbout': ['people counting', 'occupancy monitoring', 'space utilisation', 'crowd capacity', 'footfall analytics', 'pedestrian and cyclist counting', 'visitor analytics', 'anonymous people counting', 'LiDAR people counting', 'radar people counting'],
}
PRODUCT = {
    '@type': 'SoftwareApplication', '@id': BASE + '#product', 'name': SITE, 'applicationCategory': 'BusinessApplication',
    'operatingSystem': 'Web', 'url': BASE, 'publisher': {'@id': BASE + '#org'},
    'description': 'Real-time occupancy, visitor counting, live floorplans, alerts, automated reporting, forecasting, scenario planning and an AI assistant for physical places.',
    'featureList': ['Live occupancy and visitor counting', 'Interactive floorplans with live room occupancy', 'Heat maps and visitor flow', 'Threshold alerts by email, SMS and Teams', 'Scheduled and executive reporting', 'Visitation forecasting', 'What-if scenario planning', 'AI assistant for plain-English questions', 'Multi-site portfolio benchmarking', 'Device health monitoring'],
}


def jsonld(page, url):
    graph = [ORG]
    if page['slug'] == '':
        graph += [{'@type': 'WebSite', '@id': BASE + '#site', 'url': BASE, 'name': SITE, 'publisher': {'@id': BASE + '#org'}}, PRODUCT]
    graph.append({'@type': 'WebPage', '@id': url, 'url': url, 'name': page['title'], 'description': page['desc'], 'isPartOf': {'@id': BASE + '#site'}, 'about': {'@id': BASE + '#product'}})
    if page.get('crumbs'):
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n.replace('&amp;', '&'), 'item': BASE + p} for i, (n, p) in enumerate(page['crumbs'])]})
    if page.get('service'):
        graph.append({'@type': 'Service', 'name': page['service'], 'serviceType': page['service'], 'provider': {'@id': BASE + '#org'}, 'areaServed': 'AU', 'audience': {'@type': 'Audience', 'audienceType': page.get('audience', '')}, 'description': page['desc'], 'url': url})
    if page.get('faqs'):
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in page['faqs']]})
    if page.get('schema'):
        extra = page['schema']
        graph.extend(extra if isinstance(extra, list) else [extra])
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)


def strip(s):
    import re
    from html import unescape
    return unescape(re.sub(r'<[^>]+>', '', s))


# --------------------------------------------------------------------------
# Page content
# --------------------------------------------------------------------------
PAGES = []


def page(slug, title, desc, body, faqs=None, crumbs=None, service=None, audience=None, nav_key=None, schema=None):
    PAGES.append(dict(slug=slug, title=title, desc=desc, body=body, faqs=faqs or [], crumbs=crumbs, service=service, audience=audience, nav_key=nav_key if nav_key is not None else slug, schema=schema))


# ---------------- Home ----------------
HOME_FAQS = [
    ('What is Place Performance?', 'Place Performance is an end-to-end people counting and place analytics service. It combines privacy-safe sensors, professional installation, a real-time analytics platform and AI insights so any organisation that runs buildings, venues or public spaces can see how their places are used and plan with evidence.'),
    ('What does Place Performance measure?', 'It measures visitor counts, entries and exits, live occupancy against capacity, peak periods, dwell time, repeat visitation, movement between zones and, outdoors, pedestrians, cyclists and vehicles. Metrics roll up from a single room to a whole portfolio of sites.'),
    ('Is the hardware included?', 'Yes. The sensors, whether LiDAR and radar or AI cameras, are selected for each environment, then designed, supplied, installed, commissioned and supported by Place Performance in Australia, so you deal with one partner from sensor to insight.'),
    ('Does it identify people?', 'Not with our LiDAR and radar sensors: they capture no images at all and only anonymous numbers leave the site. AI cameras are the second option, and you choose their features, from counting-only with faces and bodies masked to video, face detection and demographics. Place Performance never uses facial recognition. See <a href="{R}privacy-by-design/">Privacy by design</a>.'),
    ('Who is it for?', 'It is built for local councils, universities and TAFEs, state and federal government agencies, commercial property owners, shopping centres and precinct managers, and anyone responsible for libraries, civic centres, venues, parks, trails or streets.'),
    ('How quickly can we get started?', 'Most organisations start with a pilot at one site. After a site survey and sensor plan, a pilot is typically live in weeks rather than months, and you can add sites and capability levels as you grow.'),
]
FIELD = [
    ('trail-counter.jpg', 'Trail counter', 'Bushland reserve', 'deployments/trails-and-reserves/'),
    ('university-perth.jpg', 'University campus', 'Perth, WA', 'industries/universities/'),
    ('sports-bar.jpg', 'Sports bar', 'Richmond, Melbourne', 'deployments/sports-bars-and-pubs/'),
    ('waterfront-sydney.jpg', 'Waterfront venue', 'Sydney', 'deployments/waterfront-and-event-venues/'),
    ('wine-bar-sydney.jpg', 'Wine bar', 'Sydney', 'industries/hospitality/'),
    ('library-enfield.jpg', 'Public library', 'Enfield, SA', 'deployments/public-libraries/'),
    ('popup-melbourne.jpg', 'Retail pop-up', 'Melbourne CBD', 'deployments/retail-pop-ups/'),
    ('expo-brisbane.jpg', 'Careers expo', 'Brisbane', 'deployments/expos-and-trade-shows/'),
    ('store-counting-wa.jpg', 'In-store counting', 'Midlands, WA', 'industries/retail/'),
    ('cbd-foyer-sydney.jpg', 'CBD building foyer', 'Sydney', 'deployments/cbd-and-commercial-buildings/'),
    ('library-sa.jpg', 'Public library', 'Semaphore, SA', 'deployments/public-libraries/'),
    ('street-festival.jpg', 'Town street festival', 'Regional Australia', 'deployments/street-festivals-and-town-centres/'),
]


def field_cards(items, cls=''):
    return ('<div class="field-grid reveal %s">' % cls) + ''.join(
        '<a class="field-card" href="{R}%s"><img src="{R}assets/field/%s" alt="Place Performance people counting: %s, %s" loading="lazy"><span class="field-cap"><b>%s</b><small>%s</small></span></a>' % (h, f, t, c, t, c)
        for f, t, c, h in items) + '</div>'


home_body = open(os.path.join(HERE, 'home.html'), encoding='utf-8').read().replace('{SENSOR_VIS}', SENSOR_VIS)
home_body = home_body.replace('{FIELD_STRIP}', field_cards(FIELD[:6], 'field-grid-3'))
home_body = home_body.replace('{HERO_ILLUS}', illus('library').replace('id="il-', 'id="ilh-').replace('#il-', '#ilh-').replace('viewBox="0 0 720 500"', 'viewBox="40 40 650 430"').replace('<figcaption>Libraries: visits at the door and live occupancy in every zone.</figcaption>', ''))
for _k in ('library', 'campus', 'shopping', 'venue', 'street', 'park', 'office', 'service'):
    home_body = home_body.replace('{ILLUS_%s}' % _k.upper(), illus(_k))
page('', 'People counting systems, installed and supported | Place Performance',
     'End-to-end people counting for councils, universities, government and property: site survey, sensors, installation, commissioning, platform and support from one Australian team.',
     home_body, HOME_FAQS, nav_key='home')

# ---------------- Deployments (real-world gallery) ----------------
deployments_body = (
    page_hero('In the field', 'Real sensors in real Australian places',
              'A look at Place Performance sensors installed and running on the ground: from bushland trails and parks to libraries, venues, pop-ups and major events across Australia.',
              '', [('Home', '{R}'), ('In the field', None)]) +
    section(field_cards(FIELD)) +
    section(head('What these show', 'Hardware we survey, install and support ourselves.') +
            '<div class="prose"><p>Every site is different. Our Australian team assesses each environment, then selects and installs the right sensing for it: overhead counters at entrances and indoor zones, weatherproof units on poles for trails and open spaces, and temporary deployments for pop-ups and events. See <a href="{R}sensors/">the sensors we use</a> and <a href="{R}compare/">how we compare</a>.</p></div>', 'sec-tint')
)
DEPLOY_FAQS = [
    ('Where does Place Performance operate?', 'Place Performance deploys and supports sensors across Australia, in metropolitan and regional locations, indoors and outdoors.'),
    ('Can you count people at events and temporary sites?', 'Yes. We run temporary and single-event deployments as well as permanent installs, including pop-ups, expos and festivals, using battery, solar and mobile-data sensors where there is no fixed power or network.'),
    ('Can sensors be installed outdoors?', 'Yes. Weatherproof sensors are mounted on poles and structures to count people, cyclists and vehicles along trails, streets and open spaces, in all weather.'),
]
page('deployments', 'Real deployments across Australia | Place Performance',
     'Real-world people counting deployments by Place Performance across Australia: sensors installed and running in libraries, venues, parks, trails, pop-ups and major events.',
     deployments_body, DEPLOY_FAQS, [('Home', ''), ('In the field', 'deployments/')])


# ---------------- Deployment landing pages (value per venue type) ----------------
def _impact_card(title, bullets):
    return '<div class="fcard"><h4>%s</h4><ul>%s</ul></div>' % (title, ''.join('<li>%s</li>' % b for b in bullets))


def _stat_row(stats):
    return ('<div class="statrow reveal">' + ''.join(
        '<div class="stat"><b>%s</b><span>%s</span><em>%s</em></div>' % (n, l, s) for n, l, s in stats) + '</div>') if stats else ''


def deployment_page(d):
    photo = '<div class="shot-card"><img src="{R}assets/field/%s" alt="%s"></div>' % (d['photo'], d['alt'])
    body = (
        page_hero(d['label'], d['h1'], d['lead'], photo,
                  [('Home', '{R}'), ('In the field', '{R}deployments/'), (d['label'], None)]) +
        section(head('The challenge', d['ctx_head']) + '<div class="prose reveal">%s</div>' % d['context']) +
        section(head('What you can measure', 'The data you get from day one.') + cards(d['data']), 'sec-tint') +
        section(head('Ways to use it', d['uc_sub']) + cards(d['use_cases'])) +
        section(head('Business impact', 'Make more money, save money and improve experiences.') +
                '<div class="fgrid fgrid-3 impact-grid reveal">' +
                _impact_card('Make more money', d['money']) +
                _impact_card('Save money', d['save']) +
                _impact_card('Improve experiences', d['experience']) +
                '</div>', 'sec-tint') +
        section(head('Related', 'Where this fits.') + '<div class="prose reveal"><p>%s</p></div>' % d['related'])
    )
    page('deployments/' + d['slug'], d['title'], d['desc'], body, d['faqs'],
         [('Home', ''), ('In the field', 'deployments/'), (strip(d['label']), 'deployments/' + d['slug'] + '/')],
         service=d['service'], audience=d['label'], nav_key='deployments')


DEPLOYMENTS = [
    {'slug': 'trails-and-reserves', 'photo': 'trail-counter.jpg', 'label': 'Trails &amp; reserves',
     'alt': 'A weatherproof people counter on a pole at a bushland trailhead',
     'h1': 'People counting for trails, parks and reserves',
     'lead': 'Weatherproof counters measure how many people and cyclists use your trails and open spaces, even where there is no power or network, so you can plan, fund and maintain them with evidence.',
     'ctx_head': 'Open space is funded on guesswork.',
     'context': '<p>Trail and open-space managers fund, maintain and justify large networks of paths and reserves with almost no hard data on how many people use them, when, or how. Visitation is invisible, seasonal and spread across unstaffed sites, so budgets, grant bids and maintenance rest on one-off surveys or gut feel.</p><p>Continuous, anonymous counting turns an intangible public good into evidence you can take to a funding body, a councillor or a works schedule.</p>',
     'stats': [('$6.30', 'returned for every $1 spent on national-park visitor management', 'University of Queensland'), ('$23', 'added to the regional economy for every $1 a visitor spends in a park', 'SA Government study')],
     'data': [('Visitor counts', 'People and cyclists entering each trail or reserve, by hour, day and season.'),
              ('Direction &amp; flow', 'Which way people travel, and loop versus out-and-back behaviour.'),
              ('Mode split', 'Pedestrians, cyclists and scooters counted separately where it matters.'),
              ('Peak periods', 'Busiest times, days, weekends and holiday periods.'),
              ('Year-on-year trend', 'Growth or decline over months and years, and against weather.'),
              ('Event uplift', 'The lift from a new track, dog park or programmed activity.'),
              ('Site comparison', 'How each trail, entrance or reserve performs against the others.'),
              ('Visitor-economy estimate', 'Counts turned into regional-spend figures for funding cases.')],
     'uc_sub': 'How councils and land managers put the data to work.',
     'use_cases': [('Win capital funding', 'Attach visitation evidence to grant and capital-works bids. Funders increasingly expect data, and councils report extra funding followed once usage was proven.'),
                   ('Target maintenance', 'Schedule mowing, surfacing, bin servicing and inspections by real load and high-wear segments, not a blanket calendar.'),
                   ('Size shared paths', 'Use the pedestrian-versus-cyclist split, direction and speed to reduce conflict and justify cycleway investment.'),
                   ('Protect sensitive areas', 'Detect over-use of fragile natural areas and support carrying-capacity decisions.'),
                   ('Prove the case cheaply', 'Run a temporary or mobile count to inform a specific business case before committing to permanent sensors.'),
                   ('Report to the community', 'Show councillors and ratepayers how the open-space budget is used, year on year.')],
     'money': ['Win state and federal capital-works and infrastructure grants with data-backed bids.',
               'Support concession, lease and event decisions with real demand evidence.',
               'Build visitor-economy and tourism cases from counts and spend estimates.',
               'Prioritise the capital pipeline toward the places people actually use.'],
     'save': ['Target maintenance, surfacing and servicing to real load, not fixed cycles.',
              'Right-size ranger and staff presence to the busy periods.',
              'Use temporary counts to acquire data cheaply before buying permanent sensors.',
              'Avoid over-building facilities where demand does not support them.'],
     'experience': ['Ease crowding and improve safety at popular trailheads.',
                    'Put toilets, parking and signage where people actually go.',
                    'Reduce pedestrian and cyclist conflict on shared paths.',
                    'Show the community the value and use of its open spaces.'],
     'related': 'This is part of how we help <a href="{R}industries/parks-and-streets/">parks, trails and streets</a> and <a href="{R}industries/councils/">councils</a>. See <a href="{R}sensors/">the sensors we use outdoors</a>.',
     'faqs': [('Can you count people on trails without power or internet?', 'Yes. Outdoor counters run on battery, solar and mobile data, so they work on remote trails and reserves with no fixed power or network.'),
              ('How accurate are outdoor counts?', 'Raw sensor counts can undercount, especially in groups, so accuracy comes from calibrating against manual counts and applying a correction factor per site. We are transparent about this rather than quoting a single headline figure.'),
              ('Do the counters tell pedestrians and cyclists apart?', 'Yes. Multi-modal sensors separate pedestrians, cyclists and scooters, with direction and speed, so shared paths and access roads are measured accurately.'),
              ('Will the data actually help us win grants?', 'It is used as supporting evidence in capital and infrastructure bids, which funders increasingly expect. It does not guarantee a grant, but it materially strengthens the case.'),
              ('Is the counting anonymous?', 'Yes. People are counted as anonymous shapes and movement. No images or personal information are captured.')],
     'title': 'People counting for trails, parks and reserves | Place Performance',
     'desc': 'People counting for trails, parks and reserves: anonymous visitor and cyclist counts, mode split, peaks and trends from solar and battery counters, to win funding, target maintenance and plan open space.',
     'service': 'People counting for trails, parks and reserves'},

    {'slug': 'sports-bars-and-pubs', 'photo': 'sports-bar.jpg', 'label': 'Sports bars &amp; pubs',
     'alt': 'An overhead people counter at the entrance of a sports bar',
     'h1': 'People counting for sports bars and pubs',
     'lead': 'Know exactly how many people come through, when they arrive and how long they stay, so you can staff for the rush, stay within capacity and turn more visits into sales.',
     'ctx_head': 'Profit turns on a handful of busy windows.',
     'context': '<p>Licensed venues live and die on a few high-volume windows, Friday and Saturday nights, match days and big fixtures, where demand swings hour to hour. Labour is the largest controllable cost, so matching staff to real door traffic is the single biggest lever on profit, while licensed capacity makes live headcount a legal number too.</p><p>Most venues still roster off gut feel and last year&rsquo;s takings, losing covers to understaffing and wages to overstaffing. Measuring the door fixes both.</p>',
     'stats': [('25&ndash;35%', 'of hospitality revenue goes on labour, the biggest controllable cost', 'Industry benchmarks'), ('+11%', 'rise in pub and bar spend during the UK Summer of Sport 2024', 'Access Group / card data')],
     'data': [('Live occupancy', 'How many people are in the venue right now, against your capacity.'),
              ('Entries by hour', 'Patrons in and out, by hour, day and trading period.'),
              ('Dwell time', 'How long patrons stay, by area such as bar, dining and gaming.'),
              ('Peak &amp; game-day spikes', 'Busiest hours and nights, and the lift from fixtures and events.'),
              ('Walk-in capture rate', 'For street-facing venues, how many passers-by actually come in.'),
              ('Occupancy vs capacity', 'Time spent near the licensed limit, for compliance and safety.'),
              ('Conversion', 'Covers or transactions against footfall, where POS is connected.'),
              ('Promotion uplift', 'Footfall before, during and after a promo, not just sales.')],
     'uc_sub': 'How venue managers and licensees use the data.',
     'use_cases': [('Roster to the demand curve', 'Match bar and floor staff to the real hourly peaks instead of a flat weekend template, and add door cover only in the proven peak window.'),
                   ('Stay within licensed capacity', 'Track live headcount against your limit, with alerts before you need to go one-in-one-out, and keep a defensible record for licensing.'),
                   ('Plan for the big fixtures', 'Use footfall by fixture type to pre-plan staff, stock and door policy for known demand spikes.'),
                   ('Measure a promotion', 'Compare footfall before, during and after a match-day promo or happy hour to judge whether it actually pulled traffic.'),
                   ('Find under-served dayparts', 'Compare door counts to POS covers by hour to spot high-traffic, low-conversion periods that need more staff or faster service.'),
                   ('Benchmark multiple venues', 'Use one consistent footfall measure across pubs to compare trading strength and spot the under-performing door.')],
     'money': ['Capture peak demand by putting staff where the traffic is, instead of losing covers to the queue.',
               'Measure the uplift from game days, promotions and functions, and repeat what works.',
               'Find high-traffic, low-conversion dayparts and fix service to lift spend per visitor.',
               'Set trading hours and door policy on real footfall, and prove venue value to sponsors.'],
     'save': ['Roster to actual covers by hour and day, cutting both over and understaffing.',
              'Match kitchen prep and stock to expected demand.',
              'Run lighting, heating and cooling to occupancy.',
              'Avoid penalty-rate and scheduling waste on genuinely quiet shifts.'],
     'experience': ['Cut queues at the door and the bar on busy nights.',
                    'Hold the venue within its licensed capacity for safety and compliance.',
                    'Protect service quality in the windows that matter most.',
                    'Keep regulars coming back with a smoother peak-time experience.'],
     'related': 'This is part of how we help <a href="{R}industries/hospitality/">hospitality venues</a>. See <a href="{R}sensors/">the sensors we use</a> and <a href="{R}privacy-by-design/">how counting stays anonymous</a>.',
     'faqs': [('Can it monitor capacity for licensing and safety?', 'Yes. Live occupancy is tracked against your licensed or safe capacity, with alerts as you approach the limit and a history you can show licensing authorities.'),
              ('Does it use cameras that identify patrons?', 'No. Counting is anonymous and processed on the device, so no images or personal information leave the venue.'),
              ('How accurate is it on a packed Saturday?', 'Good sensors hold high accuracy through crowds, but we validate against your own door data in the first weeks so you trust the number before you roster to it.'),
              ('Can it combine with our POS?', 'Where point-of-sale data is available, visits are combined with sales to show conversion and sales per visitor by hour.'),
              ('What drives the payback?', 'Mostly labour matched to demand, since labour is 25 to 35 percent of revenue, plus captured peak and game-day sales. Build the case on your own before-and-after rosters and takings.')],
     'title': 'People counting for sports bars and pubs | Place Performance',
     'desc': 'People counting for sports bars and pubs: live occupancy, covers by hour, dwell, walk-in capture and event uplift, so you staff for the rush, stay within capacity and grow sales.',
     'service': 'People counting for sports bars and pubs'},

    {'slug': 'waterfront-and-event-venues', 'photo': 'waterfront-sydney.jpg', 'label': 'Waterfront &amp; event venues',
     'alt': 'A ceiling-mounted people counter at an open waterfront venue',
     'h1': 'People counting for waterfront and event venues',
     'lead': 'Measure attendance, flow and dwell across indoor and outdoor areas, so you can run events safely, size functions to demand and show partners what your space delivers.',
     'ctx_head': 'Several venues under one roof.',
     'context': '<p>A multi-space waterfront venue is really several businesses at once, a public bar, a restaurant, an outdoor deck and bookable function rooms, each with its own rhythm. The bar can peak while the deck is dead; a function fills one room while the main floor empties. Weather and events make footfall lumpy and hard to forecast.</p><p>A single door total hides what managers need: where the people are, right now, by zone. Measuring flow per space is what lets you staff each area to its own curve and keep every zone within capacity.</p>',
     'stats': [('24&ndash;58%', 'HVAC energy saved with occupancy-based control', 'Peer-reviewed study'), ('95%+', 'counting accuracy achieved at a 50,000+ attendee venue', 'Independent deployment')],
     'data': [('Live occupancy per zone', 'People in the bar, dining, deck and each function room right now.'),
              ('Zone share', 'Each area&rsquo;s share of total venue visitors.'),
              ('Cross-zone flow', 'How guests move between entry, deck, bar and function spaces.'),
              ('Dwell time', 'Pass-through versus destination, by area.'),
              ('Function-room use', 'Visits per room and idle hours, booked versus actual.'),
              ('Event uplift', 'Attendance and engagement for each function or event.'),
              ('Capacity alerts', 'Warnings before a zone reaches its safe or licensed limit.'),
              ('Conversion by outlet', 'Footfall against POS covers, per bar or restaurant.')],
     'uc_sub': 'How venue and events teams use the data.',
     'use_cases': [('Staff each zone to its curve', 'Give the bar, deck and dining their own hourly rosters so staff follow the traffic between areas, not a single blanket plan.'),
                   ('Prove function space pays', 'See visits per room by hour to decide whether to keep, combine, re-let or re-price it, and show attendance against the number booked.'),
                   ('Route guests to high-margin areas', 'Use flow and dwell to check whether guests find and reach the rooftop bar or deck, and fix the path if they do not.'),
                   ('Hold each space within capacity', 'Track live occupancy per zone against its own safe limit, with alerts, so a crowded deck is managed before it is a problem.'),
                   ('Value an event', 'Compare footfall and cross-zone movement before, during and after an event against baseline to prove what it drove.'),
                   ('Compare venues', 'Use common zone definitions to benchmark bar, dining and event performance across sites and copy what works.')],
     'money': ['Size functions, events and staffing to real demand, and sell space on evidence.',
               'See which food, beverage and function zones perform, and price and promote them accordingly.',
               'Lift high-margin areas by routing guests to the deck and rooftop bar.',
               'Give sponsors and partners proof of the attendance and engagement they paid for.'],
     'save': ['Staff and clean each zone to its own pattern across indoor and outdoor areas.',
              'Run HVAC, lighting and services to occupancy, not a fixed schedule.',
              'Size kitchen prep and stock to forecast demand per outlet.',
              'Plan layout and infrastructure to how the space is actually used.'],
     'experience': ['Keep crowds safe with live per-zone capacity and alerts.',
                    'Reduce queues and balance indoor and outdoor space.',
                    'Fix bottlenecks and wait points across a sprawling site.',
                    'Open the right space at the right time for a better guest experience.'],
     'related': 'This is part of how we help <a href="{R}industries/hospitality/">hospitality</a> and <a href="{R}places/stadiums-and-venues/">stadiums and venues</a>. See <a href="{R}sensors/">the sensors we use</a>.',
     'faqs': [('Can you count across lots of separate indoor and outdoor spaces?', 'Yes. Sensors are chosen per area and zones are defined in software, so entrances, indoor rooms and open decks are all measured and combined into one live picture.'),
              ('Can it hold each space within its own capacity?', 'Yes. Live per-zone occupancy is tracked against each space&rsquo;s safe or licensed limit, with alerts as the limit approaches.'),
              ('Can we prove a function or event paid off?', 'Yes. Attendance against the number booked, dwell, cross-zone flow and, with POS, spend per visitor, all compared to baseline.'),
              ('Is guest data private?', 'Yes. Guests are counted anonymously, with no images or personal information captured.'),
              ('How accurate is it for big crowds?', 'High accuracy is achievable at large scale, and we validate against your own records early so the numbers are trusted before you act on them.')],
     'title': 'People counting for waterfront and event venues | Place Performance',
     'desc': 'People counting for waterfront and event venues: live attendance, zone flow, dwell and capacity alerts across indoor and outdoor areas, to run events safely and size functions to demand.',
     'service': 'People counting for waterfront and event venues'},

    {'slug': 'retail-pop-ups', 'photo': 'popup-melbourne.jpg', 'label': 'Retail pop-ups &amp; activations',
     'alt': 'A retail pop-up activation on a city street',
     'h1': 'People counting for retail pop-ups and activations',
     'lead': 'Prove the reach of a short run. Measure how many people pass, stop and come in, how long they stay and where attention goes, so you can justify the spend and compare sites.',
     'ctx_head': 'Short runs are hard to prove.',
     'context': '<p>A pop-up or activation exists to generate reach, trial and brand lift, but its temporary nature makes ROI hard to prove: there is no permanent sales baseline, and much of the value is awareness rather than immediate sales. Measurement is the single biggest barrier to experiential spend.</p><p>An objective footfall count is the denominator everything else is built on, cost per visitor, capture rate, conversion and cost per impression. That number is what justifies the next budget and proves the site was worth it.</p>',
     'stats': [('46%', 'of B2B marketers calculate the ROI of their experiential activity', 'Content Marketing Institute'), ('27%', 'have never measured experiential impact at all', 'Content Marketing Institute')],
     'data': [('Footfall', 'Entries and exits, hourly and daily, across the run.'),
              ('Capture rate', 'Passers-by versus those who actually come in.'),
              ('Dwell time', 'How long visitors stay inside.'),
              ('Zone attention', 'Which displays and features draw and hold people.'),
              ('Daily performance', 'How each day of a short activation performs.'),
              ('Occupancy', 'Live headcount for comfort and capacity in a small space.'),
              ('Data-capture rate', 'Visitors who scan, sign up or opt in.'),
              ('Site comparison', 'The same activation compared across locations and cities.')],
     'uc_sub': 'How brands, agencies and landlords use the data.',
     'use_cases': [('Prove reach', 'Report total visitors and passers-by exposed, the impressions number that justifies the activation to finance and wins the next budget.'),
                   ('Separate weak site from weak creative', 'Use capture rate to tell whether few people passed, or many passed and few came in, so you change the location or the creative, not both.'),
                   ('Compare sites on a tour', 'Rank locations on a roadshow by footfall and capture rate to decide where to repeat and where to drop.'),
                   ('Price temporary space', 'As a landlord or space provider, use gangway traffic and capture rate to set and defend licence or rent for pop-up locations.'),
                   ('Test a permanent site', 'Use real foot traffic from a pop-up as evidence before committing to a permanent lease.'),
                   ('Staff the short lease', 'Match ambassadors and sampling staff to the hourly curve so a two or three day run is not over or under-staffed.')],
     'money': ['Prove reach and engagement to the brand, sponsors and the business.',
               'Unlock the next budget, since measurement is the top barrier to experiential spend.',
               'Compute cost per visitor and per impression to compare against paid media.',
               'As a landlord, price and defend temporary space on real traffic.'],
     'save': ['Staff a short lease to the hours that matter, not dead periods.',
              'Kill weak locations with capture-rate data before signing the next lease.',
              'Put the hero feature where dwell and attention say traffic concentrates.',
              'Focus setup and stock where they pay off.'],
     'experience': ['Manage queues and capacity in a small footprint.',
                    'Open a second sampling point before the line deters people.',
                    'Lay out the space and hero products where people look.',
                    'Keep a small space from feeling overcrowded.'],
     'related': 'This is part of how we help <a href="{R}industries/marketing/">marketing teams</a> and <a href="{R}places/exhibitions/">exhibitions and pop-ups</a>. See <a href="{R}sensors/">the sensors we use</a>.',
     'faqs': [('How quickly can a pop-up be set up to count?', 'Counters for temporary sites install quickly and can run on battery and mobile data, so a short activation is measured from day one with no cabling.'),
              ('We have no fixed power. Is there a battery option?', 'Yes. Battery-powered counters need no power at the counting point and are ready shortly after install.'),
              ('Can you measure passers-by, not just entries?', 'Yes, where the sensor&rsquo;s field of view covers the gangway as well as the entrance. That gives a capture rate, the share of passers-by who come in. Entrance geometry matters, so we plan it with you.'),
              ('Can we link it to sign-ups and sales?', 'Yes. Footfall can be tied to opt-ins, QR scans and, where available, sales, so you show the activation drove buyers, not just lookers.'),
              ('Is it anonymous?', 'Yes. Visitors are counted anonymously, with no images or personal information captured.')],
     'title': 'People counting for retail pop-ups and activations | Place Performance',
     'desc': 'People counting for retail pop-ups and brand activations: footfall, capture rate, dwell and zone attention across a short run, to prove reach, justify spend and compare sites.',
     'service': 'People counting for retail pop-ups and activations'},

    {'slug': 'expos-and-trade-shows', 'photo': 'expo-brisbane.jpg', 'label': 'Expos &amp; trade shows',
     'alt': 'The entrance to a major exhibition and careers expo',
     'h1': 'People counting for expos and trade shows',
     'lead': 'Measure attendance, entry flow and where crowds go, so you can report to exhibitors and sponsors with confidence, manage the floor and plan a better event.',
     'ctx_head': 'Attendance is what you sell.',
     'context': '<p>Organisers sell floor space and sponsorships on the promise of qualified visitor traffic, so they must report credible attendance to exhibitors, sponsors and auditors. Yet raw door counts are inflated by staff and re-entries and reconciled by hand after the show.</p><p>Sensor-based footfall, by entrance, hour, hall and zone, with staff and re-entries stripped out, turns attendance into a defensible, auditable number that prices space, wins rebookings and justifies the exhibit budget.</p>',
     'stats': [('81%', 'of trade-show attendees have buying authority', 'CEIR'), ('67%', 'are completely new prospects to exhibitors', 'CEIR')],
     'data': [('Total attendance', 'Visitors through each entrance, by hour and day.'),
              ('Unique vs total', 'Re-entries separated from unique attendees for a defensible figure.'),
              ('Live hall occupancy', 'Entries minus exits against the safety-plan capacity.'),
              ('Feature-zone footfall', 'Traffic at stages, demo areas and sponsor activations.'),
              ('Exhibitor capture rate', 'Aisle passers-by versus people who step onto a stand.'),
              ('Dwell', 'How long visitors spend in each zone.'),
              ('Flow between halls', 'The visitor journey across the floor.'),
              ('Queue pressure', 'Waits at registration, cloakroom and catering.')],
     'uc_sub': 'How organisers and exhibitors use the data.',
     'use_cases': [('Report defensible attendance', 'Publish total attendance by entrance and hour, with staff and re-entries stripped out, for exhibitor and sponsor reports and audit evidence.'),
                   ('Price the floor plan', 'Use gangway traffic and capture rate to tier stand pricing and sell premium, high-traffic locations at a premium.'),
                   ('Win exhibitor rebookings', 'Hand each exhibitor a per-stand traffic and dwell report at close. Cold zones are revenue to recover next edition.'),
                   ('Price sponsorships', 'Set feature-zone, demo-theatre and sponsor packages on measured dwell and traffic, not guesswork.'),
                   ('Redesign the layout', 'Use flow between halls and zone heatmaps to lift cold aisles for the next edition.'),
                   ('Manage capacity and queues', 'Track live hall occupancy against the safety plan, and open registration lanes before lines reach the door.')],
     'money': ['Price floor space and defend the rate card with gangway traffic and capture rate.',
               'Price sponsorships and feature zones on measured dwell and traffic.',
               'Win rebookings by giving exhibitors proof their stand worked.',
               'Turn defensible attendance into a sellable asset for every pitch.'],
     'save': ['Staff registration, stewards, scanners and cleaning to real hourly curves.',
              'Schedule catering and energy to real occupancy.',
              'Lift dead aisles so sold space actually performs.',
              'Right-size security and services to crowd levels.'],
     'experience': ['Manage entry flow and reduce queues at the gates.',
                    'Keep crowds safe with live capacity across halls.',
                    'Improve wayfinding and program timing with real movement data.',
                    'Give exhibitors a fairer, better-performing floor.'],
     'related': 'This is part of how we help <a href="{R}places/exhibitions/">exhibitions and events</a> and <a href="{R}industries/marketing/">marketing teams</a>. See <a href="{R}sensors/">the sensors we use</a>.',
     'faqs': [('Can you count multiple entrances at once?', 'Yes. Every entrance is counted and combined, so you get total attendance and flow across the whole venue in real time.'),
              ('Can it exclude our staff and separate re-entries?', 'Yes. Staff can be filtered out and re-entries separated from unique attendees, so published attendance is not inflated and stays defensible.'),
              ('Can we show exhibitors capture rate, not just a door number?', 'Yes. Sensors positioned to see both the aisle and the stand entrance give passers-by versus stand entries, which separates a weak location from a weak stand.'),
              ('Can it be installed just for the event?', 'Yes. Temporary deployments are set up for the show and removed afterwards, with live dashboards for organisers throughout.'),
              ('Is it anonymous?', 'Yes. Visitors are counted anonymously. It pairs with, but is separate from, badge or registration data, which is personal and needs consent.')],
     'title': 'People counting for expos and trade shows | Place Performance',
     'desc': 'People counting for expos and trade shows: total attendance by entrance and hour, feature-zone footfall, dwell and flow, to report to exhibitors and sponsors and manage the floor.',
     'service': 'People counting for expos and trade shows'},

    {'slug': 'public-libraries', 'photo': 'library-sa.jpg', 'label': 'Public libraries',
     'alt': 'A heritage public library building',
     'h1': 'People counting for public libraries',
     'lead': 'Measure visits at the door and live occupancy in every zone, so you can prove the value of the library, plan hours and services, and help patrons find space.',
     'ctx_head': 'Loved, but hard to prove.',
     'context': '<p>Public libraries compete for funding against services with harder numbers, yet their core value, community access, learning and dwell, is easy to feel and hard to prove. Door totals understate real use: they show traffic in and out, but not where people settle or which spaces earn their floor area.</p><p>As budgets tighten and branches face hours cuts, defensible, zone-level occupancy evidence is what converts &ldquo;the library is loved&rdquo; into a fundable business case.</p>',
     'stats': [('2&times;', 'the running cost returned by NSW public libraries (the State Library ~4&times;)', 'SGS Economics'), ('4.3:1', 'benefit-to-cost ratio for Victorian public libraries', 'SGS Economics')],
     'data': [('Door visits', 'People in and out, by hour, day and week.'),
              ('Zone occupancy', 'Live occupancy in reading rooms, children&rsquo;s areas, study and computers.'),
              ('Dwell time', 'How long patrons stay, by area.'),
              ('Seat utilisation', 'Study and desk space occupied versus available.'),
              ('Room use', 'Meeting and community rooms, booked versus actually used.'),
              ('Program attendance', 'Numbers at events, story time and activities, tied to a space and time.'),
              ('Peak vs average', 'Busiest times and congestion, for capacity and rosters.'),
              ('Branch comparison', 'Visits per operating hour and per square metre across branches.')],
     'uc_sub': 'How library and council teams use the data.',
     'use_cases': [('Set hours to real demand', 'Justify extending, holding or trimming hours per branch using measured demand by hour and day. Evening and weekend peaks are often invisible to budget-setters.'),
                   ('Defend branches with evidence', 'Build funding and grant cases with visitation trends and per-branch performance, and defend branches at risk of consolidation with data, not sentiment.'),
                   ('Reallocate fairly', 'Compare branches on visits per operating hour and per square metre so a small branch is not unfairly judged against a central library.'),
                   ('Repurpose dead space', 'Identify under-used zones and turn them into study seats, meeting rooms or program space.'),
                   ('Prove which programs work', 'Tie program attendance to room occupancy to show which programs draw people and should be funded and scaled.'),
                   ('Replace unreliable counts', 'Swap labour-intensive manual tallies and in-out-only door counters for verifiable, auditable figures for funding submissions.')],
     'money': ['Strengthen funding and grant submissions with the visitation and usage data the economic models rely on.',
               'Defend at-risk branches with per-branch performance evidence.',
               'Support charging or booking for community and meeting rooms on proven demand.',
               'Prioritise investment toward the branches and spaces people actually use.'],
     'save': ['Shift or trim hours in genuinely low-use windows while protecting peaks.',
              'Repurpose under-used zones instead of leasing or building more space.',
              'Roster and clean to real use, not fixed schedules.',
              'Size refurbishments and furniture to observed peak occupancy, not assumed headcounts.'],
     'experience': ['Help patrons find a free study seat, especially at peak times.',
                    'Manage congestion in children&rsquo;s and study areas.',
                    'Size children&rsquo;s, study and program spaces to real demand.',
                    'Inform quiet-versus-collaborative zoning from where people actually dwell.'],
     'related': 'This is part of how we help <a href="{R}industries/councils/">councils and civic</a> and <a href="{R}places/libraries/">libraries</a>. See <a href="{R}privacy-by-design/">how counting stays anonymous</a>.',
     'faqs': [('Is counting in a public library anonymous?', 'Yes. People are counted as anonymous shapes and movement, processed on the device. No images or personal information are captured, which matters for a public space and for procurement.'),
              ('How is this better than our door counter or manual tallies?', 'Door counters give in-and-out totals only, and manual counts are labour-intensive and understate use. Zone occupancy adds dwell, peak versus average and room-level data, and is verifiable for funding submissions.'),
              ('Can we compare branches fairly?', 'Yes. Figures are normalised to visits per operating hour and per square metre, so a small branch is not judged unfairly against a central library.'),
              ('Can we tie program attendance to funding?', 'Yes. Occupancy in a room at an event time gives attendance evidence per program, so you can prove and scale what works.'),
              ('Can you measure occupancy in specific zones?', 'Yes. Separate counts for reading rooms, children&rsquo;s areas and study spaces give live occupancy per zone, not just a door total.')],
     'title': 'People counting for public libraries | Place Performance',
     'desc': 'People counting for public libraries: door visits, live zone occupancy, dwell and program attendance, to prove value, secure funding, plan hours and help patrons find space.',
     'service': 'People counting for public libraries'},

    {'slug': 'cbd-and-commercial-buildings', 'photo': 'cbd-foyer-sydney.jpg', 'label': 'CBD &amp; commercial buildings',
     'alt': 'The foyer of a CBD commercial building',
     'h1': 'People counting for CBD and commercial buildings',
     'lead': 'Measure how your building is really used, from the lobby to each floor, so you can run it on demand, give tenants evidence and prove the value of every space.',
     'ctx_head': 'Paying for space you may not use.',
     'context': '<p>Real estate is most organisations&rsquo; second or third largest operating expense, yet hybrid work has broken the old assumption that heads equal desks. Office utilisation sits well below pre-pandemic levels, and leases lock in cost for years.</p><p>Measuring real occupancy, floor by floor and hour by hour, is the difference between paying for empty space and right-sizing a portfolio. It turns &ldquo;the office feels quiet on Fridays&rdquo; into the data that drives lease, consolidation, HVAC and cleaning decisions.</p>',
     'stats': [('56%', 'average office utilisation in 2026, below the pre-pandemic 61%', 'JLL, 2026'), ('~18%', 'building energy cut by HVAC occupancy sensors', 'PNNL')],
     'data': [('Lobby footfall', 'People entering and leaving the building, by hour and day.'),
              ('Floor &amp; tenancy occupancy', 'Live and historical occupancy per floor and tenant.'),
              ('Desk utilisation', 'Workstations occupied versus available.'),
              ('Meeting-room use', 'Booked versus actually occupied, to surface ghost meetings.'),
              ('Visitor flow', 'Movement between lobbies, lifts and amenities.'),
              ('Amenity use', 'Cafe, breakout, wellness, parking and end-of-trip spaces.'),
              ('Hybrid attendance', 'Day-of-week curves and anchor-day peaks.'),
              ('Portfolio benchmarking', 'Utilisation compared across buildings and markets.')],
     'uc_sub': 'How property and workplace teams use the data.',
     'use_cases': [('Right-size the portfolio', 'Consolidate or sublease under-used floors and model space needs ahead of lease events, the biggest cost lever of all.'),
                   ('Clean on demand', 'Service busy zones more and quiet zones less, instead of cleaning every floor on a fixed schedule.'),
                   ('Cut energy', 'Feed real occupancy into HVAC and lighting so empty floors are not conditioned.'),
                   ('Fix ghost meetings', 'See which booked rooms are actually used, and decide how many rooms of which size you truly need.'),
                   ('Set desk ratios', 'Set desk-sharing ratios and seat counts to measured attendance, and validate return-to-office policy.'),
                   ('Support leasing', 'Give landlords footfall and amenity-demand evidence for rent reviews, and tenants data to value their space.')],
     'money': ['Give tenants data to value their space, and support leasing and rent reviews.',
               'Free and sublease under-used floors for rental income.',
               'Monetise amenity, retail and event space by proving the footfall it gets.',
               'Prove the return on lobby and amenity upgrades with before-and-after data.'],
     'save': ['Consolidate and right-size space, the largest cost lever, on real utilisation.',
              'Clean on demand instead of to a fixed schedule.',
              'Drive HVAC and lighting from occupancy to cut building energy.',
              'Fix ghost meetings so you build and lease only the rooms you need.'],
     'experience': ['Reduce lift and lobby congestion at peak times.',
                    'Help people find a desk and avoid wasted trips to a full office.',
                    'Size amenities and services to real peak demand.',
                    'Improve the tenant and employee experience.'],
     'related': 'This is part of how we help <a href="{R}industries/buildings/">buildings and property</a> and <a href="{R}places/office-towers/">office towers</a>. See <a href="{R}real-time/">live occupancy and floorplans</a>.',
     'faqs': [('Is it anonymous? Can tenants or staff object on privacy grounds?', 'No cameras identify anyone and no personal information is collected. Counting is presence and movement only, which matters for works councils, tenants and multi-tenant buildings.'),
              ('Does it integrate with our building management system?', 'Yes. Occupancy feeds push to the building management system so ventilation, lighting and temperature follow real occupancy, which is where the energy savings come from.'),
              ('In a multi-tenant building, can each tenant see only their floors?', 'Yes. Access is partitioned, so the landlord sees the whole building and each tenant sees only their own tenancy.'),
              ('Can it tell occupied from merely booked for meeting rooms?', 'Yes. Sensing actual presence versus the calendar booking is exactly what surfaces ghost meetings and tells you how many rooms you truly need.'),
              ('Does it measure zones, not just whole floors?', 'Yes. Zone and neighbourhood occupancy drives cleaning, layout and experience decisions, well beyond a single floor total.')],
     'title': 'People counting for CBD and commercial buildings | Place Performance',
     'desc': 'People counting for CBD and commercial buildings: lobby footfall, floor and zone occupancy, visitor flow and amenity use, to run buildings on demand and give tenants evidence.',
     'service': 'People counting for CBD and commercial buildings'},

    {'slug': 'street-festivals-and-town-centres', 'photo': 'street-festival.jpg', 'label': 'Street festivals &amp; town centres',
     'alt': 'A busy street festival filling a town centre',
     'h1': 'People counting for street festivals and town centres',
     'lead': 'Measure crowd numbers and movement along the strip, so you can report attendance to funders and sponsors, run the event safely and build the case for your town centre.',
     'ctx_head': 'Prove the return, keep crowds safe.',
     'context': '<p>Event organisers, business districts and place managers are under constant pressure to prove that festivals, street closures and activations deliver real return, to councils, sponsors and levy-paying businesses. At the same time they must keep dense temporary crowds safe.</p><p>Without objective footfall and crowd data they rely on ticket sales, gut feel or expensive one-off surveys. Continuous counting turns &ldquo;it felt busy&rdquo; into attendance, dwell, spend correlation and crowd-density evidence.</p>',
     'stats': [('+20&ndash;35%', 'footfall rise on streets with improved pedestrian environments', 'Living Streets'), ('2009', 'the year City of Melbourne began publishing open pedestrian-count data', 'City of Melbourne')],
     'data': [('Total footfall', 'Attendance along the strip and through key points, by hour.'),
              ('Peak times', 'When the crowd builds and where it concentrates.'),
              ('Crowd density', 'People per square metre, for safety and flow.'),
              ('Movement &amp; flow', 'Direction, speed and how people move through the precinct.'),
              ('Dwell time', 'How long visitors stay, a proxy for spend.'),
              ('Before and after', 'Event days compared with a normal baseline, and control streets.'),
              ('Repeat &amp; multi-day', 'Visitors who return across event days.'),
              ('Year on year', 'Growth or decline against previous editions.')],
     'uc_sub': 'How event and place teams use the data.',
     'use_cases': [('Prove the economic case', 'Combine attendance, dwell and repeat visits with a before-and-after baseline and card-spend data, the standard method funders and sponsors want.'),
                   ('Report to levy payers', 'Give business-district members footfall as the core measure of vitality, and evidence that events and initiatives work.'),
                   ('Price sponsorship', 'Give sponsors audited attendance and exposure numbers to set and defend sponsorship pricing.'),
                   ('Keep crowds safe', 'Monitor crowd density in people per square metre with alert thresholds, so control teams act before a crush develops.'),
                   ('Show closures do not harm trade', 'Measure footfall through a pedestrianisation or street closure to reassure businesses and residents.'),
                   ('Resource to real peaks', 'Staff, clean and resource security and transport to actual crowd levels, not worst-case assumptions.')],
     'money': ['Price and defend sponsorship on audited attendance and exposure.',
               'Justify the events budget and build the business case for the town centre.',
               'Support local traders and grant applications with evidence of visitation.',
               'Evidence that a pedestrianised, busier street lifts trade.'],
     'save': ['Resource staffing, security, cleansing and transport to real peaks.',
              'Replace expensive one-off surveys with continuous data.',
              'Avoid over or under-provisioning stalls, toilets, parking and shuttles.',
              'Plan infrastructure and stages to where people actually go.'],
     'experience': ['Keep crowds safe with live density and capacity awareness.',
                    'Manage pinch points and congestion, and improve the layout.',
                    'Program and place attractions where they have the most impact.',
                    'Protect the experience with aggregate counting that respects privacy.'],
     'related': 'This is part of how we help <a href="{R}industries/parks-and-streets/">parks, trails and streets</a>, <a href="{R}industries/councils/">councils</a> and <a href="{R}places/streets-and-laneways/">streets and laneways</a>. See <a href="{R}sensors/">the sensors we use</a>.',
     'faqs': [('Can you count large outdoor crowds?', 'Yes. Wide-area sensors count crowds across open streets and plazas, and run on battery, solar and mobile data where there is no fixed power.'),
              ('Can it keep crowds safe in real time?', 'Yes. Crowd density in people per square metre, with alert thresholds, lets control teams act before conditions become unsafe.'),
              ('Is footfall on its own enough?', 'It is the core measure, but the strongest cases pair it with dwell time, spend data and a comparison against a control street, so you show real impact, not just more people.'),
              ('Can it be set up just for the festival?', 'Yes. Temporary deployments are installed for the event and removed afterwards, with live dashboards during the day.'),
              ('Is this a privacy risk in a public space?', 'No. Aggregate, non-identifying counting avoids most privacy concerns, which is a key reason it is preferred for public events.')],
     'title': 'People counting for street festivals and town centres | Place Performance',
     'desc': 'People counting for street festivals and town centres: crowd counts, peaks, movement and year-on-year comparison, to report attendance, run events safely and back your town centre.',
     'service': 'People counting for street festivals and town centres'},
]
for _d in DEPLOYMENTS:
    deployment_page(_d)

# ---------------- Platform ----------------
platform_body = (
    page_hero('Platform', 'One platform from the sensor to the decision.',
              'Place Performance brings together proven sensing hardware, local installation and support, and an analytics and AI platform. You get trustworthy numbers from day one and the intelligence to act on them.',
              shot('place-site', 'Place Performance site dashboard with live occupancy, floor stack and satellite map'),
              [('Home', '{R}'), ('Platform', None)]) +
    section(head('How it works', 'Four layers, delivered as one service.') + '''
    <div class="pipeline reveal">
      <div class="pipe-step"><div class="pipe-ico"><svg viewBox="0 0 24 24"><path d="M4 7h11l3-3v16l-3-3H4z"/><circle cx="9" cy="12" r="2.5"/></svg></div><h3>1. Sensors</h3><p>LiDAR counters at entrances, in spaces and across open areas, plus radar and AI cameras for cyclists, vehicles and wide outdoor areas.</p></div>
      <div class="pipe-flow"><span></span><span></span><span></span></div>
      <div class="pipe-step"><div class="pipe-ico"><svg viewBox="0 0 24 24"><rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/></svg></div><h3>2. Edge processing</h3><p>Counting happens on the device. Sensors send only anonymous counts; AI cameras send counts, alerts and, if you choose, video.</p></div>
      <div class="pipe-flow"><span></span><span></span><span></span></div>
      <div class="pipe-step"><div class="pipe-ico"><svg viewBox="0 0 24 24"><path d="M7 18a5 5 0 1 1 1-9.9A6 6 0 0 1 19.5 10 4 4 0 0 1 18 18z"/></svg></div><h3>3. Analytics platform</h3><p>Live occupancy, floorplans, trends, benchmarking, alerts and reports across every site, space and zone.</p></div>
      <div class="pipe-flow"><span></span><span></span><span></span></div>
      <div class="pipe-step"><div class="pipe-ico"><svg viewBox="0 0 24 24"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/></svg></div><h3>4. AI insight</h3><p>Forecasts, scenario planning, ranked recommendations and a Place Assistant you can ask in plain English.</p></div>
    </div>''') +
    section(head('The sensor', 'How the counting actually works.',
                 'Most of our sensors use LiDAR, pulses of light that map the space in 3D, to detect people by their shape and movement rather than their faces. Mounted overhead at an entrance, or positioned to cover an open area or a crowd, each one counts precisely without ever identifying anyone.') + '<div class="illus-wide reveal">' + illus('crowd') + '</div>' + cards([
        ('LiDAR 3D sensing', 'LiDAR maps the space in 3D with light, not a camera, so people are counted by shape and movement, never by their faces. One unit can cover an entrance, a wide walkway or an open area.', None),
        ('Counting on the device', 'A processor inside each unit turns the LiDAR data into counts on the spot. Only anonymous numbers ever leave it, the sensor captures depth, not images.', '{R}privacy-by-design/'),
        ('Accurate in any light', 'Up to 99.8% counting accuracy, held steady through busy crowds and in any lighting, LiDAR works just as well in the dark as in daylight.', None),
        ('Groups and direction understood', 'On-device processing counts people in and out, separates groups and filters out repeat passes, so the numbers reflect genuine visits.', None),
        ('One cable to fit', 'A single network cable carries both power and data, so a unit goes in quickly and cleanly with little disruption to the space.', None),
        ('Built to keep running', 'A sealed, weather-resistant housing rated for years of continuous, unattended operation, indoors or outdoors.', None),
    ]) + '<p style="margin-top:28px;text-align:center"><a class="link-arrow" href="{R}sensors/">The full range of sensors we use, from LiDAR and radar to AI cameras</a></p>', 'sec-tint') +
    section(head('On site', 'What the sensor sees on the ground.',
                 'The sensor projects a 3D field over the space and a count line across it. Anyone crossing is counted as an anonymous shape, no faces, no images.') + '<div class="reveal">' + lidar_photo() + '</div>') +
    section(split(SENSOR_VIS,
                  copy('Hardware included', 'We start with your question, not with a device.',
                       'Every place is different. Before anything is installed, our team assesses the environment, movement patterns, coverage, connectivity, power and privacy needs, then selects the technology that fits.',
                       '<ol class="steps-list"><li><b>Assess.</b> What do you need to understand, and where? Entrances, floors, rooms, paths, roads or open spaces.</li><li><b>Select.</b> LiDAR counters for entrances, open areas and crowds, radar for paths and roads, and AI cameras for wide outdoor areas and vehicle types.</li><li><b>Install and commission.</b> Designed, supplied, installed and calibrated by our Australian team, permanent or temporary.</li><li><b>Support.</b> Every device reports a heartbeat. Local experts keep the system accurate and expand it as your needs change.</li></ol>'))) +
    section(head('One service', 'Proven hardware, local expertise and an intelligent platform, delivered together.') + '''
    <div class="pillar-grid reveal">
      <div class="partner"><span class="partner-role">Proven hardware</span><h4>Sensors and AI cameras</h4><p>Commercial-grade LiDAR counters, plus radar and AI cameras for cyclists, vehicles and wide outdoor spaces, all counting on the device. Sensors collect no personal data, and on cameras you choose the features.</p><a class="link-arrow" href="{R}privacy-by-design/">How privacy works</a></div>
      <div class="partner"><span class="partner-role">Local expertise</span><h4>Australian team</h4><p>We survey, design, install, calibrate and support every deployment, from the first site visit to ongoing maintenance and expansion.</p><a class="link-arrow" href="{R}platform/">How we deliver</a></div>
      <div class="partner"><span class="partner-role">Intelligent platform</span><h4>Place Performance</h4><p>Real-time dashboards, live floorplans, alerts, reporting, forecasting and AI insights across every site, space and zone.</p><a class="link-arrow" href="{R}real-time/">See it in real time</a></div>
    </div>''', 'sec-tint') +
    section(head('Capabilities', 'Everything you need to measure, understand and act.') + cards([
        ('Live occupancy', 'People present now against capacity, refreshed every few seconds.', '{R}real-time/'),
        ('Live floorplans', 'Upload a plan, draw your rooms and watch them fill in real time.', '{R}real-time/'),
        ('Heat maps &amp; flow', 'Where people gather in a zone and how they move between spaces.', None),
        ('Alerts', 'Thresholds on occupancy, queues, sensor health and anomalies, with escalation.', '{R}real-time/'),
        ('Reporting', 'Scheduled reports and board-ready executive packs, delivered automatically.', None),
        ('Forecasting', 'Predicted visitation and occupancy with confidence ranges.', '{R}ai-forecasting/'),
        ('Scenario planning', 'Test opening hours, capacity, staffing and layout before you commit.', '{R}ai-forecasting/'),
        ('Place Assistant', 'Ask questions in plain English and get answers from your live data.', '{R}ai-forecasting/'),
        ('Portfolio benchmarking', 'Rank sites, flag outliers and compare against peers.', None),
        ('Integrations', 'Point of sale, Wi-Fi, building management, GIS, parking and ticketing.', None),
        ('Device health', 'Every sensor on your plans with live status and uptime history.', None),
        ('Security &amp; access', 'Roles, site-level permissions, single sign-on and an audit log.', '{R}privacy-by-design/'),
    ])) +
    section('<div class="tour reveal"><div class="tour-copy"><span class="tour-num">Reporting</span><h3>Reports that run themselves</h3><p>Weekly visitation summaries, monthly capacity reports and device health, scheduled to the right inboxes. Board-ready executive packs are generated each quarter.</p></div>' + shot('report', 'Weekly visitation summary report') + '</div>'
            '<div class="tour tour-rev reveal"><div class="tour-copy"><span class="tour-num">Device health</span><h3>Data you can trust</h3><p>See every sensor on your floorplans with its live status. When a device goes quiet you are alerted, and the support team is already on it.</p></div>' + shot('device', 'Device record showing a LiDAR counter located on the floorplan') + '</div>', 'sec-tint')
)
PLATFORM_FAQS = [
    ('What hardware does Place Performance use?', 'Place Performance uses commercial-grade LiDAR people counters for entrance, area and crowd counting, radar for outdoor paths and roads, and AI cameras for wide outdoor areas and vehicle types, plus specialist sensors where needed. Our team selects the right technology for each environment after assessing it.'),
    ('Who installs and supports the sensors?', 'Place Performance designs, supplies, installs, commissions and supports the complete measurement system in Australia, from the initial site survey through to ongoing maintenance and expansion.'),
    ('Does it work outdoors?', 'Yes. Deployments can be indoor or outdoor, permanent or temporary, covering buildings, venues, parks, trails, streets and public spaces, including pedestrian, cyclist and vehicle counting.'),
    ('What systems does it integrate with?', 'It connects to point-of-sale, Wi-Fi analytics, building management systems, GIS, parking and ticketing platforms. Integrations are configured for you, and you control settings such as sync frequency and which data feeds reports.'),
    ('Can I see data for a single room as well as a whole portfolio?', 'Yes. Data is organised as portfolio, site, space and zone, so you can drill from all your locations to one building, one floor and a single room, with every metric rolling up automatically.'),
    ('How accurate is the data?', 'Accuracy depends on the sensor and environment, which is why each location is assessed and each device is calibrated during commissioning. Device health monitoring flags drift or outages so data quality stays high.'),
]
page('platform', 'Platform: sensors, analytics & AI | Place Performance',
     'How Place Performance works: LiDAR, radar and AI camera sensing, installation and support by our Australian team, edge processing, real-time analytics and AI, as one service.',
     platform_body, PLATFORM_FAQS, [('Home', ''), ('Platform', 'platform/')])

# ---------------- Real time ----------------
realtime_body = (
    page_hero('Real time', 'See every room, floor and site as it happens.',
              'Occupancy refreshes every few seconds on interactive floorplans. Drill from your whole portfolio to a single room, and get told the moment something needs attention.',
              shot('floorplan', 'Live floorplan showing occupancy per room with an occupancy gauge'),
              [('Home', '{R}'), ('Real time', None)]) +
    '''<section class="sec sec-dark"><div class="dark-glow"></div><div class="wrap">''' + head('Live across your portfolio', 'Every site, live, on one map.', 'Each site is coloured by its busiest zone, so one overcrowded room flags the whole site. Click into any location to see it at street level.', True) + '''
      <div class="live-grid">
        <div class="live-map reveal" id="live-map">
          <div class="map-head"><span class="dot-live"></span> Live across your portfolio <span class="map-count"><b class="js-tick" data-base="3063" data-jitter="40">3,063</b> people now</span></div>
          <svg class="au" viewBox="0 0 1000 880" aria-label="Map of Australia with live site locations"></svg>
          <div class="map-pins" id="map-pins"></div><div class="map-feed" id="map-feed"></div>
        </div>
        <div class="live-side">''' + shot('home', 'Home dashboard with live occupancy by site on a satellite map') + '''
          <div class="feature-mini reveal"><div><b>Traffic-light status</b><span>Green fine, amber and orange busy, red over capacity.</span></div><div><b>Site &rarr; space &rarr; zone</b><span>One click from portfolio to a single room.</span></div><div><b>Satellite zoom</b><span>Fly into any site at street level.</span></div></div>
        </div>
      </div></div></section>''' +
    section(split(shot('heatmap', 'Heat map of a zone replayed through the day'), copy('Inside each space', 'Heat maps and visitor flow.', 'See where people concentrate within a room and replay the day hour by hour. Visitor flow traces the most common paths between entrances and zones, so you can fix pinch points and place services where people go.'))) +
    in_practice('venue', 'Crowd capacity, live.', 'Counters at every gate measure arrivals as they happen, zone occupancy is compared with each limit, and the right team is alerted before an area fills.') +
    section('<div class="alert-band alert-band-light reveal"><div class="alert-copy"><p class="eyebrow">Alerts &amp; notifications</p><h3>Know before the queue forms or the room overflows.</h3><p>Set thresholds on occupancy, wait times, sensor health or anything unusual. The right people are notified by email, SMS, Teams or in-app, with escalation if nobody responds.</p><div class="toast-stack" id="toast-stack"></div></div>' + shot('alerts', 'Alerts feed and alert rules', 'tilt') + '</div>', 'sec-tint') +
    section(head('What you can monitor', 'Real-time signals that matter.') + cards([
        ('Occupancy vs capacity', 'Live counts against fire, venue or comfort limits for every zone.'),
        ('Queues &amp; wait times', 'Service-point queue length and wait, against your service targets.'),
        ('Entries &amp; exits', 'Inflow and outflow by entrance, hour by hour.'),
        ('Sensor health', 'Heartbeat, uptime and data-quality checks for every device.'),
        ('Anomalies', 'Unusually quiet or busy periods compared with what is expected.'),
        ('Integrations', 'Sync status of POS, Wi-Fi, BMS and other connected systems.'),
    ]))
)
REALTIME_FAQS = [
    ('How often does occupancy data update?', 'Live occupancy refreshes every few seconds on dashboards and floorplans, and sensors typically report counts every minute. Historical views aggregate the same data by hour, day, week, month and year.'),
    ('What alerts can I set up?', 'You can alert on occupancy above a percentage of capacity, queue wait times, entry and exit imbalances, sensor heartbeat loss, integration sync failures and unusual activity compared with what is expected, each with its own duration, scope and severity.'),
    ('How are notifications delivered?', 'Notifications can be sent by email, SMS, Microsoft Teams or in-app, to individuals or teams, with optional escalation to another person if an alert is not acknowledged in time.'),
    ('Can I see live occupancy on a floorplan?', 'Yes. You upload a floorplan for each floor, draw each room or zone as a shape, and every zone then shows its live headcount and is coloured by how full it is.'),
    ('What happens if a sensor goes offline?', 'Each device sends a regular heartbeat. If it stops, an alert is raised, the device is flagged on your floorplan and device list, and the support team is notified so it can be fixed quickly.'),
    ('Can I monitor crowd capacity at events?', 'Yes. Temporary counting can be deployed for events to track attendance, entry flow and live crowd numbers against venue limits, with alerts before limits are reached.'),
]
page('real-time', 'Real-time occupancy monitoring & alerts | Place Performance',
     'Live occupancy every few seconds, interactive floorplans, heat maps, visitor flow and alerts by email, SMS and Teams for every site and room.',
     realtime_body, REALTIME_FAQS, [('Home', ''), ('Real time', 'real-time/')], service='Real-time occupancy monitoring')

# ---------------- AI & forecasting ----------------
ai_body = (
    page_hero('AI, predictions &amp; planning', "Don't just see what happened. Know what's next.",
              'Place Performance learns the rhythm of every place to forecast demand, flag risks and recommend actions, then lets you test changes before you make them.',
              '''<div class="hv ai-hero" aria-label="Example Place Assistant conversation">
      <div class="hv-card ai-chat">
        <div class="ai-chat-top"><span class="ai-spark">&#10022;</span><b>Place Assistant</b><span class="hv-live"><span class="dot-live"></span>Live data</span></div>
        <div class="ai-chat-body">
          <p class="ai-chat-q">Will the Children's Area hit capacity this Saturday?</p>
          <div class="ai-chat-a">
            <p><b>Likely, yes.</b> Saturday is forecast to peak at <b class="t-red">96% at 11am</b>, driven by the school holiday story time. It stays above 85% from 10:30 to 12:30.</p>
            <div class="ai-fc"><div class="ai-fc-bars"><i style="height:22%" class="g"><em>22%</em></i><i style="height:48%" class="g"><em>48%</em></i><i style="height:78%" class="a"><em>78%</em></i><i style="height:96%" class="r"><em>96%</em></i><i style="height:90%" class="r"><em>90%</em></i><i style="height:70%" class="a"><em>70%</em></i><i style="height:52%" class="g"><em>52%</em></i><i style="height:30%" class="g"><em>30%</em></i></div><div class="ai-fc-x"><span>9am</span><span>11am</span><span>1pm</span><span>4pm</span></div></div>
            <p class="ai-rec"><b>Recommendation:</b> open the Activity Room as overflow from 10:30 and roster one extra staff member. <span>Confidence 84%</span></p>
          </div>
        </div>
        <div class="ai-chat-in">Ask anything about your places&hellip;<span>&#8593;</span></div>
      </div>
    </div>''',
              [('Home', '{R}'), ('AI &amp; forecasting', None)]) +
    section('''<div class="ai-grid">
      <div class="ai-card ai-card-wide reveal"><div class="ai-text"><h3>Ask your buildings anything</h3><p>The Place Assistant answers questions in plain English using your live data, links straight to the places it mentions, and knows which screen you are looking at.</p>
        <div class="chat-demo" id="chat-demo"><div class="chat-q">Which zones are closest to capacity?</div><div class="chat-a"><span class="typing"><i></i><i></i><i></i></span></div></div></div>''' + shot('assistant', 'Place Assistant panel open beside a floor dashboard') + '''</div>
      <div class="ai-card reveal"><h3>Forecasting</h3><p>Predicted visitation and occupancy for the weeks ahead, per site, with confidence ranges that widen further out.</p>''' + shot('forecast', 'Visitation forecast with confidence band', 'flat') + '''</div>
      <div class="ai-card reveal"><h3>Scenario planning</h3><p>Change opening hours, capacity, staffing or layout and see the projected impact on visits, peak occupancy, queues and cost per visit.</p>''' + shot('scenario', 'What-if scenario modelling with sliders and projection chart', 'flat') + '''</div>
      <div class="ai-card ai-card-wide reveal insight-card"><div class="ai-text"><h3>AI insights, every morning</h3><p>Plain-language recommendations ranked by impact, each with the evidence behind it and a confidence score.</p></div>
        <div class="insights"><div class="insight"><span class="tag tag-green">Opportunity</span><b>Extend Saturday trading by 1 hour</b><small>+1,350 visits a week &middot; 86% confidence</small></div><div class="insight"><span class="tag tag-red">Risk</span><b>Children's Area regularly over capacity</b><small>9 breaches in 14 weeks &middot; 92% confidence</small></div><div class="insight"><span class="tag tag-amber">Efficiency</span><b>Level 12 under 30% used Mon and Fri</b><small>&asymp; $41k a year &middot; 81% confidence</small></div></div></div>
    </div>''') +
    section(head('Use the data for planning', 'From operations to capital decisions.') + cards([
        ('Staffing &amp; rosters', 'Match staff to forecast demand and peak periods.'),
        ('Opening hours', 'Model the impact of earlier, later or extended trading.'),
        ('Capital works', 'Forecast demand before committing to new space, then measure the result.'),
        ('Investment analysis', 'Before-and-after views show whether a refit or intervention paid off.'),
        ('Benchmarking', 'Compare sites with each other and with anonymised peer cohorts.'),
        ('Board reporting', 'Executive packs summarise performance, forecasts and recommendations.'),
    ]), 'sec-tint')
)
AI_FAQS = [
    ('How does visitation forecasting work?', 'Forecasts are built from each place\'s own history, including time of day, day of week and seasonal patterns, to predict visitation and occupancy for the weeks ahead. Each forecast includes a confidence range that widens further into the future.'),
    ('What can I ask the Place Assistant?', 'You can ask questions such as which rooms are over capacity, when a site is busiest, which sensors are offline, how this week compares with last, or what to focus on. Answers use your live data and link directly to the places they mention.'),
    ('Which AI model powers the Place Assistant?', 'The Place Assistant uses Claude, a large language model from Anthropic, given a snapshot of the data your role is allowed to see at the time you ask. Contact us for details of data handling for your organisation.'),
    ('What is scenario planning?', 'Scenario planning lets you change assumptions such as opening hours, capacity, staffing or layout and immediately see the projected effect on visits, peak occupancy, queue times and cost per visit, then save and compare scenarios side by side.'),
    ('How are AI insights generated?', 'Each morning the platform analyses trends, peaks, capacity breaches and comparisons across your sites and writes plain-language recommendations ranked by impact, each with the supporting evidence and a confidence score.'),
    ('Can it help justify capital investment?', 'Yes. Forecasts support the business case before you build, and investment analysis compares visitation, dwell and other outcomes before and after a project to show whether it paid off.'),
]
page('ai-forecasting', 'AI insights, forecasting & scenarios | Place Performance',
     'Forecast visitation and occupancy, test changes with scenario planning, get daily AI recommendations and ask your buildings questions in plain English.',
     ai_body, AI_FAQS, [('Home', ''), ('AI & forecasting', 'ai-forecasting/')], service='Visitation forecasting and AI insights')

# ---------------- Plans ----------------
FEATURE_ROWS = [
    ('Visitor counting, entries &amp; exits', 1), ('Live occupancy vs capacity', 1), ('Peak periods &amp; dwell time', 1), ('Demographics (where supported)', 1),
    ('Live dashboards &amp; automated reports', 1), ('Device health monitoring', 1), ('Live floorplans', 2), ('Heat maps &amp; visitor flow', 2),
    ('Zone comparison &amp; repeat visitation', 2), ('Historical trends', 2), ('Multi-site portfolio &amp; ranking', 3), ('Alert rules &amp; escalation', 3),
    ('Queue &amp; operations analytics', 3), ('POS, Wi-Fi &amp; BMS integrations', 3), ('Place Performance Score', 3), ('Single sign-on', 3),
    ('Performance index &amp; benchmarking', 4), ('AI insights &amp; Place Assistant', 4), ('Forecasting', 4), ('Scenario modelling &amp; investment analysis', 4), ('Board reporting packs', 4),
]
DELIVERY_ROWS = ['Site survey and sensor plan', 'Sensors and cameras for each location', 'Installation', 'Commissioning and on-site count check', 'Device health monitoring', 'Ongoing support from our Australian team']


def _cmp_rows(rows):
    return ''.join('<tr><td>%s</td>%s</tr>' % (n, ''.join('<td>%s</td>' % ('<span class="yes" aria-label="Included">&#10003;</span>' if lv >= l else '<span class="no" aria-label="Not included">&ndash;</span>') for lv in range(1, 5))) for n, l in rows)


plan_table = ('<div class="cmp-wrap reveal"><table class="cmp"><thead><tr><th>Included</th><th>Essentials</th><th>Insights</th><th>Professional</th><th>Executive</th></tr></thead><tbody>'
    '<tr class="cmp-group"><th colspan="5" scope="colgroup">Delivery and support</th></tr>' + _cmp_rows([(r, 1) for r in DELIVERY_ROWS]) +
    '<tr class="cmp-group"><th colspan="5" scope="colgroup">Platform</th></tr>' + _cmp_rows([r for r in FEATURE_ROWS if r[0] != 'Device health monitoring']) +
    '</tbody></table></div>')
plans_body = (
    page_hero('Plans', 'One quote for the whole system.',
              'Every quote covers the hardware, installation, commissioning, platform and support. You choose which of the four Place Performance levels you need.'
              '</p><div class="hero-ctas"><a class="btn btn-dark btn-lg" href="{R}quote/">Get a quote for your site <i class="arr"></i></a><a class="btn btn-glass btn-lg" href="#levels">See the four levels</a></div><p hidden>',
              '', [('Home', '{R}'), ('Plans', None)], ctas=False).replace('class="hero page-hero"', 'class="hero page-hero hero-plain"').replace('<p hidden></p>', '') +
    section('''<div class="sec-head"><h2>What your quote covers.</h2></div>
    <div class="qc reveal">
      <div><h3>Equipment</h3><ul class="ticks"><li>Sensors and cameras selected for each location</li><li>Indoor, outdoor, permanent or temporary</li></ul></div>
      <div><h3>Installation and commissioning</h3><ul class="ticks"><li>Site survey and sensor plan</li><li>Fitting and connecting every device</li><li>Calibration, checked against a manual count on site</li></ul></div>
      <div><h3>Platform and support</h3><ul class="ticks"><li>Place Performance at the level you choose</li><li>Device health monitoring</li><li>Ongoing support from our Australian team</li></ul></div>
    </div>
    <p class="plans-note">Pricing depends on the number of sites and devices, and the level you choose.</p>''') +
    section('''<div class="sec-head"><h2>Choose your Place Performance level.</h2><p class="sec-lead">Each level includes everything before it. Start small and move up when you are ready, without replacing hardware or losing history.</p></div>
    <div class="plans reveal">
      <div class="plan"><span class="plan-n">Level 1</span><h3>Essentials</h3><p class="plan-tag">Know what's happening.</p><ul><li>Visitor counting &amp; occupancy</li><li>Peak periods &amp; dwell time</li><li>Live dashboards</li><li>Automated reports</li><li>Device health</li></ul><a class="btn btn-plan" href="{R}quote/?plan=essentials">Get a quote <i class="arr"></i></a></div>
      <div class="plan"><span class="plan-n">Level 2</span><h3>Insights</h3><p class="plan-tag">Know why it's happening.</p><ul><li>Live floorplans</li><li>Heat maps &amp; visitor flow</li><li>Zone comparison</li><li>Repeat visitation</li><li>Historical trends</li></ul><a class="btn btn-plan" href="{R}quote/?plan=insights">Get a quote <i class="arr"></i></a></div>
      <div class="plan plan-hl"><span class="plan-n">Level 3</span><h3>Professional</h3><p class="plan-tag">Improve how your place performs.</p><ul><li>Multi-site portfolio</li><li>Alert rules &amp; escalation</li><li>Queue &amp; operations</li><li>POS, Wi-Fi &amp; BMS integrations</li><li>Single sign-on</li></ul><a class="btn btn-plan btn-plan-hl" href="{R}quote/?plan=professional">Get a quote <i class="arr"></i></a></div>
      <div class="plan"><span class="plan-n">Level 4</span><h3>Executive</h3><p class="plan-tag">Lead with intelligence.</p><ul><li>Performance index &amp; benchmarking</li><li>AI insights &amp; Place Assistant</li><li>Forecasting</li><li>Scenario modelling</li><li>Board reporting packs</li></ul><a class="btn btn-plan" href="{R}quote/?plan=executive">Get a quote <i class="arr"></i></a></div>
    </div>''', 'sec-tint', 'levels') +
    section('<div class="sec-head"><h2>Compare the levels.</h2><p class="sec-lead">Delivery and support are the same at every level. Only the platform features change.</p></div>' + plan_table) +
    section('''<div class="sec-head"><h2>From first call to live data.</h2></div>
    <ol class="steps-list steps-wide">
      <li><b>Tell us about your places.</b> The number of sites, entrances and spaces, and what you want to know.</li>
      <li><b>We quote.</b> You get tailored pricing for the hardware, installation, platform level and support together.</li>
      <li><b>We survey the site.</b> Exact device counts and positions are confirmed on site.</li>
      <li><b>Start with one site.</b> Most organisations run a pilot first, typically live in weeks, then add sites and levels.</li>
    </ol>
    <p style="margin-top:32px"><a class="btn btn-dark btn-lg" href="{R}quote/">Get a quote for your site <i class="arr"></i></a></p>''', 'sec-tint')
)
PLANS_FAQS = [
    ('What is included in every plan?', 'Every plan includes the sensors, site survey, installation, commissioning, the analytics platform, device health monitoring and ongoing support. Higher levels add capabilities on top of everything in the levels below.'),
    ('How is Place Performance priced?', 'Pricing is based on the number of sites and devices and the capability level you choose. <a href="{R}quote/">Get a quote</a> tailored to your locations.'),
    ('Can we start small and upgrade later?', 'Yes. Many organisations start with Essentials at one or a few sites and move up a level when they are ready. Upgrades add features without replacing hardware or losing history.'),
    ('Which level do we need for multiple sites?', 'Multi-site portfolio views, site ranking and outlier flags start at Professional (Level 3). Portfolio-wide performance index and external benchmarking are part of Executive (Level 4).'),
    ('Which level includes AI and forecasting?', 'AI insights, the Place Assistant, forecasting, scenario modelling, investment analysis and board reporting packs are included in Executive (Level 4).'),
    ('Can we run a pilot first?', 'Yes. A pilot at one site is the most common way to start. It proves accuracy and value with your own data before you commit to a wider rollout.'),
]
PLANS_SCHEMA = {
    '@type': 'OfferCatalog', '@id': BASE + 'plans/#catalog', 'name': 'Place Performance plans',
    'url': BASE + 'plans/', 'provider': {'@id': BASE + '#org'},
    'itemListElement': [
        {'@type': 'Offer', 'name': 'Essentials', 'url': BASE + 'quote/?plan=essentials',
         'description': "Know what's happening: visitor counting and occupancy, peak periods and dwell time, live dashboards, automated reports and device health."},
        {'@type': 'Offer', 'name': 'Insights', 'url': BASE + 'quote/?plan=insights',
         'description': "Know why it's happening: live floorplans, heat maps and visitor flow, zone comparison, repeat visitation and historical trends."},
        {'@type': 'Offer', 'name': 'Professional', 'url': BASE + 'quote/?plan=professional',
         'description': 'Improve how your place performs: multi-site portfolio, alert rules and escalation, queue and operations analytics, POS, Wi-Fi and BMS integrations and single sign-on.'},
        {'@type': 'Offer', 'name': 'Executive', 'url': BASE + 'quote/?plan=executive',
         'description': 'Lead with intelligence: performance index and benchmarking, AI insights and the Place Assistant, forecasting, scenario modelling and board reporting packs.'},
    ],
}
page('plans', 'Plans & pricing: Essentials to Executive | Place Performance',
     'Compare Place Performance plans, from Essentials to Executive. Every plan includes sensors, installation, platform and support. Start small and grow.',
     plans_body, PLANS_FAQS, [('Home', ''), ('Plans', 'plans/')], schema=PLANS_SCHEMA)

# ---------------- Solutions hub ----------------
sol_hub = (
    page_hero('Industries', 'Different places, different questions. One platform.',
              'Councils focus on safety and service. Universities chase utilisation. Property teams need to prove value. Place Performance answers each with the same trusted data.',
              '', [('Home', '{R}'), ('Industries', None)]) +
    section(photo_cards([(n.replace('&amp;', '&amp;'), d, img, '{R}industries/%s/' % s) for s, n, d, img in SOLUTIONS])) +
    section(head('By outcome', 'What organisations use it for.') + cards([
        ('Crowd capacity &amp; safety', 'Live counts against limits with alerts before they are reached.', '{R}industries/councils/'),
        ('Space utilisation', 'How rooms, floors and buildings are really used, hour by hour.', '{R}industries/universities/'),
        ('Portfolio rationalisation', 'Consolidate and right-size property on evidence.', '{R}industries/government/'),
        ('Operational efficiency', 'Clean, staff and condition spaces on demand.', '{R}industries/buildings/'),
        ('Commercial performance', 'Connect footfall to sales and tenant performance.', '{R}industries/retail/'),
        ('Active transport &amp; public realm', 'Pedestrians, cyclists and vehicles across outdoor places.', '{R}industries/parks-and-streets/'),
    ]), 'sec-tint')
)
SOL_FAQS = [
    ('Which organisations use Place Performance?', 'It is designed for local councils, universities and TAFEs, state and federal government agencies, commercial property owners and managers, shopping centres and precinct operators, and managers of parks, trails and streets.'),
    ('What problems does it solve?', 'The most common uses are crowd capacity and safety, space utilisation, portfolio rationalisation, demand-based operations such as cleaning and staffing, commercial performance, and measuring active transport and public spaces.'),
    ('Which sector page should I start with?', 'Start with the sector that matches your organisation, such as councils or universities, or browse by the type of place you manage, such as libraries, campuses or parks.'),
    ('Is the hardware the same in every sector?', 'The core technology is the same, but each deployment is designed for its environment. Most sites use LiDAR people counters, mounted overhead at entrances or positioned to cover open areas and crowds. Outdoors, radar counts pedestrians, cyclists and vehicles, and AI cameras cover wide areas such as plazas, streets and car park entries.'),
    ('Can one organisation use it for several purposes?', 'Yes. The same sensors and data support safety, utilisation, operations and planning at the same time, and different teams see the views that matter to them.'),
]
page('industries', 'Industries | Place Performance',
     'How councils, universities, government, property owners, retail precincts and public-realm managers use Place Performance for capacity and planning.',
     sol_hub, SOL_FAQS, [('Home', ''), ('Industries', 'industries/')], nav_key='industries')

# ---------------- Individual solutions ----------------
SECTOR_SCENE = {'councils': 'library', 'universities': 'campus', 'government': 'service', 'buildings': 'office', 'retail': 'shopping', 'parks-and-streets': 'park', 'marketing': 'shopping', 'hospitality': 'venue'}


def solution(slug, name, h1, lead, img, img_alt, shot1, shot1_alt, shot2, shot2_alt, outcomes, metrics, scenarios, faqs, desc, service, audience):
    body = (
        page_hero(name, h1, lead, photo(img, img_alt), [('Home', '{R}'), ('Industries', '{R}industries/'), (name, None)]) +
        section(head('Outcomes', 'What you can achieve.') + ticks(outcomes, 'ticks-grid reveal')) +
        in_practice(SECTOR_SCENE[slug]) +
        section(split(shot(shot1, shot1_alt), copy('In the platform', scenarios[0][0], scenarios[0][1])) +
                '<div style="height:80px"></div>' +
                split(copy('In the platform', scenarios[1][0], scenarios[1][1]), shot(shot2, shot2_alt), True), 'sec-tint') +
        section(head('Metrics', 'The numbers you get.') + cards([(m, d) for m, d in metrics])) +
        section(head('Related', 'Explore more.') + photo_cards([
            ('Real-time monitoring', 'Live occupancy, floorplans and alerts.', 'floorplan', '{R}real-time/'),
            ('AI &amp; forecasting', 'Forecasts, scenarios and the Place Assistant.', 'forecast', '{R}ai-forecasting/'),
            ('Privacy by design', 'Counts, not identities.', 'device', '{R}privacy-by-design/'),
        ], 'screens'), 'sec-tint')
    )
    page('industries/' + slug, '%s | Place Performance' % SEO_TITLES[slug], desc, body, faqs,
         [('Home', ''), ('Industries', 'industries/'), (strip(name), 'industries/%s/' % slug)], service=service, audience=audience, nav_key='industries')


solution('councils', 'Councils &amp; civic', 'People counting and crowd capacity for councils.',
         'Libraries, community centres, events and customer service points, managed with live crowd numbers instead of guesswork, plus the evidence to justify funding.',
         'civic-event', 'Crowd at a community event under the Sydney Harbour Bridge', 'heatmap', 'Heat map of a library children\'s area', 'peak-periods', 'Peak periods heat grid by day and hour',
         [('Crowd capacity and safety.', 'Live counts against fire and venue limits, with alerts before limits are reached.'),
          ('Service levels.', 'Queue and wait-time tracking at customer service points.'),
          ('Opening hours and staffing.', 'Match hours and rosters to when the community actually visits.'),
          ('Evidence for funding.', 'Visitation reports that prove the value of community facilities.'),
          ('Events.', 'Temporary counting for attendance and crowd management.'),
          ('Active transport.', 'Pedestrian and cyclist counts on shared paths and trails.')],
         [('Visitors &amp; attendance', 'Daily, weekly and seasonal visitation per facility.'), ('Live occupancy', 'People present now against each space\'s limit.'), ('Peak periods', 'Busiest and quietest hours by day.'),
          ('Dwell time', 'How long people stay in libraries and centres.'), ('Queue &amp; wait', 'Service desk wait against targets.'), ('Repeat visitation', 'New versus returning community members.')],
         [('See where crowds build, room by room.', 'Heat maps show where people concentrate in a library or centre and replay the day hour by hour, so you can manage crowding before it becomes a safety issue.'),
          ('Plan hours and staff around real demand.', 'Peak-period grids show the busiest and quietest hours of each day, so opening hours and rosters match how the community actually uses each facility.')],
         [('How do councils use people counting?', 'Councils use people counting to manage crowd capacity and safety in libraries, civic centres and events, to set opening hours and staffing around real demand, to monitor service-desk queues, and to report visitation as evidence for funding and planning.'),
          ('Can it monitor crowd capacity at events?', 'Yes. Temporary sensors can be deployed for events to track attendance and live crowd numbers at entrances and zones, with alerts to staff before venue limits are reached.'),
          ('Does it work for public libraries?', 'Yes. Libraries are one of the most common uses: visitor counts, occupancy by area such as reading rooms and children\'s areas, peak periods, dwell time and study-room utilisation.'),
          ('Is people counting in public spaces privacy compliant?', 'With our LiDAR and radar sensors, counting is anonymous: processing happens on the device and no images or personal information are stored or transmitted, which supports councils\' privacy obligations. Where AI cameras are used, the features you choose determine what is collected.'),
          ('Can it count cyclists and pedestrians on shared paths?', 'Yes. Place Performance measures pedestrian and cyclist volumes and direction on shared paths, trails and in parks, so active-transport use can be tracked over time.'),
          ('Can you cover a whole plaza or town centre from one point?', 'Yes. An AI camera on a pole can frame a plaza, mall or town-centre street, counting people across lines and in up to four zones and showing where crowds gather with a heat map. It can also alert staff to intrusion after hours, loitering or unattended items, and provide video where you choose to switch it on.'),
          ('Can the data support grant applications?', 'Yes. Automated visitation reports provide consistent, independent evidence of how facilities are used, which is useful for grant applications, annual reports and council briefings.')],
         'People counting, crowd capacity monitoring and visitation reporting for councils: libraries, civic centres, events, service desks, shared paths and parks.', 'People counting for local councils', 'Local government')

solution('universities', 'Universities', 'Space utilisation analytics for universities.',
         'Understand how lecture theatres, libraries and study spaces are really used, help students find space, and plan capital works on evidence rather than bookings.',
         'study-hall', 'Students studying in the State Library of New South Wales reading room', 'occupancy-history', 'Occupancy history over a week', 'floorplan', 'Live floorplan of a building level',
         [('Space utilisation.', 'Booked versus actually used, room by room and hour by hour.'),
          ('Timetabling and allocation.', 'Right-size rooms to class sizes and free up under-used space.'),
          ('Student experience.', 'Show students where free study space is, live.'),
          ('Capital planning.', 'Forecast demand before committing to new buildings.'),
          ('Library operations.', 'Staff and open libraries around real demand.'),
          ('Campus safety.', 'Occupancy limits and evacuation counts for large spaces.')],
         [('Utilisation %', 'Share of time and seats actually used.'), ('Live occupancy', 'Free and busy study spaces now.'), ('Peak periods', 'Busiest hours by day of the week and semester.'),
          ('Dwell time', 'How long students stay in each space.'), ('Repeat visitation', 'Regular versus occasional users.'), ('Trends', 'Week, month and year comparisons across semesters.')],
         [('Know which spaces are really used.', 'Occupancy history by hour and day reveals how lecture theatres, labs and study spaces are used across the week and the semester, compared with what is booked.'),
          ('Help students find space, live.', 'Live floorplans show free and busy study rooms in real time, so students waste less time searching and spaces are used more evenly.')],
         [('How do universities measure space utilisation?', 'Sensors count how many people are in each room or zone throughout the day. Comparing actual occupancy with capacity and bookings shows true utilisation by room, building and time of week.'),
          ('Can it compare bookings with actual use?', 'Yes. Measured occupancy can be compared with timetabled or booked use to identify rooms that are booked but empty and classes that need larger or smaller rooms.'),
          ('Can students see free study spaces?', 'Yes. Live occupancy can be shown on floorplans so students and staff can see which study rooms and library areas have space right now.'),
          ('Does it identify individual students?', 'Not with our LiDAR and radar sensors, which count anonymously on the device with no images or personal information collected. If you choose AI cameras, you decide which features, such as video or demographics, are switched on.'),
          ('Can it support capital planning decisions?', 'Yes. Utilisation trends and demand forecasts show whether more space is really needed or existing space can be used better, before committing to new buildings.')],
         'Space utilisation analytics for universities: measure lecture theatre, library and study space use, compare bookings with real occupancy and plan on evidence.', 'Space utilisation analytics for universities', 'Higher education')

solution('government', 'Government', 'Office occupancy analytics for government property.',
         'Hybrid work changed how offices are used. See occupancy across every floor and site, consolidate with confidence, and report transparently to executives and ministers.',
         'government', 'Parliament House, Canberra', 'portfolio', 'Portfolio overview with site ranking and map', 'report', 'Weekly visitation report',
         [('Portfolio rationalisation.', 'Compare utilisation across buildings and identify consolidation opportunities.'),
          ('Workplace strategy.', 'Understand attendance patterns by day and floor.'),
          ('Safety and compliance.', 'Capacity monitoring and evacuation counts for public-facing sites.'),
          ('Transparent reporting.', 'Executive packs ready for boards, ministers and audit.'),
          ('Service centres.', 'Queue and wait-time monitoring at shopfronts.'),
          ('Energy savings.', 'Condition and clean only the floors in use.')],
         [('Floor utilisation', 'Average and peak occupancy per floor.'), ('Attendance by weekday', 'Hybrid patterns across the week.'), ('Portfolio ranking', 'Sites compared by utilisation and score.'),
          ('Live occupancy', 'People on site now for safety.'), ('Queue &amp; wait', 'Service-centre wait against targets.'), ('Trends', 'Change over months and years.')],
         [('Compare every building in the portfolio.', 'Portfolio views rank sites by utilisation and performance, flag outliers and show where floors are consistently under-used, so consolidation decisions rest on evidence.'),
          ('Report transparently, automatically.', 'Scheduled reports and board packs summarise attendance, utilisation and trends for executives and ministers without manual data gathering.')],
         [('How can government agencies right-size office space?', 'By measuring actual occupancy on every floor over time, agencies can see average and peak utilisation by day, identify consistently under-used floors and buildings, and consolidate based on evidence rather than headcount or bookings.'),
          ('Can it measure hybrid work attendance?', 'Yes. Occupancy by floor and day of the week shows hybrid attendance patterns, such as low use on Mondays and Fridays, without tracking individuals.'),
          ('Is the data anonymous?', 'With our LiDAR and radar sensors, yes: they count people without identifying them, with processing on the device and no images or personal information collected. If you choose AI cameras, you decide which features, such as video or demographics, are switched on.'),
          ('Can it support evacuation and safety requirements?', 'Live occupancy shows how many people are in each building and floor at any moment, supporting capacity limits and emergency management at public-facing sites.'),
          ('Where is the data hosted?', 'Hosting arrangements can be discussed to meet your agency\'s data and security requirements. Contact us with your requirements.')],
         'Office occupancy analytics for government: right-size property portfolios, understand hybrid attendance, monitor capacity and report transparently.', 'Office occupancy analytics for government', 'Government agencies')

solution('buildings', 'Buildings &amp; property', 'Occupancy analytics for commercial buildings.',
         'Clean, cool and staff spaces when people are actually there, give tenants the data to value their workplace, and prove the return on every refit.',
         'office', 'Office tower courtyard in the Sydney CBD', 'visitor-flow', 'Visitor flow between entrances and zones on a floor', 'device', 'Device record on a floorplan',
         [('Demand-based cleaning.', 'Trigger cleans after a set number of visits, not fixed times.'),
          ('Energy and HVAC.', 'Feed occupancy into your BMS and stop conditioning empty floors.'),
          ('Tenant insights.', 'Show tenants how their space performs and support lease decisions.'),
          ('Asset value.', 'Prove the impact of refits with before-and-after analysis.'),
          ('Amenity planning.', 'Size kitchens, meeting rooms and end-of-trip facilities to demand.'),
          ('Reliable data.', 'Monitored sensors with health alerts and local support.')],
         [('Floor &amp; room occupancy', 'Live and historical, per tenancy.'), ('Meeting room use', 'Booked versus used, by size.'), ('Visitor flow', 'Paths between lifts, entrances and amenities.'),
          ('Cleaning triggers', 'Visits since the last clean, per area.'), ('Energy demand', 'Occupancy signal for HVAC and lighting.'), ('Score', 'One headline performance number per building.')],
         [('See how people move through a floor.', 'Visitor flow traces the paths between lifts, entrances and amenities, so you can fix pinch points and put services where people actually go.'),
          ('Trust the numbers.', 'Every sensor is shown on your floorplans with live status and uptime history, and the support team is alerted if one goes quiet.')],
         [('How can occupancy data reduce building operating costs?', 'Occupancy data lets you clean, heat, cool and light spaces based on actual use. Integrating it with a building management system means empty floors are not conditioned, and cleaning is triggered by visits rather than fixed schedules.'),
          ('Does it integrate with building management systems?', 'Yes. Occupancy can be shared with building management systems such as HVAC and lighting controls, and integrations are configured for you.'),
          ('Can tenants see their own data?', 'Yes. Access can be limited by site and tenancy, so tenants see occupancy and utilisation for their own space.'),
          ('Can it prove the value of a refit?', 'Yes. Investment analysis compares occupancy, utilisation and dwell before and after a refit to show whether it achieved its goals.'),
          ('How accurate are the sensors?', 'The LiDAR counters are calibrated during commissioning, and continuous device health monitoring flags issues early so data stays reliable.')],
         'Occupancy analytics for commercial buildings: demand-based cleaning, BMS and HVAC integration, tenant insights and refit ROI, with local support.', 'Occupancy analytics for commercial buildings', 'Property owners and managers')

solution('retail', 'Retail &amp; precincts', 'Footfall analytics for shopping centres and precincts.',
         'Connect visitation to sales, see which zones, tenants and events really drive results, and staff and clean for the busiest hours of each day.',
         'food-hall', 'Shopping centre atrium in Sydney', 'peak-periods', 'Peak period heat grid', 'occupancy-history', 'Occupancy trend over a week',
         [('Conversion.', 'Combine footfall with point-of-sale data to see sales per visitor.'),
          ('Peak management.', 'Staff and clean for the busiest hours of each day.'),
          ('Tenant and zone ranking.', 'Find your strongest and weakest areas.'),
          ('Event impact.', 'Measure the uplift from promotions and activations.'),
          ('Queue management.', 'Monitor service desks and food courts against wait targets.'),
          ('Leasing evidence.', 'Footfall data to support leasing and rent reviews.')],
         [('Footfall', 'Entries by door, hour and day.'), ('Conversion', 'Sales per visitor with POS data.'), ('Dwell time', 'How long shoppers stay.'),
          ('Zone ranking', 'Performance by mall, wing and tenant.'), ('Queue &amp; wait', 'Food court and service desk wait.'), ('Event uplift', 'Change during campaigns.')],
         [('Know your busiest hours.', 'Peak-period grids show footfall by hour and day across the week, so rosters, cleaning and security match demand.'),
          ('Track performance over time.', 'Trends by week, month and season reveal the impact of promotions, events and changes to the tenant mix.')],
         [('How do shopping centres use footfall data?', 'Shopping centres use footfall data to understand visitation by entrance, zone and time, measure conversion with sales data, rank zones and tenants, staff for peaks, and evaluate the impact of events and campaigns.'),
          ('Can footfall be combined with sales data?', 'Yes. Point-of-sale integrations combine visitation with sales to calculate conversion and sales per visitor by site and zone.'),
          ('Can it measure queue wait times?', 'Yes. Queue sensors at service desks and food courts measure queue length and wait time against your targets, with alerts when targets are at risk.'),
          ('Does it identify shoppers?', 'Not with our LiDAR and radar sensors, which count anonymously on the device with no images or personal information collected. If you choose AI cameras, you decide which features, such as video or demographics, are switched on.'),
          ('Can it measure the impact of a promotion or event?', 'Yes. Comparing footfall, dwell and conversion during a campaign with the expected baseline shows the uplift it created.'),
          ('Can it show where people gather in an open precinct?', 'Yes. Zone counting shows how many people use each area, and in open-air precincts and malls an AI camera can add a heat map of where people concentrate and, if you choose, shopper demographics such as estimated age and gender.')],
         'Footfall analytics for shopping centres and precincts: visitation by entrance and zone, conversion with POS data, peak staffing and queue monitoring.', 'Footfall analytics for retail and precincts', 'Shopping centres and precinct managers')

solution('marketing', 'Marketing', 'Zone analytics for marketing teams.',
         'See whether your displays, activations and campaigns are getting the attention you planned, with footfall and zone-level data, dwell time, heat maps and before-and-after comparisons across every store.',
         'food-hall', 'Shoppers moving through a retail centre', 'heatmap', 'Heat map of attention across a store zone', 'peak-periods', 'Footfall by hour and day',
         [('Display and zone performance.', 'See how many people reach, stop at and dwell around each display, zone or activation.'),
          ('Campaign uplift.', 'Compare footfall and dwell before, during and after a campaign to measure the lift it created.'),
          ('A/B and placement testing.', 'Test two layouts, positions or creative treatments and see which draws and holds more people.'),
          ('Attention, not anecdotes.', 'Replace guesswork with anonymous numbers on what is actually drawing the crowd.'),
          ('Prove the spend.', 'Show the business and your brands whether an activation delivered the attention it was meant to.'),
          ('Across every store.', 'Compare how the same display performs across sites, regions and formats.')],
         [('Zone footfall', 'How many people enter and pass each zone.'), ('Dwell time', 'How long people linger at a display or area.'), ('Attraction &amp; capture', 'Passers-by versus those who stop and engage.'),
          ('Heat maps', 'Where attention concentrates in a space.'), ('Campaign uplift', 'Change in footfall and dwell during a campaign.'), ('Site comparison', 'Display performance across stores and regions.')],
         [('See where attention goes.', 'Heat maps and zone footfall show which displays, aisles and activations draw and hold people, and which are quietly ignored.'),
          ('Measure every campaign.', 'Compare footfall, dwell and capture before, during and after an activation to prove the lift, store by store.')],
         [('How does Place Performance help marketing teams?', 'It measures how many people reach, stop at and dwell around displays, zones and activations, so marketing teams can see whether their displays and campaigns are getting the attention they planned, and compare performance across stores.'),
          ('Can it measure a specific display or activation?', 'Yes. A zone can be drawn around any display, aisle, pop-up or activation to measure footfall, dwell time and the share of passers-by who stop, with heat maps showing where attention concentrates.'),
          ('Can it show whether a campaign worked?', 'Yes. Comparing footfall and dwell in a zone before, during and after a campaign shows the uplift it created, and the same display can be compared across stores and regions.'),
          ('Does it combine with sales data?', 'Yes. Where point-of-sale data is available, zone footfall and dwell can be combined with sales to estimate conversion and sales per visitor for a display or area.'),
          ('Does it identify shoppers?', 'Not with our LiDAR and radar sensors, which count anonymously on the device with no images or personal information collected. If you choose AI cameras, you decide which features, such as video or demographics, are switched on.')],
         'Footfall and zone analytics for marketing teams: measure display, activation and campaign performance with zone footfall, dwell time, heat maps and before-and-after uplift.', 'Footfall and zone analytics for marketing', 'Retail and brand marketing teams')

solution('hospitality', 'Hospitality', 'Footfall and occupancy analytics for hospitality venues.',
         'See how many people come through, when they arrive, where they linger and how long they wait, so you can staff for the rush, stay within capacity and turn tables and zones faster across every venue.',
         'food-hall', 'Guests in a busy hospitality venue', 'peak-periods', 'Covers by hour across the week', 'occupancy-history', 'Occupancy through the day',
         [('Staff for the rush.', 'Match rosters and kitchen prep to real covers by hour and day, not guesswork.'),
          ('Queue and wait times.', 'Watch entrances, bars and service points against wait targets and act before guests notice.'),
          ('Capacity and safety.', 'Track live occupancy against licensed limits, with alerts as you approach them.'),
          ('Dwell and turnover.', 'See how long guests stay in each zone and how quickly tables and areas turn over.'),
          ('Walk-ins versus walk-bys.', 'For street-facing venues, see how many passers-by actually come in.'),
          ('Across every venue.', 'Compare footfall, dwell and peaks across sites, formats and brands.')],
         [('Covers &amp; footfall', 'Entries by door, hour and day.'), ('Dwell time', 'How long guests stay, by zone.'), ('Live occupancy', 'People on site against capacity.'),
          ('Queue &amp; wait', 'Length and wait at entrances and bars.'), ('Zone use', 'Bar, dining, lounge and function areas.'), ('Peak periods', 'Your busiest hours and days.')],
         [('Know your busiest hours.', 'Peak-period grids show covers by hour and day across the week, so rosters, kitchen prep and cleaning match real demand.'),
          ('Keep within capacity.', 'Live occupancy tracks how many people are on site against your licensed limit, with alerts as you approach it.')],
         [('How do hospitality venues use people-counting data?', 'Venues use it to see how many guests arrive by entrance and hour, how long they stay in each zone, how busy they are against capacity, and where queues build, so they can staff for peaks, protect the guest experience and compare performance across sites.'),
          ('Can it monitor capacity for licensing and safety?', 'Yes. Live occupancy is tracked against your licensed or safe capacity for each space, with alerts as you approach the limit and a history you can report on.'),
          ('Can it measure queues and wait times?', 'Yes. Sensors at entrances, bars and service points measure queue length and wait time against your targets, with alerts when a target is at risk.'),
          ('Does it identify guests?', 'Not with our LiDAR and radar sensors, which count anonymously on the device with no images or personal information collected. If you choose AI cameras, you decide which features, such as video or demographics, are switched on.'),
          ('Can it compare multiple venues?', 'Yes. Footfall, dwell, occupancy and peaks can be compared across venues, formats and regions from one place.'),
          ('Can it count an outdoor area or beer garden?', 'Yes. Where an outdoor area is too open for an overhead sensor, an AI camera on a wall or pole counts people in up to four zones against your capacity, and can alert staff to a fall or violent behaviour if you switch those features on.')],
         'Footfall and occupancy analytics for hospitality: match staffing to real covers, monitor capacity for licensing and safety, cut queues, and compare dwell and peaks across venues.', 'Footfall and occupancy analytics for hospitality', 'Hotels, restaurants, bars and venues')

solution('parks-and-streets', 'Parks, trails &amp; streets', 'Pedestrian, cyclist and vehicle counting for public spaces.',
         'Measure how people use parks, trails, foreshores, plazas and streets, permanently or for a single event, and see how places change before, during and after projects.',
         'parks', 'People on a harbourside lawn near the Sydney Harbour Bridge', 'occupancy-history', 'Activity trend over a week', 'peak-periods', 'Peak periods by hour and day',
         [('Active transport.', 'Cyclist and pedestrian volumes and direction on shared paths and trails.'),
          ('Streets and access points.', 'Vehicle movement and vehicle types across roads, car parks and precinct entries.'),
          ('Before and after.', 'Measure how places change during and after infrastructure projects.'),
          ('Events.', 'Temporary counting for attendance, entry flow and crowd safety.'),
          ('Place management.', 'Understand how plazas, foreshores and parks are used across seasons.'),
          ('Australian conditions.', 'Solutions designed for urban, coastal and remote environments.')],
         [('Pedestrians', 'Counts and direction by location.'), ('Cyclists', 'Volumes on paths and trails.'), ('Vehicles', 'Traffic volumes, direction and vehicle type.'),
          ('Peak periods', 'Busiest times by day and season.'), ('Trends', 'Growth and change over time.'), ('Event attendance', 'Entries and crowd numbers.')],
         [('See how activity changes over time.', 'Daily, weekly and seasonal trends show how use of paths, parks and streets is growing or changing, and the effect of new infrastructure.'),
          ('Know when places are busiest.', 'Peak-period views show the busiest hours and days for each location, informing maintenance, events and safety planning.')],
         [('Can you count cyclists and pedestrians on trails?', 'Yes. Place Performance measures pedestrian and cyclist activity, including volumes and direction, on trails, shared paths and in parks, using technology selected for each outdoor environment.'),
          ('Can it count vehicles?', 'Yes. Vehicle movement can be measured across roads, access points and car parks, including volumes and direction over time.'),
          ('Can you tell bikes and e-scooters from other traffic?', 'Yes. AI cameras recognise vehicle types, including bicycles, e-scooters, motorcycles, cars, buses and trucks, so mixed streets and shared paths can be broken down by mode. Where a camera is not needed, radar separates pedestrians, cyclists and vehicles by speed.'),
          ('Can sensors be installed temporarily?', 'Yes. Temporary deployments are available for events and short studies, as well as permanent installations for ongoing monitoring.'),
          ('Can it measure the impact of new infrastructure?', 'Yes. Measuring before, during and after a project shows how a new path, crossing or public space has changed how people use the area.'),
          ('Do outdoor sensors need mains power and connectivity?', 'Power and connectivity are assessed for each location during design, and the technology is chosen to suit what is available, including remote environments.')],
         'Pedestrian, cyclist and vehicle counting for parks, trails, streets and public spaces, permanent or temporary, with before-and-after project analysis.', 'Pedestrian, cyclist and vehicle counting', 'Councils and public-realm managers')

# ---------------- Privacy ----------------
# The two sensing options and their privacy commitments, shown on the privacy and sensors pages.
TWO_OPTIONS = (
    head('Two options', 'Choose your sensing, and your level of privacy.',
         'Every site uses one of two options. Our sensors keep counting fully anonymous. AI cameras add video and advanced analytics, and you choose which of their features are switched on.') +
    '<div class="fgrid fgrid-2 reveal">'
    '<div class="fcard"><h4>Option 1: LiDAR and radar sensors</h4><p>The privacy-first option, for entrances, zones, paths and roads.</p>'
    '<ul class="hw-spec"><li>3D depth or radar signatures only, no images at all</li><li>Counting on the device</li><li>Only anonymous counts leave the site</li><li>The best fit for privacy-sensitive spaces</li></ul></div>'
    '<div class="fcard"><h4>Option 2: AI cameras</h4><p>The full-capability option, for wide areas, security and safety, set up to suit each site.</p>'
    '<ul class="hw-spec"><li>Counting, heat maps and vehicle types</li><li>Live video and recording, to your own systems or the platform</li><li>Face detection with age and gender estimates, plus person and vehicle attributes</li><li>Safety and security alerts, from intrusion and loitering to falls and PPE</li><li>You choose each feature, from counting-only with faces masked to everything on</li></ul></div>'
    '</div>'
)

privacy_body = (
    page_hero('Privacy by design', 'Privacy at the level you choose.',
              'With our LiDAR and radar sensors, Place Performance measures how places are used without identifying who is there: counting happens on the device and only anonymous numbers leave the site. Where you need more, AI cameras let you choose your own level of privacy, feature by feature.',
              PRIVACY_VIS, [('Home', '{R}'), ('Privacy by design', None)]) +
    section(head('Principles', 'How privacy is built in.') + cards([
        ('Edge processing', 'Counting runs on the sensor or camera itself, so analytics never depend on streaming video.'),
        ('Anonymous sensors', 'LiDAR and radar capture no images at all. Data is anonymised on the device and only counts, occupancy and movement are sent.'),
        ('Camera features you control', 'On AI cameras, video, face detection and attributes are switched on only if you choose them, and privacy masking can blur faces and bodies.'),
        ('Minimal collection', 'The technology is chosen for the question, so only the data you need is measured.'),
        ('Role-based access', 'Users see only the sites and features their role allows, with single sign-on support.'),
        ('Audit trail', 'Administrative actions are logged for traceability and accountability.'),
    ])) +
    section(split(shot('device', 'Device record showing privacy mode on'), copy('Device level', 'Privacy settings you can verify.', 'Every device record shows its privacy mode and configuration, so you can see exactly which features are switched on at each site and change them as your needs change.')), 'sec-tint') +
    section(TWO_OPTIONS)
)
PRIVACY_FAQS = [
    ('Do the sensors record video?', 'No. LiDAR and radar sensors never capture images at all and send only anonymous counts and occupancy numbers. AI cameras can stream and record video if you choose to switch it on, either to your own systems or to the Place Performance platform.'),
    ('Do you use cameras?', 'Yes, as the second of our two options. AI cameras suit wide outdoor areas, streets with mixed people and vehicle traffic, and sites that also need security, safety or demographic insight. The features on each camera are agreed with you when we scope the site, from counting-only with faces and bodies masked to the full set, including video, face detection and alerts. For privacy-sensitive spaces, our LiDAR and radar sensors capture no images at all.'),
    ('Can people be identified?', 'Not with our sensors: LiDAR and radar collect no images or personal information. With AI cameras it depends on the features you choose. Video, face snapshots and person attributes can be switched on, or left off with faces and bodies masked.'),
    ('Does Place Performance use facial recognition?', 'No. Place Performance does not use facial recognition. Where you enable it, AI cameras can detect faces and estimate attributes such as age and gender, but they do not match faces to identities.'),
    ('What data is collected?', 'With sensors: counts of people entering and leaving, occupancy, dwell time, movement between zones, and cyclists and vehicles outdoors. With AI cameras you can add heat maps, vehicle types, demographic estimates, person and vehicle attributes, video, and safety and security alerts, depending on the features you choose.'),
    ('Who can access the data?', 'Only users in your organisation with an assigned role. Access can be limited to specific sites, single sign-on can be enforced, and administrative actions are recorded in an audit log.'),
    ('Does it support Australian privacy obligations?', 'Our LiDAR and radar sensors provide anonymous, edge-processed counting with minimal data collection, designed to support organisations\' obligations under Australian privacy law. With AI cameras, the features you enable determine what is collected. Contact us for documentation to support your privacy impact assessment.'),
]
page('privacy-by-design', 'Privacy-safe people counting | Place Performance',
     'How Place Performance handles privacy: anonymous, edge-processed counting with LiDAR and radar sensors, or AI cameras with the features and level of privacy you choose. No facial recognition, with role-based access.',
     privacy_body, PRIVACY_FAQS, [('Home', ''), ('Privacy by design', 'privacy-by-design/')])

# ---------------- Contact ----------------
def _sec(icon, title, text):
    return '<li><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg><div><b>%s</b><span>%s</span></div></li>' % (icon, title, text)
SECURITY = '<h2>Your data is looked after.</h2><ul class="trust-sec">' + (
    _sec('<path d="M12 3l7.5 3v5.5c0 4.6-3.1 8-7.5 9.5-4.4-1.500-7.500-4.900-7.500-9.500V6z"/><path d="M8.500 12l2.500 2.500 4.500-5"/>', 'ISO 27001 certified', 'The international standard for managing information security.') +
    _sec('<rect x="5" y="10.500" width="14" height="10" rx="2"/><path d="M8 10.500V7.500a4 4 0 0 1 8 0v3"/>', 'Controlled access', 'People see only the sites and features their role allows.') +
    _sec('<path d="M6 3h9l4 4v14H6z"/><path d="M9 11h7M9 15h7"/>', 'Audit log', 'Administrative actions are recorded.') +
    _sec('<circle cx="12" cy="8.500" r="4"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/><path d="M4 4l16 16"/>', 'No facial recognition', 'We count people. We never match a face to a name.')) + '</ul>'
CUSTOMERS = '<h2>Events our team has counted.</h2><ul class="trust-logos">' + ''.join(
    '<li><img src="{R}assets/customers/%s.png" alt="%s" loading="lazy"></li>' % x for x in [
        ('ballarat-begonia-festival', 'Ballarat Begonia Festival'), ('ballarat-heritage-festival', 'Ballarat Heritage Festival'),
        ('snowy-river-bush-festival', 'The Man from Snowy River Bush Festival'), ('sustainable-bne-festival', 'Sustainable BNE Festival')]) + (

    '</ul><p class="trust-more">Also Spudfest in Trentham and Sunshine Lunar New Year. <a href="{R}deployments/">See our projects</a></p>')


def trust(*parts):
    """Reassurance under a contact form: security row, optionally customer logos."""
    return '<section class="sec trust"><div class="wrap">%s</div></section>' % ''.join(parts)


contact_body = page_hero('Contact', 'Book a demo.',
    'Tell us about your places and what you want to understand. We\'ll show you the platform with data that looks like yours and scope a pilot.'
    '</p><ol class="steps-list hero-steps">'
    '<li><b>Walkthrough.</b> A 30-minute demo, focused on your sector.</li>'
    '<li><b>Site survey.</b> We assess your locations and what to measure.</li>'
    '<li><b>Sensor plan &amp; proposal.</b> The right devices and plan level for each site.</li>'
    '<li><b>Pilot.</b> Live data from your own site, typically within weeks.</li></ol>',
    '''<div class="hero-form"><form class="cta-form" id="demo-form">
        <input type="hidden" name="enquiry_type" value="demo">
        <div class="form-row"><label>Name<input required name="name" autocomplete="name"></label><label>Work email<input required type="email" name="email" autocomplete="email"></label></div>
        <div class="form-row"><label>Organisation<input name="org" autocomplete="organization"></label><label>Sector<select name="sector"><option>Local council</option><option>University / TAFE</option><option>Government</option><option>Commercial property</option><option>Retail &amp; precincts</option><option>Parks, trails &amp; streets</option><option>Other</option></select></label></div>
        <div class="form-row"><label>Plan of interest<select name="plan" id="plan-select"><option value="">Not sure yet</option><option value="essentials">Essentials (Level 1)</option><option value="insights">Insights (Level 2)</option><option value="professional">Professional (Level 3)</option><option value="executive">Executive (Level 4)</option></select></label><label>Number of sites<select name="sites"><option>1</option><option>2&ndash;5</option><option>6&ndash;20</option><option>20+</option></select></label></div>
        <label>What would you like to understand?<textarea name="msg" rows="3" placeholder="e.g. how our libraries are used across the week"></textarea></label>
        <button class="btn btn-dark btn-lg" type="submit">Book a demo <i class="arr"></i></button>
        <p class="form-note" id="form-note">We'll be in touch within one business day.</p>
      </form></div>''', [('Home', '{R}'), ('Contact', None)], ctas=False)
contact_body += trust(SECURITY)
CONTACT_FAQS = [
    ('How long does a demo take?', 'A walkthrough takes about 30 minutes and focuses on your sector and the questions you want to answer.'),
    ('How soon can a pilot be live?', 'After a site survey and sensor plan, a pilot at one site is typically live within weeks rather than months.'),
    ('What information should we prepare for a demo?', 'It helps to know which places you want to measure, roughly how many entrances and rooms they have, and the decisions you want the data to support. Floorplans are useful but not required for the first conversation.'),
    ('Is there any obligation after a demo?', 'No. A demo is a walkthrough to see whether Place Performance fits your needs. If it does, we scope a pilot together.'),
    ('Do you work outside major cities?', 'Yes. Solutions are designed and supported for Australian conditions, from busy urban spaces to parks, trails, coastal and remote locations.'),
]
page('contact', 'Book a demo | Place Performance',
     'Book a 30-minute Place Performance walkthrough and scope a pilot: site survey, sensor plan, installation and live data from your own site within weeks.',
     contact_body, CONTACT_FAQS, [('Home', ''), ('Contact', 'contact/')])

# ---------------- Get a quote ----------------
quote_body = page_hero('Pricing', 'Get a quote.',
    'Tell us how many sites you have and what you want to measure, and we\'ll put together pricing for the sensors, installation and the plan level that fits.'
    '</p><ol class="steps-list hero-steps">'
    '<li><b>Tell us your places.</b> How many sites, entrances and spaces you want to measure.</li>'
    '<li><b>We scope the hardware.</b> The right sensors and plan level for each location.</li>'
    '<li><b>One clear price.</b> Sensors, installation, commissioning, platform and support, together.</li></ol>',
    '''<div class="hero-form"><form class="cta-form" id="demo-form">
        <input type="hidden" name="enquiry_type" value="quote">
        <div class="form-row"><label>Name<input required name="name" autocomplete="name"></label><label>Work email<input required type="email" name="email" autocomplete="email"></label></div>
        <div class="form-row"><label>Organisation<input name="org" autocomplete="organization"></label><label>Sector<select name="sector"><option>Local council</option><option>University / TAFE</option><option>Government</option><option>Commercial property</option><option>Retail &amp; precincts</option><option>Parks, trails &amp; streets</option><option>Other</option></select></label></div>
        <div class="form-row"><label>Plan of interest<select name="plan" id="plan-select"><option value="">Not sure yet</option><option value="essentials">Essentials (Level 1)</option><option value="insights">Insights (Level 2)</option><option value="professional">Professional (Level 3)</option><option value="executive">Executive (Level 4)</option></select></label><label>Number of sites<select name="sites"><option>1</option><option>2&ndash;5</option><option>6&ndash;20</option><option>20+</option></select></label></div>
        <label>What would you like to measure?<textarea name="msg" rows="3" placeholder="e.g. entrances and study spaces across six library branches"></textarea></label>
        <button class="btn btn-dark btn-lg" type="submit">Get a quote <i class="arr"></i></button>
        <p class="form-note" id="form-note">We'll send tailored pricing within one business day.</p>
      </form></div>''', [('Home', '{R}'), ('Plans', '{R}plans/'), ('Get a quote', None)], ctas=False)
quote_body += trust(SECURITY)
QUOTE_FAQS = [
    ('How is Place Performance priced?', 'Pricing is based on the number of sites and devices and the capability level you choose. Every quote covers the sensors, installation, commissioning, the platform and ongoing support.'),
    ('What do you need to prepare a quote?', 'A rough idea of how many sites and entrances you want to measure, and which outcomes matter most. Exact device counts are confirmed during the site survey.'),
    ('Is installation included in the price?', 'Yes. Every quote includes design, supply, installation and commissioning by our Australian team, plus ongoing support.'),
    ('Can we start small?', 'Yes. Most organisations start with a pilot at one site and add sites and capability levels as they grow.'),
]
page('quote', 'Get a quote | Place Performance',
     'Get tailored Place Performance pricing: sensors, installation, the analytics platform and support, based on your sites, devices and plan level.',
     quote_body, QUOTE_FAQS, [('Home', ''), ('Plans', 'plans/'), ('Get a quote', 'quote/')], nav_key='plans')

# ---------------- Talk to us ----------------
talktous_body = page_hero('Contact', 'Contact us.',
    'Ask us anything about counting people at your place. A member of our Australian team will reply within one business day.'
    '</p><dl class="contact-info"><div><dt>Phone</dt><dd><a href="tel:1300418637">1300 418 637</a></dd></div>'
    '<div><dt>Office</dt><dd>223 Liverpool Street, Darlinghurst NSW 2010</dd></div></dl>'
    '<p class="contact-alt">Know what you need? <a href="{R}contact/">Book a demo</a> or <a href="{R}quote/">get a quote</a>.',
    '''<div class="hero-form"><form class="cta-form" id="demo-form">
        <input type="hidden" name="enquiry_type" value="general">
        <div class="form-row"><label>Name<input required name="name" autocomplete="name"></label><label>Work email<input required type="email" name="email" autocomplete="email"></label></div>
        <label>Organisation<input name="org" autocomplete="organization"></label>
        <label>How can we help?<textarea name="msg" rows="4" required placeholder="Tell us what you're after"></textarea></label>
        <button class="btn btn-dark btn-lg" type="submit">Send message <i class="arr"></i></button>
        <p class="form-note" id="form-note"></p>
      </form></div>''', [('Home', '{R}'), ('Contact us', None)], ctas=False).replace('class="hero page-hero"', 'class="hero page-hero hero-plain"')
talktous_body += trust(SECURITY, CUSTOMERS)
TALK_FAQS = [
    ('Who will I talk to?', 'A member of our Australian team who knows the platform and the hardware, not an outsourced call centre.'),
    ('I am not ready to buy. Can I still ask questions?', 'Of course. Ask about privacy, accuracy, hardware or how a pilot works, with no obligation.'),
    ('What if I want pricing or a demo?', 'For tailored pricing use <a href="{R}quote/">Get a quote</a>. To see the platform with data like yours, <a href="{R}contact/">book a demo</a>.'),
]
page('talk-to-us', 'Contact us | Place Performance',
     'Get in touch with the Place Performance team. Ask about people counting, privacy, hardware or pilots, or get pointed to a demo or a quote.',
     talktous_body, TALK_FAQS, [('Home', ''), ('Contact us', 'talk-to-us/')])

# ---------------- About ----------------
about_body = (
    page_hero('About us', 'The team behind Place Performance.',
        'Place Performance is a joint venture between two Australian companies: <a href="https://itesa.com.au/" target="_blank" rel="noopener">ITESA</a>, specialists in measuring how places are used, and <a href="https://rayven.io/" target="_blank" rel="noopener">Rayven</a>, builders of operational software and AI. Together we deliver the sensors, the installation and the intelligent platform as one service, designed and supported in Australia.',
        '', [('Home', '{R}'), ('About', None)], ctas=False) +
    section(head('Our vision', 'Measure the place, not the person.',
        'We help the councils, universities, governments and property owners who run Australia\'s public and shared places understand how they are really used, counting the place, never identifying the person, so every space can be made safer, run more efficiently and planned with evidence.')) +
    section(head('Leadership', 'The people behind it.') +
        '<div class="leader-grid reveal">'
        '<div class="leader"><div class="leader-avatar"><img src="{R}assets/team/paul-berkovic.jpg" alt="Paul Berkovic"></div><h4>Paul Berkovic</h4><p class="leader-role">CEO, Rayven</p>'
        '<p>Paul co-founded Rayven, the Australian operational software and AI company that powers the Place Performance platform, from live dashboards and reporting to forecasting and AI insight.</p>'
        '<a class="link-arrow" href="https://www.linkedin.com/in/paulberkovic/" target="_blank" rel="noopener">LinkedIn</a></div>'
        '<div class="leader"><div class="leader-avatar"><img src="{R}assets/team/keven-meddings.jpg" alt="Keven Meddings"></div><h4>Keven Meddings</h4><p class="leader-role">CEO, ITESA</p>'
        '<p>Keven leads ITESA, the measurement and analytics specialists behind Place Performance\'s sensing, installation and support, from entrance counters to outdoor radar across Australia.</p>'
        '<a class="link-arrow" href="https://www.linkedin.com/in/keven-meddings-04a65291/" target="_blank" rel="noopener">LinkedIn</a></div>'
        '</div>', 'sec-tint') +
    section(head('A joint venture', 'Two specialists, one accountable partner.') +
        '<div class="partner-grid reveal">'
        '<div class="partner"><span class="partner-role">Measurement &amp; analytics</span><h4>ITESA</h4>'
        '<p>ITESA specialises in measuring how people, cyclists and vehicles use buildings, venues, parks, trails, streets and public spaces. They bring together sensing technology, edge processing, connectivity, data management, analytics and visualisation, and they design, supply, install, commission and support complete measurement solutions across Australia.</p>'
        '<p class="about-addr">223 Liverpool St<br>Darlinghurst, NSW 2010</p>'
        '<a class="link-arrow" href="https://itesa.com.au/" target="_blank" rel="noopener">itesa.com.au</a></div>'
        '<div class="partner"><span class="partner-role">Operational software &amp; AI</span><h4>Rayven</h4>'
        '<p>Rayven is an Australian operational software company. Its unified platform integrates data, automates processes and powers custom AI and apps, the real-time dashboards, alerts, reporting, forecasting and AI insight behind Place Performance. Rayven is trusted by teams across Australia and around the world.</p>'
        '<p class="about-addr">Level 1, 54 Wellington St<br>Collingwood, Victoria 3066</p>'
        '<a class="link-arrow" href="https://rayven.io/" target="_blank" rel="noopener">rayven.io</a></div>'
        '</div>') +
    section(head('How it fits together', 'From the sensor to the decision, by one team.',
        'ITESA brings the sensing hardware, the site surveys and the local installation and support. Rayven brings the data platform, the dashboards and the AI. Place Performance brings them together, so you deal with one Australian partner from the first site visit to the insight on the screen.'), 'sec-tint')
)
page('about', 'About us | Place Performance',
     'Place Performance is a joint venture between ITESA (place measurement and sensing) and Rayven (operational software and AI), delivering sensors, installation and an analytics platform across Australia.',
     about_body, None, [('Home', ''), ('About', 'about/')])

# ---------------- Hardware ----------------
def gear(items, cols=3):
    """Product photo cards. items: (image in assets/hardware, alt, title, text, href or None)"""
    out = ''
    for img, alt, title, text, href in items:
        inner = '<img src="{R}assets/hardware/%s.jpg" alt="%s" width="800" height="600" loading="lazy"><div><h4>%s</h4><p>%s</p></div>' % (img, alt, title, text)
        out += '<a class="gear" href="%s">%s</a>' % (href, inner) if href else '<div class="gear">%s</div>' % inner
    return '<div class="fgrid fgrid-%d reveal">%s</div>' % (cols, out)


hardware_body = (
    page_hero('Sensors &amp; cameras', 'Sensors and cameras for every place.',
        'Choose from two options. Our LiDAR and radar sensors are the privacy-first choice: they count anonymously and capture no images. Our AI cameras are the full-capability choice: counting plus video, demographics and safety and security alerts, with the features you choose. We match the right mix to each site, then supply, install and support it all.',
        '<div class="shot-card"><img src="{R}assets/hardware/sensor-3d.jpg" alt="A people-counting sensor"></div>', [('Home', '{R}'), ('Sensors &amp; cameras', None)], ctas=False) +
    section(head('What we install', 'Start with the job you need done.',
        'You do not need to know which device you want. Tell us what you need to measure and we will choose the equipment, fit it and look after it.') + cards([
        ('Count a busy doorway', '3D counters above the entrance keep groups, directions and return trips straight.', '{R}sensors/3d-people-counters/'),
        ('Count without images', 'LiDAR measures distance only, for entrances and rooms where privacy comes first.', '{R}sensors/lidar/'),
        ('Use the cameras you have', 'An on-site AI unit or smart recorder adds counting to suitable camera views.', '{R}sensors/existing-cameras/'),
        ('Cover a wide area', 'AI cameras count people and vehicles across plazas, streets and car parks.', '{R}sensors/ai-cameras/'),
        ('Count paths and roads', 'Weatherproof radar counts walkers, cyclists and vehicles, day and night.', '{R}sensors/radar/'),
        ('Measure for a few days', 'Portable battery towers suit events, trials and places without power.', '{R}sensors/portable-counting/'),
        ('Light an event', 'Quiet battery light towers keep paths, exits and work areas safe after dark.', '{R}sensors/event-lighting/'),
        ('Monitor the building', 'Wireless sensors watch temperature, doors, leaks and meters.', '{R}sensors/building-sensors/'),
        ('Not sure yet?', 'Describe the place and the problem, and we will suggest where to start.', '{R}talk-to-us/'),
    ]), '', 'range') +
    section(head('The equipment', 'What it looks like.', 'This is the kind of hardware we supply and install. The exact model depends on your site.') + gear([
        ('3d-counter', 'White 3D people counter mounted on a ceiling', '3D people counter', 'Sits above a doorway and counts people in and out.', '{R}sensors/3d-people-counters/'),
        ('dome-camera', 'Dome camera beside a black box-style camera', 'Network cameras', 'Dome, fisheye and car park views for video analytics.', '{R}sensors/existing-cameras/'),
        ('ai-unit', 'White wall or ceiling mounted AI unit', 'AI unit', 'Processes camera views on site and turns them into counts.', '{R}sensors/existing-cameras/'),
        ('smart-recorder', 'Black smart video recorder', 'Smart recorder', 'Stores footage and runs analytics for sites with many cameras.', '{R}sensors/existing-cameras/'),
        ('compact-tower', 'Portable sensor tower, folded and standing on its tripod', 'Portable tower', 'Holds a sensor at height and runs it from batteries.', '{R}sensors/portable-counting/'),
        ('light-tower-large', 'Battery light tower with six LED heads', 'Battery light tower', 'Lights an event with no generator running.', '{R}sensors/event-lighting/'),
    ]), 'sec-tint') +
    section(TWO_OPTIONS +
        '<p style="text-align:center;margin-top:28px"><a class="link-arrow" href="{R}privacy-by-design/">How privacy works</a></p>') +
    section(head('Option 1: sensors &middot; 3D LiDAR', 'Light that measures distance.',
        'A 3D depth sensor sits above the space and sends out rapid pulses of infrared light. By timing how long each pulse takes to bounce back, it measures the exact distance to every point below it and builds a live 3D map of the scene. Looking straight down, it reads the height and shape of each person passing through, and on-device software tracks them across a count line or within a zone. Because it measures distance, not colour or features, there is nothing to identify, and it performs the same in bright sun or total darkness.') + lidar_diagram() +
        '<div class="fgrid fgrid-3 reveal">'
        '<div class="fcard"><h4>What it is good at</h4><ul class="hw-spec"><li>Pinpoint entrance accuracy, up to 99.8%</li><li>Separates people standing close together</li><li>Ignores trolleys, bags and strollers by shape</li><li>Counts direction and live occupancy at once</li></ul></div>'
        '<div class="fcard"><h4>Where it is less suited</h4><ul class="hw-spec"><li>Needs an overhead mount at a set height</li><li>Each unit covers a doorway or defined zone</li><li>Best indoors or under cover</li></ul></div>'
        '<div class="fcard"><h4>Key specs</h4><ul class="hw-spec"><li>Time-of-flight infrared depth</li><li>Works in any light, captures no images</li><li>Single network cable (PoE)</li><li>Line, zone and occupancy counting</li></ul></div>'
        '</div>' + '<p style="text-align:center;margin-top:28px"><a class="link-arrow" href="{R}sensors/lidar/">More about LiDAR counting</a></p>', 'sec-tint') +
    section(head('Option 1: sensors &middot; Radar', 'Radio that reads movement.',
        'A millimetre-wave radar sends out high-frequency radio signals and listens for the echoes. From each echo it works out an object\'s distance and angle, giving a 3D position, and from the shift in frequency it reads the object\'s speed and direction, the same principle as a speed camera. It tracks many objects at once and sorts them into pedestrians, cyclists and vehicles by how fast they move, and adults from children by height. Radio is unaffected by light or weather and passes straight through a sealed housing, so the sensor has no exposed lens and keeps working in rain, fog, snow, glare or complete darkness.') + radar_diagram() +
        '<div class="fgrid fgrid-3 reveal">'
        '<div class="fcard"><h4>What it is good at</h4><ul class="hw-spec"><li>Outdoors and in any weather</li><li>People, cyclists and vehicles on one sensor</li><li>Range to about 10&nbsp;m for people, 20&nbsp;m for vehicles</li><li>Reads speed, direction and classification</li></ul></div>'
        '<div class="fcard"><h4>Where it is less suited</h4><ul class="hw-spec"><li>Lower detail than depth imaging</li><li>Very dense, slow crowds are harder</li><li>Classification by speed has edge cases</li></ul></div>'
        '<div class="fcard"><h4>Key specs</h4><ul class="hw-spec"><li>60&nbsp;GHz mmWave, tracks position and speed</li><li>IP65 to IP68, -25 to +65&deg;C</li><li>PoE, or battery and solar with 4G</li><li>Over 99% accuracy, captures no images</li></ul></div>'
        '</div>' + '<p style="text-align:center;margin-top:28px"><a class="link-arrow" href="{R}sensors/radar/">More about radar counting</a></p>') +
    section(head('Option 2: AI cameras', 'Deep learning that sees the whole scene.',
        'Where a site is too wide or exposed for an overhead sensor, or you want more than counts, we use an AI camera. It runs deep-learning analytics on the camera itself: it picks out people and vehicles, follows up to 50 at once, counts them across lines and within up to four zones, and builds a heat map of where activity concentrates. A motorised zoom lens frames a plaza, a street or a car park entry from a single pole, and infrared keeps it counting after dark. It can also stream and record video, estimate age and gender, and raise safety and security alerts. You choose which features are switched on, from counting-only with faces and bodies masked to the full set.') +
        '<div class="fgrid fgrid-3 reveal">'
        '<div class="fcard"><h4>What it is good at</h4><ul class="hw-spec"><li>Wide areas and long sightlines from one mount</li><li>People and vehicles by type: bicycles, e-scooters, cars, buses and trucks</li><li>Count lines, up to four counting zones and heat maps per camera</li><li>Video, demographics, and safety and security alerts when you want them</li></ul></div>'
        '<div class="fcard"><h4>Where it is less suited</h4><ul class="hw-spec"><li>Captures video images, so it is not anonymous by default</li><li>For privacy-sensitive spaces, LiDAR or radar is the better choice</li><li>Needs a wired network and PoE+ power, not battery or solar</li></ul></div>'
        '<div class="fcard"><h4>Key specs</h4><ul class="hw-spec"><li>5&nbsp;MP AI bullet camera, analytics on the camera</li><li>Motorised 2.7&ndash;13.5&nbsp;mm lens, infrared to 65&nbsp;m</li><li>IP67, IK10, NEMA 4X, -40 to +60&deg;C</li><li>Single network cable (PoE+), ONVIF and open API</li></ul></div>'
        '</div>' + '<p style="text-align:center;margin-top:28px"><a class="link-arrow" href="{R}sensors/ai-cameras/">Everything the AI camera can do</a></p>', 'sec-tint') +
    section(head('Specialist sensors', 'The right tool for a specific job.',
        'For a particular site or metric, we add a specialist sensor, each with its own strengths.') +
        '<div class="fgrid fgrid-3 reveal">'
        '<div class="fcard"><h4>Thermal</h4><p>Reads the heat people naturally give off, so it detects presence in complete darkness and tells people from their surroundings without any image. Useful for low-light and privacy-sensitive outdoor spots.</p></div>'
        '<div class="fcard"><h4>Stereo vision</h4><p>Two lenses judge depth from the small difference between their views, the way our eyes do, counting people by 3D shape on the device. A passive alternative to LiDAR for some indoor sites.</p><p><a class="link-arrow" href="{R}sensors/3d-people-counters/">3D people counters</a></p></div>'
        '<div class="fcard"><h4>Break-beam</h4><p>A simple infrared beam across a doorway counts each time it is interrupted. Low cost and easy to fit, with lower accuracy, for basic single-door counting.</p></div>'
        '</div>') +
    section(head('Side by side', 'How sensors and cameras compare.') +
        '<div class="spec-table-wrap reveal"><table class="spec-table"><thead><tr><th>&nbsp;</th><th><a href="{R}sensors/lidar/">3D LiDAR / depth</a></th><th><a href="{R}sensors/radar/">Radar (mmWave)</a></th><th><a href="{R}sensors/ai-cameras/">AI vision camera</a></th></tr></thead><tbody>'
        '<tr><th>Where it works</th><td>Indoor entrances and zones, sheltered</td><td>Indoor or outdoor, all weather</td><td>Indoor or outdoor, all weather, wide open areas</td></tr>'
        '<tr><th>What it detects</th><td>People, by shape and height</td><td>People, cyclists and vehicles, by movement and speed</td><td>People and vehicles by type, by deep learning</td></tr>'
        '<tr><th>Typical range</th><td>The doorway or zone below the sensor</td><td>About 10&nbsp;m for people, up to 20&nbsp;m for vehicles</td><td>A whole plaza, street or car park entry, tens of metres from one pole</td></tr>'
        '<tr><th>Light and weather</th><td>Any light</td><td>Any light, plus rain, fog, snow and full darkness</td><td>Day and night with infrared to 65&nbsp;m, rated for harsh weather</td></tr>'
        '<tr><th>Mounting</th><td>Overhead</td><td>Overhead, wall or pole</td><td>Wall or pole, angled view</td></tr>'
        '<tr><th>Power</th><td>Single network cable (PoE)</td><td>PoE, or battery and solar</td><td>Single network cable (PoE+)</td></tr>'
        '<tr><th>Connectivity</th><td>Wired network</td><td>Wired, Wi-Fi or 4G</td><td>Wired network</td></tr>'
        '<tr><th>Accuracy</th><td>Up to 99.8%</td><td>Over 99%</td><td>Validated against a manual count on site</td></tr>'
        '<tr><th>Privacy</th><td>3D depth only, no images</td><td>Radar signatures only, no images</td><td>Your choice, from counts only with faces masked to full video and demographics</td></tr>'
        '</tbody></table></div>', 'sec-tint') +
    section(head('What they all measure', 'Counts you can act on, processed on site.') + cards([
        ('Lines and zones', 'Draw a count line across a doorway or a zone over an area. Each sensor or camera reports people crossing in and out, and how many are inside at any moment.', None),
        ('Direction and dwell', 'Every count carries a direction, in or out, and zones measure how long people stay, so you see flow and dwell time, not just totals.', None),
        ('Classification', 'Radar tells pedestrians, cyclists and vehicles apart by speed, and adults from children by height. AI cameras go further and recognise vehicle types, so mixed paths and roads are counted correctly.', None),
    ])) +
    section(head('How we choose', 'The best sensor or camera for your requirement.') + cards([
        ('Privacy or full capability', 'If counts must stay anonymous, we use LiDAR or radar sensors. If you want video, demographics or safety and security alerts, we use AI cameras, with the features you choose.', None),
        ('Where and what you count', 'Sheltered doorways suit overhead LiDAR; exposed paths and roads suit weatherproof radar; wide plazas, streets and car parks suit an AI camera on a pole.', None),
        ('Permanent or temporary', 'Fixed sites run on a single network cable; remote or pop-up sites use battery and solar radar with 4G, so we can measure a trail, a roadside or a single event without mains power.', None),
    ]), 'sec-tint') +
    section(head('In practice', 'Matched to the kind of place.') +
        '<div class="hw-usegrid reveal">'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><path d="M5 21V4h14v17"/><path d="M3 21h18"/><path d="M12 6.5v6m0 0l-2.5-2.5M12 12.5l2.5-2.5"/></svg></span><h4>Building entrance</h4><p>Overhead 3D LiDAR counts people in and out at the door, accurate even in crowds.</p></div>'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><circle cx="8" cy="8" r="2.2"/><circle cx="16" cy="8" r="2.2"/><path d="M4 19c0-2.5 1.8-4 4-4s4 1.5 4 4"/><path d="M12 19c0-2.5 1.8-4 4-4s4 1.5 4 4"/></svg></span><h4>Open plaza or crowd</h4><p>Wide-area radar, LiDAR or an AI camera covers a whole space and counts the crowd from a single mount.</p></div>'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><circle cx="6" cy="17" r="3"/><circle cx="18" cy="17" r="3"/><path d="M6 17l4-7h5M9 10h4l3 7M13 10l1.5-3H17"/></svg></span><h4>Shared paths and trails</h4><p>Radar separates walkers from cyclists and records direction, day or night.</p></div>'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><path d="M4 13l1.8-4.6A2 2 0 0 1 7.7 7h8.6a2 2 0 0 1 1.9 1.4L20 13v5a1 1 0 0 1-1 1h-1.5a1 1 0 0 1-1-1v-1H7.5v1a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><circle cx="8" cy="14.5" r="1.2"/><circle cx="16" cy="14.5" r="1.2"/></svg></span><h4>Roads and car parks</h4><p>Radar counts vehicles and reads speed alongside pedestrians and cyclists; an AI camera adds vehicle types, from bikes and e-scooters to buses and trucks.</p></div>'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><path d="M3 20h18"/><path d="M12 4L4 20M12 4l8 16"/><path d="M12 11l-4.5 9M12 11l4.5 9"/></svg></span><h4>Remote or pop-up sites</h4><p>Battery and solar radar with 4G measures a trail, a roadside or a single event with no mains power or wired network.</p></div>'
        '<div class="hw-use"><span class="hw-use-ico"><svg viewBox="0 0 24 24"><rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/></svg></span><h4>A mixed portfolio</h4><p>Different sensors and cameras across your sites, all feeding one platform and one set of reports.</p></div>'
        '</div>') +
    section(head('One partner', 'Specified, installed and supported by us.',
        'We assess each site, specify the right mix of technologies, then supply, install, commission and support every sensor and camera as one service. You deal with one Australian partner, whatever is on your sites.'), 'sec-tint')
)
page('sensors', 'Sensors and cameras | Place Performance',
     'The sensing technologies behind Place Performance: 3D LiDAR, radar, AI cameras and specialist sensors, chosen for each site, indoor or outdoor, permanent or temporary, with the level of privacy you choose.',
     hardware_body, None, [('Home', ''), ('Sensors & cameras', 'sensors/')], nav_key='hardware')

# ---------------- Technology pages (/sensors/<tech>/) ----------------
TECH_NAMES = {'lidar': '3D LiDAR', 'radar': 'Radar (mmWave)', 'ai-cameras': 'AI cameras'}


def _hw_list(title, items):
    return '<div class="fcard"><h4>%s</h4><ul class="hw-spec">%s</ul></div>' % (title, ''.join('<li>%s</li>' % i for i in items))


def tech_page(t):
    others = [s for s in TECH_NAMES if s != t['slug']]
    # body sections alternate plain and tinted backgrounds, whether or not the page has an extra section
    parts = [
        head('How it works', t['how_h2'], t['how_lead']) + t['how_extra'],
    ] + ([t['extra']] if t.get('extra') else []) + [
        head('Strengths', 'Where it shines, and where it does not.') +
        '<div class="fgrid fgrid-3 reveal">' + _hw_list('What it is good at', t['good']) +
        _hw_list('Where it is less suited', t['less']) + _hw_list('Key specs', t['specs']) + '</div>',
        head('Where we use it', t['uses_h2']) + cards(t['uses']),
        head('Installation', 'What it needs on site.', 'Every install starts with a site survey. We design, supply, install and calibrate the hardware, then monitor its health for as long as it runs.') +
        cards([(a, b) for a, b in t['install']], 2 if len(t['install']) == 4 else 3),
        head('Privacy', t['privacy_h2'], t['privacy']) +
        '<p style="text-align:center;margin-top:8px"><a class="link-arrow" href="{R}privacy-by-design/">Privacy by design</a></p>',
        head('Other options', 'Not the right fit for this site?', 'No single technology is best everywhere. We choose per site, and many portfolios mix all three in one platform.') +
        cards([(TECH_NAMES[s], TECH_BLURB[s], '{R}sensors/%s/' % s) for s in others] +
              [('Compare all three', 'Range, light and weather, power, accuracy and privacy side by side.', '{R}sensors/')]),
    ]
    body = page_hero('Sensors &amp; cameras', t['h1'], t['lead'], t['visual'],
                     [('Home', '{R}'), ('Sensors &amp; cameras', '{R}sensors/'), (t['name'], None)])
    body += ''.join(section(x, 'sec-tint' if i % 2 else '') for i, x in enumerate(parts))
    page('sensors/' + t['slug'], t['title'], t['desc'], body, t['faqs'],
         [('Home', ''), ('Sensors & cameras', 'sensors/'), (t['name'], 'sensors/%s/' % t['slug'])],
         service=t['service'], nav_key='hardware')


TECH_BLURB = {
    'lidar': 'Overhead 3D sensing for entrances and indoor zones, up to 99.8% accurate, no images.',
    'radar': 'All-weather counting of pedestrians, cyclists and vehicles, on mains or battery and solar.',
    'ai-cameras': 'Wide-area counting plus video, demographics and safety and security alerts, with the features you choose.',
}

TECH_PAGES = [
    {'slug': 'lidar', 'name': 'LiDAR',
     'title': 'LiDAR people counting sensors | Place Performance',
     'desc': 'How LiDAR people counting works: overhead 3D sensors that count people by shape and height, up to 99.8% accurate at entrances and in zones, in any light and with no images captured.',
     'service': 'LiDAR people counting',
     'h1': 'LiDAR people counting.',
     'lead': 'Overhead 3D sensors that count people by shape and height, up to 99.8% accurate at entrances and in zones, in any light and without capturing a single image.',
     'visual': illus('entrance'),
     'how_h2': 'Light that measures distance.',
     'how_lead': 'A LiDAR sensor sits above the space and sends out rapid pulses of infrared light. By timing how long each pulse takes to bounce back, it measures the distance to every point below and builds a live 3D map of the scene. Looking straight down, it reads the height and shape of each person passing through, and software on the sensor tracks them across a count line or within a zone.',
     'how_extra': lidar_diagram(),
     'good': ['Pinpoint entrance accuracy, up to 99.8%', 'Separates people standing close together', 'Ignores trolleys, bags and strollers by shape', 'Counts direction and live occupancy at once'],
     'less': ['Needs an overhead mount at a set height', 'Each unit covers a doorway or defined zone', 'Best indoors or under cover'],
     'specs': ['Time-of-flight infrared depth', 'Works in any light, captures no images', 'Single network cable (PoE)', 'Line, zone and occupancy counting'],
     'uses_h2': 'Entrances, rooms and indoor zones.',
     'uses': [('Building entrances', 'Accurate in and out counts at every door, the foundation for live occupancy.', '{R}places/office-towers/'),
              ('Libraries', 'Entrance counts plus live occupancy in reading rooms and children\'s areas.', '{R}places/libraries/'),
              ('Shopping centres', 'Footfall at every entrance, ready to combine with sales data.', '{R}places/shopping-centres/'),
              ('Campuses', 'How lecture theatres, labs and study spaces are really used.', '{R}places/campuses/'),
              ('Government buildings', 'Floor and building occupancy across a property portfolio.', '{R}places/government-buildings/'),
              ('Stadium and venue gates', 'Entry rates by gate and live attendance against capacity.', '{R}places/stadiums-and-venues/')],
     'install': [('Mounting', 'Overhead, looking straight down, at a height set during the site survey.'),
                 ('Power and network', 'One network cable carries both power and data (PoE).'),
                 ('Coverage', 'One unit per doorway or zone. Wide entrances and open areas use several units, combined into one count in the platform.'),
                 ('Commissioning', 'Calibrated against a manual count on site, then monitored continuously so a quiet sensor is flagged early.')],
     'privacy_h2': 'Depth, not images.',
     'privacy': 'LiDAR measures distance, not colour or features. It sees people as moving 3D shapes, so there is nothing that could identify anyone, and it captures no images at all. Counting happens on the sensor and only anonymous numbers leave it.',
     'faqs': [('How accurate is LiDAR people counting?', 'Up to 99.8% at entrances when the sensor is well placed and calibrated, validated against a manual count at your own site.'),
              ('Does LiDAR work in the dark?', 'Yes. LiDAR brings its own infrared light, so it performs the same in bright sun or complete darkness.'),
              ('Can LiDAR tell people from trolleys and prams?', 'Yes. It reads the height and shape of what passes below, so trolleys, bags and strollers are ignored and people walking close together are counted separately.'),
              ('Does a LiDAR sensor capture images?', 'No. It measures distance only, so no images are captured, stored or sent.'),
              ('Can LiDAR be used outdoors?', 'It is best indoors or under cover. For exposed outdoor sites we use weatherproof radar or AI cameras instead.')]},

    {'slug': 'radar', 'name': 'Radar',
     'title': 'Radar pedestrian, cyclist and vehicle counting | Place Performance',
     'desc': 'How radar counting works: weatherproof mmWave sensors that count pedestrians, cyclists and vehicles with direction and speed, in any weather, on mains or battery and solar power.',
     'service': 'Radar pedestrian, cyclist and vehicle counting',
     'h1': 'Radar counting for the outdoors.',
     'lead': 'Weatherproof mmWave radar that counts pedestrians, cyclists and vehicles with direction and speed, through rain, fog and darkness, and runs on battery and solar where there is no power.',
     'visual': illus('park'),
     'how_h2': 'Radio that reads movement.',
     'how_lead': 'A millimetre-wave radar sends out high-frequency radio signals and listens for the echoes. From each echo it works out an object\'s distance and angle, and from the shift in frequency its speed and direction. It tracks many objects at once and sorts them into pedestrians, cyclists and vehicles by how they move, and adults from children by height. Radio passes straight through a sealed housing, so there is no exposed lens to fog, scratch or block.',
     'how_extra': radar_diagram(),
     'good': ['Outdoors and in any weather', 'People, cyclists and vehicles on one sensor', 'Range to about 10&nbsp;m for people, 20&nbsp;m for vehicles', 'Reads speed, direction and classification'],
     'less': ['Lower detail than depth imaging', 'Very dense, slow crowds are harder', 'Classification by speed has edge cases'],
     'specs': ['60&nbsp;GHz mmWave, tracks position and speed', 'IP65 to IP68, -25 to +65&deg;C', 'PoE, or battery and solar with 4G', 'Over 99% accuracy, captures no images'],
     'uses_h2': 'Paths, streets, roads and remote sites.',
     'uses': [('Shared paths and trails', 'Walkers and cyclists counted separately, with direction, day and night.', '{R}places/parks-and-foreshores/'),
              ('Streets and laneways', 'Pedestrian activity by hour, day and season for place managers.', '{R}places/streets-and-laneways/'),
              ('Roads and car parks', 'Vehicle volumes, direction and speed alongside people and bikes.', '{R}industries/parks-and-streets/'),
              ('Events and temporary sites', 'Battery and solar units measure a festival or works period, then come out.', '{R}guides/people-counting-for-events/'),
              ('Council open space', 'Evidence for grants, maintenance and active transport planning.', '{R}industries/councils/'),
              ('Counting outdoors', 'How outdoor counting works and what affects accuracy.', '{R}guides/counting-people-outdoors/')],
     'install': [('Mounting', 'Overhead, on a wall or on a pole, angled along the path or road.'),
                 ('Power', 'A single network cable (PoE), or battery and solar where there is no mains power.'),
                 ('Connectivity', 'Wired network, Wi-Fi or 4G, so remote sites report live.'),
                 ('Coverage', 'About 10&nbsp;m for people and up to 20&nbsp;m for vehicles from one unit.'),
                 ('Rating', 'Sealed housings rated IP65 to IP68 for sun, rain and dust, from -25 to +65&deg;C.'),
                 ('Commissioning', 'Calibrated against a manual count on site, with device health monitored throughout.')],
     'privacy_h2': 'Echoes, not images.',
     'privacy': 'Radar reads radio echoes: position, speed and direction. It has no lens and captures no images, so nothing can identify a person. Counting happens on the sensor and only anonymous numbers leave it.',
     'faqs': [('Can radar tell pedestrians from cyclists?', 'Yes. Radar classifies pedestrians, cyclists and vehicles by how fast and how they move, and adults from children by height.'),
              ('Does radar work in rain, fog and darkness?', 'Yes. Radio is unaffected by light and weather, so radar keeps counting through rain, fog, glare and complete darkness.'),
              ('Can radar run without mains power?', 'Yes. Battery and solar units with 4G need no power or network at the counting point, which suits trails, roadsides and events.'),
              ('How accurate is radar counting?', 'Over 99% in typical outdoor conditions, validated against a manual count on site. Very dense, slow crowds are harder for radar than for depth sensing.'),
              ('Does radar capture images?', 'No. It reads radio echoes only, so no images are captured, stored or sent.')]},

    {'slug': 'ai-cameras', 'name': 'AI cameras',
     'title': 'AI cameras for counting, safety and security | Place Performance',
     'desc': 'AI cameras from Place Performance: people and vehicle counting, heat maps, demographics, video, and safety and security alerts, with every feature chosen to suit your site and your level of privacy.',
     'service': 'AI camera analytics for people counting, safety and security',
     'h1': 'AI cameras: counting and much more.',
     'lead': 'The full-capability option. One 5&nbsp;MP AI camera counts people and vehicles by type across wide areas, and can add heat maps, demographics, video, and safety and security alerts. You choose which features are switched on.',
     'visual': illus('street'),
     'how_h2': 'Deep learning on the camera itself.',
     'how_lead': 'A 5&nbsp;MP AI bullet camera on a wall or pole frames a whole plaza, street or entry. A motorised zoom lens is set remotely, and infrared keeps it counting after dark. The analytics run inside the camera, so counting works without streaming video, and video is there whenever you choose to switch it on.',
     'how_extra': '<ol class="steps-list reveal" style="max-width:760px;margin:0 auto">'
                  '<li><b>Detect.</b> Deep learning picks out people and vehicles in the scene, tracking up to 50 at once.</li>'
                  '<li><b>Classify.</b> Vehicles are sorted by type, from bicycles and e-scooters to buses and trucks, with optional person attributes and age and gender estimates.</li>'
                  '<li><b>Count and analyse.</b> Count lines measure flow in each direction, up to four zones measure occupancy, and a heat map shows where people gather.</li>'
                  '<li><b>Alert and send.</b> Counts, alerts and, if you switch it on, video go to your own systems, the Place Performance platform, or both.</li></ol>',
     'extra': (head('Capabilities', 'Everything the camera can do.', 'Every capability is optional. We agree with you which ones to switch on for each site, from counting only to the full set.') + cards([
         ('Counting and occupancy', 'Line counts for people and vehicles in each direction, and people counting in up to four zones, tracking up to 50 targets at once.'),
         ('Heat maps', 'Built-in behaviour statistics show the busiest areas of a space, hour by hour.'),
         ('Vehicle types', 'Bicycles, e-scooters, motorcycles, cars, buses and trucks, counted separately.'),
         ('Face detection and demographics', 'Face snapshots with estimated age and gender, plus glasses, mask and cap.'),
         ('Person attributes', 'Upper and lower clothing colour, hat and bag, for searching and analysis.'),
         ('Video and recording', '5&nbsp;MP live video at up to 60&nbsp;fps, recorded on the camera (up to 1&nbsp;TB), to your own recorder or video management system, or to the platform.'),
         ('Intrusion and perimeter', 'Alerts for intrusion, entering or leaving a region and crossing a line, for closed or restricted areas.'),
         ('Loitering and unattended objects', 'Alerts when someone lingers too long, or when an object is left behind or taken away.'),
         ('Falls and violence', 'Alerts staff to a person falling, or to violent behaviour, so they can respond quickly.'),
         ('PPE compliance', 'Detects hard-hat and hi-vis vest use, including hard-hat colour, and alerts on non-compliance.'),
         ('Alarms, audio and tamper', 'Alarm inputs and outputs and two-way audio to trigger sirens, gates or announcements, plus alerts if the camera is covered or moved.'),
         ('Privacy controls', 'Automatic face or full-body masking, up to eight privacy mask areas, and each feature switched on or off per site.'),
     ])),
     'good': ['Wide areas and long sightlines from one mount', 'Counting, demographics, security and safety in one device', 'People and vehicles by type: bicycles, e-scooters, cars, buses and trucks', 'Live video and recording when you need it'],
     'less': ['Captures video images, so it is not anonymous by default', 'For privacy-sensitive spaces, LiDAR or radar is the better choice', 'Needs a wired network and PoE+ power, not battery or solar'],
     'specs': ['5&nbsp;MP AI bullet camera, up to 60&nbsp;fps, analytics on the camera', 'Motorised 2.7&ndash;13.5&nbsp;mm lens, infrared to 65&nbsp;m', 'IP67, IK10, NEMA 4X, -40 to +60&deg;C', 'Single network cable (PoE+), ONVIF and open API'],
     'uses_h2': 'Wide areas, security and safety.',
     'uses': [('Plazas and town centres', 'A whole public space counted and heat-mapped from one pole, with after-hours intrusion and loitering alerts.', '{R}industries/councils/'),
              ('Streets and laneways', 'Pedestrians and vehicles by type along a whole street.', '{R}places/streets-and-laneways/'),
              ('Car parks and roads', 'Vehicle counts by type, plus loitering and intrusion alerts after hours.', '{R}industries/parks-and-streets/'),
              ('Concourses and forecourts', 'Crowd occupancy and heat maps at gates, with alerts for unattended items.', '{R}places/stadiums-and-venues/'),
              ('Pubs, bars and nightlife', 'Capacity counts, plus fall and violence alerts so staff can step in early.', '{R}industries/hospitality/'),
              ('Retail precincts', 'Footfall, heat maps and shopper demographics across an open-air mall or precinct.', '{R}industries/retail/')],
     'install': [('Mounting', 'Wall or pole, angled over the area, with the zoom and focus set remotely.'),
                 ('Power and network', 'One network cable (PoE+) for power and data, about 10&nbsp;W on average.'),
                 ('Coverage', 'A whole plaza, street or car park entry, tens of metres from one pole.'),
                 ('Rating', 'IP67 and IK10 against weather and vandalism, NEMA 4X against corrosion, -40 to +60&deg;C.'),
                 ('Integration', 'ONVIF and an open API, so the camera feeds the platform, your video management system, or both.'),
                 ('Commissioning', 'Features agreed with you at scoping, then count lines, zones and alerts set up on site and validated against a manual count.')],
     'privacy_h2': 'You choose the level of privacy.',
     'privacy': 'AI cameras are the second of our two options, and the level of privacy is yours to set. At one end, a camera counts only, with faces and bodies masked and no video leaving it. At the other, video, face detection with age and gender estimates, attributes and alerts are all switched on. We agree the features with you when we scope each site, and Place Performance does not use facial recognition. Where privacy comes first, our LiDAR and radar sensors capture no images at all.',
     'faqs': [('Can the AI cameras record or stream video?', 'Yes, if you choose. Video can go to your own systems, such as a recorder or video management system, to the Place Performance platform, or stay on the camera with up to 1&nbsp;TB of storage. It can also stay switched off, so only counts and alerts leave the camera.'),
              ('Can the cameras identify people?', 'Place Performance does not use facial recognition, so the cameras do not match faces to names. Where you enable them, cameras can capture face snapshots, estimate age and gender and record attributes such as clothing colour. You can also leave these off and mask faces and bodies.'),
              ('What alerts can the cameras raise?', 'Intrusion, entering or leaving a region, line crossing, loitering, objects left behind or removed, falls, violent behaviour, missing hard hats or hi-vis vests, and camera tampering. Each one is optional.'),
              ('Who decides which features are switched on?', 'You do. We agree the features for each camera when we scope the site, and they can be changed later as your needs change.'),
              ('Can it count vehicles by type?', 'Yes. The camera recognises bicycles, e-scooters, motorcycles, cars, buses and trucks, so mixed streets and car park entries can be broken down by mode.'),
              ('Does it work at night?', 'Yes. Infrared illumination reaches up to 65&nbsp;m, so the camera keeps counting after dark.'),
              ('How accurate is AI camera counting?', 'Accuracy depends on mounting height, angle and how busy the scene is, so every camera is validated against a manual count on site rather than quoted from a brochure.'),
              ('When would you choose a camera over LiDAR or radar?', 'When a site is too wide or exposed for an overhead sensor, when you need vehicle types, or when you want security, safety, demographics or video as well as counts. Where privacy matters most, LiDAR and radar remain the better choice.')]},
]
for _t in TECH_PAGES:
    tech_page(_t)

# ---------------- Hardware by job (/sensors/<job>/) ----------------
# Written for the job to be done. Brand and model searches belong to the ITESA site.
def job_page(j):
    crumbs = [('Home', '{R}'), ('Sensors &amp; cameras', '{R}sensors/'), (j['name'], None)]
    hero = page_hero('Hardware', j['h1'], j['lead'],
                     j.get('visual', ''), crumbs).replace('class="hero page-hero"', 'class="hero page-hero hero-plain"').replace('href="{R}contact/">Book a demo', 'href="{R}talk-to-us/">Contact us')
    parts = ([head(*j['gear_head']) + gear(j['gear'], j.get('gear_cols', 3))] if j.get('gear') else []) + [
             head(*j['why']) + cards(j['why_cards']),
             head(*j['how']) + '<ol class="steps-list steps-wide reveal">%s</ol>' % ''.join('<li><b>%s</b> %s</li>' % s for s in j['steps']),
             head(*j['fit']) + '<div class="fgrid fgrid-3 reveal">' + ''.join(_hw_list(a, b) for a, b in j['lists']) + '</div>',
             ] + ([j['extra']] if j.get('extra') else []) + [
             head('Related hardware', 'Often used alongside.') + cards(j['related'])]
    body = hero + ''.join(section(x, 'sec-tint' if i % 2 else '') for i, x in enumerate(parts))
    page('sensors/' + j['slug'], j['title'], j['desc'], body, j['faqs'],
         [('Home', ''), ('Sensors & cameras', 'sensors/'), (j['name'], 'sensors/%s/' % j['slug'])],
         service=j['service'], nav_key='hardware')


JOB_PAGES = [
    {'gear_head': ('The hardware', 'Three shapes, one job.', 'All three look down on the doorway and count in both directions.'),
     'gear': [('3d-counter', 'White 3D people counter mounted on a ceiling', 'Standard counter', 'For main entrances at libraries, shops and venues.', None),
              ('compact-counter', 'Small white oval 3D people counter', 'Compact counter', 'A small unit that can also watch several zones in a room.', None),
              ('outdoor-counter', 'Black outdoor 3D people counter', 'Outdoor counter', 'For porches, gates and other outdoor entrances.', None)],
     'slug': '3d-people-counters', 'name': '3D people counters',
     'title': '3D people counters for busy entrances | Place Performance',
     'desc': 'How 3D people counters keep door counts right when people arrive in groups, push prams or walk both ways at once, and what your doorway needs before one is fitted.',
     'service': '3D people counter supply and installation',
     'h1': '3D people counters for busy doorways.',
     'lead': 'Doors are hard to count well. Groups walk in side by side, people turn back, and staff pass through all day. An overhead 3D counter sees depth as well as movement, so each person is counted once, in the right direction.',
     'visual': '<div class="shot-card"><img src="{R}assets/hardware/sensor-3d.jpg" alt="Overhead 3D people counter in a white housing"></div>',
     'why': ('The problem', 'Why simple door counters get it wrong.', 'A beam across a doorway only knows that something broke it. That is fine for a quiet side door, but not for a main entrance.'),
     'why_cards': [('Two people, one count', 'Friends walking shoulder to shoulder break a beam once. Seen from above in 3D, they are two separate people.'),
                   ('In or out?', 'Without direction you cannot work out how many people are still inside. A 3D counter follows each path across a line, so arrivals and departures stay separate.'),
                   ('Staff in the numbers', 'On a small site, staff going back and forth can swamp the visitor count. Some models can leave staff out, which we set up if you need it.')],
     'how': ('How it works', 'Two lenses, one depth picture.', 'Like a pair of eyes, two lenses set slightly apart see the doorway from different angles. The counter compares the two views to judge height and distance.'),
     'steps': [('Look down.', 'The counter sits on the ceiling above the threshold, where people overlap least.'),
               ('Find each person.', 'It uses height and shape to pick out individuals, even in a group.'),
               ('Follow the path.', 'Each person is tracked until they cross the count line, in or out.'),
               ('Send the number.', 'The count goes to Place Performance, where doors add up to live occupancy for the building.')],
     'fit': ('Your doorway', 'What we check before choosing a model.'),
     'lists': [('Works well for', ['Library, campus and civic building entrances', 'Shops, venues and shopping centre doors', 'Rooms and areas split into counting zones', 'Covered outdoor entries, with an outdoor model']),
               ('We measure on site', ['Ceiling height above the door', 'Width of the opening', 'Glare, shadow and changing light', 'The nearest network point']),
               ('Good to know', ['Up to 99.8% accuracy is the manufacturer figure. We check yours against a manual count', 'Several units can be joined to cover one wide entrance', 'It uses lenses, so it is a type of camera. We agree the privacy settings with you'])],
     'related': [('Existing cameras', 'Add counting to camera views you already have.', '{R}sensors/existing-cameras/'),
                 ('Building sensors', 'Know when a room gets hot or a door is left open.', '{R}sensors/building-sensors/'),
                 ('How accurate are people counters?', 'What affects a count, and how to test one.', '{R}guides/how-accurate-are-people-counters/')],
     'faqs': [('How many 3D counters does one entrance need?', 'Often one for a standard doorway. A wide or open entrance may need several, joined so that nobody is counted twice. The site survey confirms the number.'),
              ('Can children be counted separately from adults?', 'Some models can split adults and children by height. Tell us early if you need it, because it affects which counter we choose.'),
              ('Is a 3D counter a camera?', 'It uses two lenses to judge depth, so yes, it is a type of camera, although its job is counting. If you need a device that captures no images at all, choose <a href="{R}sensors/lidar/">LiDAR</a> or <a href="{R}sensors/radar/">radar</a>.'),
              ('What happens if a counter stops reporting?', 'We monitor device health, so a silent counter is noticed and followed up rather than leaving a gap you find at the end of the month.')]},

    {'visual': '<div class="shot-card"><img src="{R}assets/hardware/dome-camera.jpg" alt="Dome camera beside a black box-style camera"></div>',
     'gear_head': ('The hardware', 'The two boxes that do the counting.'), 'gear_cols': 2,
     'gear': [('ai-unit', 'White wall or ceiling mounted AI unit', 'AI unit', 'Compact, with processing on site. Mounts on a wall or ceiling.', None),
              ('smart-recorder', 'Black smart video recorder', 'Smart recorder', 'Recording and analytics together, for sites with many cameras.', None)],
     'slug': 'existing-cameras', 'name': 'Counting with existing cameras',
     'title': 'Count people with your existing CCTV cameras | Place Performance',
     'desc': 'Already have security cameras? A small on-site AI unit or a smart recorder can turn suitable camera views into people counts. See which cameras work and which do not.',
     'service': 'People counting using existing CCTV cameras',
     'h1': 'Count people with the cameras you already have.',
     'lead': 'If your site already has network cameras, you may not need a new device at every door. We can add an on-site AI unit or a smart recorder that reads suitable camera views and turns them into counts.',
     'why': ('Two ways to do it', 'Add a unit, or replace the recorder.', 'Which one suits depends on how old your camera system is and whether the recorder is due for renewal.'),
     'why_cards': [('Add an AI unit', 'A compact box joins your camera network and analyses the video on site. Your cameras and recorder stay as they are.'),
                   ('Move to a smart recorder', 'One recorder stores the footage and runs the analytics. It makes sense when you have many cameras or an ageing recorder.'),
                   ('Fill the gaps', 'Where no camera has a usable view, we add a dome, fisheye or car park camera, or a dedicated counter at the door.')],
     'how': ('How we do it', 'Check the views first, then decide.', 'Security cameras are placed to see faces and incidents, not to count. So we start by finding out which views are good enough.'),
     'steps': [('Review.', 'You share your camera list and sample views. We look at angle, height, light and network access.'),
               ('Sort.', 'We tell you which cameras can count, which need moving and which will not work.'),
               ('Connect.', 'We install the unit or recorder with your IT team and draw the count lines.'),
               ('Prove it.', 'We compare each view with a manual count before its numbers are used in reports.')],
     'fit': ('Will it work?', 'An honest look at your camera views.'),
     'lists': [('Usually suitable', ['Steep views looking down on a doorway', 'Steady lighting and a clear floor area', 'Network cameras we can reach on site']),
               ('Usually not suitable', ['Low, flat views where people hide each other', 'Strong backlight from glass doors', 'Older analogue cameras without a network feed']),
               ('Questions for your IT team', ['Who manages the camera network?', 'Where can a small unit or recorder be installed?', 'How long is footage kept, and who can see it?'])],
     'related': [('AI cameras', 'New cameras with counting and alerts built in.', '{R}sensors/ai-cameras/'),
                 ('3D people counters', 'The better choice where a door count really matters.', '{R}sensors/3d-people-counters/'),
                 ('Privacy by design', 'How we approach privacy when cameras are involved.', '{R}privacy-by-design/')],
     'faqs': [('Can any CCTV camera count people?', 'No. The camera must be on a network we can reach and have a clear enough view. We check each one before recommending this option.'),
              ('Is it as accurate as a dedicated counter?', 'Usually not at a busy door, because the camera was positioned for security. It can still work well for trends, quieter entrances and open areas. We test each view against a manual count.'),
              ('Do we have to replace our recorder?', 'Not always. An AI unit can work beside your current recorder. A smart recorder is an option when yours is due for replacement.'),
              ('Does using CCTV for counting change our privacy obligations?', 'It may. You would be using footage for a new purpose, so check your privacy policy, signage and retention rules first. We can explain exactly what the system processes and stores.')]},

    {'gear_head': ('The hardware', 'Two towers, folded and ready to move.'), 'gear_cols': 2,
     'gear': [('compact-tower', 'Compact sensor tower, folded and standing on its tripod', 'Compact tower', 'About 9 kg and up to about 3 m tall. One person can carry it.', None),
              ('tall-tower', 'Two tall sensor towers on wheeled bases', 'Tall tower', 'Up to about 5 m, on wheels, with solar-assisted charging.', None)],
     'slug': 'portable-counting', 'name': 'Portable counting towers',
     'title': 'Temporary people counting without mains power | Place Performance',
     'desc': 'Measure an event, a trial street closure or a remote path without digging or cabling. Portable battery towers put counting sensors at the right height, then move to the next site.',
     'service': 'Temporary and off-grid people counting',
     'h1': 'Temporary counting, with no power or pole needed.',
     'lead': 'Some questions only need an answer for a weekend, or for a season. A portable tower holds the sensor at the right height and runs it from batteries, so you can measure a place without digging, cabling or asking to use someone else\'s pole.',
     'visual': '<div class="shot-card"><img src="{R}assets/field/festival-tripod.jpg" alt="Counting sensor on a tripod beside a festival entry path"></div>',
     'why': ('When it helps', 'Measure before you commit.', 'Permanent equipment is hard to justify until you know a place is worth measuring. Temporary counting gives you that evidence.'),
     'why_cards': [('Events', 'Count each gate, see how many people are on site now and finish with attendance figures for sponsors and funding reports.'),
                   ('Before and after', 'Measure a street before a closure, upgrade or activation, then again afterwards, using the same method both times.'),
                   ('Choosing a permanent site', 'Try two or three locations along a path before deciding where a fixed counter should go.')],
     'how': ('How a deployment runs', 'From a map to a set of numbers.', 'You tell us the place, the dates and the question. We plan the rest around them.'),
     'steps': [('Plan the points.', 'We mark entries, paths and pinch points on a site map and agree what counts as an arrival.'),
               ('Set up.', 'Towers go up without trenching or fixed foundations, and we test the sensors before the period starts.'),
               ('Watch it live.', 'Counts appear in Place Performance while the event or trial is running.'),
               ('Pack up and report.', 'The towers leave and you keep the data, ready to compare with the next one.')],
     'fit': ('Choosing a tower', 'Height and running time decide it.'),
     'lists': [('Compact tower', ['Reaches about 3 m', 'Weighs about 9 kg, so one person can carry it', 'Suits gates, footpaths and short events']),
               ('Tall tower', ['Reaches about 5 m', 'Larger battery capacity, topped up by solar', 'Suits open areas, remote paths and longer stays']),
               ('What affects battery life', ['Which sensor is fitted. Radar uses far less power than a camera', 'How many devices share the tower', 'Running time ranges from a few hours to several days, so we size it for your dates'])],
     'related': [('Radar', 'The low-power sensor we often pair with a tower.', '{R}sensors/radar/'),
                 ('People counting for events', 'How to plan counting for a festival or show.', '{R}guides/people-counting-for-events/'),
                 ('Counting people outdoors', 'What weather, light and distance do to a count.', '{R}guides/counting-people-outdoors/')],
     'faqs': [('How long should a temporary count run?', 'Long enough to cover the pattern you care about. For a street or path, include at least one full week, so weekdays and weekends are both covered. For an event, start before the gates open.'),
              ('Do we need council approval to place a tower?', 'You may, if it stands on public land. Check with the land owner early. We can provide the tower details they ask for.'),
              ('Can a tower stay out overnight?', 'Yes, where the site is suitable. We consider wind, vehicles, public access and security when choosing the position.'),
              ('Can the same towers be used at several events?', 'Yes. They are designed to be moved, so one set can cover a calendar of events and give you comparable figures.')]},

    {'visual': '<div class="shot-card"><img src="{R}assets/hardware/building-sensors.jpg" alt="Wireless temperature sensor and wireless door contact sensor"></div>',
     'slug': 'building-sensors', 'name': 'Building sensors',
     'title': 'Wireless building sensors: climate, doors, leaks | Place Performance',
     'desc': 'Small battery sensors that report room temperature, open doors, water leaks and meter readings. See how they work alongside people counting to explain how a building is used.',
     'service': 'Wireless building monitoring sensors',
     'h1': 'Know what the building is doing, as well as who is in it.',
     'lead': 'People counts tell you how busy a building is. Small wireless sensors tell you what is happening around those people: whether a room is too warm, a door has been left open or a pipe is leaking.',
     'why': ('Better together', 'Counts explain the readings.', 'On its own, a temperature is only a number. Next to occupancy, it helps you decide what to do.'),
     'why_cards': [('Comfort', 'Is the reading room warm because it is full, or because the air conditioning is struggling when it is empty?'),
                   ('Energy and water', 'Compare meter use with the number of people in the building, and look for use when nobody is there.'),
                   ('Fewer surprises', 'Get an alert about a leak in a plant room or an open back door without waiting for someone to walk past.')],
     'how': ('How it works', 'Long range, low power, little cabling.', 'The sensors use LoRaWAN, a wireless network made for small devices that send short messages. It does not use your Wi-Fi.'),
     'steps': [('Pick the points.', 'We walk the building with you and list the rooms, doors, pipes and meters worth watching.'),
               ('Place a gateway.', 'A gateway collects the messages from sensors around the building. Larger sites may need more than one.'),
               ('Fit the sensors.', 'Each one runs on its own battery, so there is no power cable to run to it.'),
               ('Set the limits.', 'You decide what is normal and who hears about it when a reading is not. We agree where the readings go, including your own building system.')],
     'fit': ('What you can monitor', 'Start with the problem that costs you most.'),
     'lists': [('Rooms and storage', ['Temperature', 'Humidity', 'Alerts above or below a set level']),
               ('Doors and leaks', ['Doors, windows, gates and cabinets', 'Leaks at one point, along a pipe or across a floor area']),
               ('Meters', ['Water, gas and electricity meters that have a pulse output', 'Readings without a monthly walk around'])],
     'related': [('3D people counters', 'The occupancy figures that give readings their context.', '{R}sensors/3d-people-counters/'),
                 ('Buildings and property', 'Running a building around how it is really used.', '{R}industries/buildings/'),
                 ('Occupancy analytics', 'What it is, and what it can tell you.', '{R}guides/what-is-occupancy-analytics/')],
     'faqs': [('Do building sensors use our Wi-Fi?', 'No. They talk to their own gateway. The gateway needs power and a way to reach the internet, which we plan with your IT team.'),
              ('Will they work through walls and between floors?', 'Usually. LoRaWAN is designed for range, but thick concrete and basements reduce it. We test the signal before settling on the gateway position.'),
              ('Can our existing meters be read?', 'Often, if the meter has a pulse output. Send us the make and model or a photo and we can check.'),
              ('Can we have building sensors without people counting?', 'Yes, but they are most useful together, because occupancy explains many of the changes you see.')]},

    {'visual': '<div class="shot-card"><img src="{R}assets/hardware/light-tower-large.jpg" alt="Large battery light tower with six LED heads"></div>',
     'gear_head': ('The hardware', 'Smaller lights for paths, exits and crews.'),
     'gear': [('light-tower-mid', 'Mid-size battery light tower folded on its wheels', 'Mid-size light tower', 'Folds down and rolls into place.', None),
              ('work-light', 'Portable work light, folded and standing on its tripod', 'Directional work light', 'Points light where a crew is working.', None),
              ('work-light-360', 'Portable all-round light on a tripod', 'All-round light', 'Spreads light evenly around a stall or meeting point.', None)],
     'slug': 'event-lighting', 'name': 'Event lighting and power',
     'title': 'Battery event lighting without a generator | Place Performance',
     'desc': 'Plan safe lighting for night markets, carols and concerts with quiet battery light towers, and use live crowd counts to see which areas need light the most.',
     'service': 'Battery event lighting',
     'h1': 'Light the event, and see where the crowd goes.',
     'lead': 'After dark, people need to see the path, the exit and each other. We supply battery light towers and work lights with no engine running, alongside the counting that shows which areas are busy and when they empty.',
     'why': ('Plan them together', 'Lighting and counting answer the same question.', 'Both depend on where people will be. Planning them as one job means one site plan and one team.'),
     'why_cards': [('Light the busy routes', 'Counts from last time show which gates and paths carried the crowd, so lights go where they matter.'),
                   ('Know when to pack down', 'Live occupancy shows when an area has cleared, so nobody switches off a light people still need.'),
                   ('Share the batteries', 'Our sensor towers and many of the lights use the same type of battery pack, which means less equipment to charge and carry.')],
     'how': ('Planning the lighting', 'Work backwards from the last person leaving.', 'The hours after the show matter as much as the show itself. That is when tired people walk back to cars and crews start work.'),
     'steps': [('Mark the dark spots.', 'Go through the site plan for steps, crossings, toilets, car parks and work areas.'),
               ('Match the light.', 'Large open areas need a tall tower. A path or a stall needs something smaller.'),
               ('Size the batteries.', 'We work from your actual hours, including set-up and pack-down, and allow for spares.'),
               ('Hand over.', 'Your crew can run the lights after a short briefing, or we can set them up for you.')],
     'fit': ('The equipment', 'Three sizes for most sites.'),
     'lists': [('Large light tower', ['Mast up to 6 m', 'Up to 105,000 lumens', 'For car parks and big open areas']),
               ('Mid-size light tower', ['Mast up to 5.3 m', 'Up to 65,000 lumens on external power', 'For entries, exits and back of house']),
               ('Portable work lights', ['Reach just over 3 m', 'Directional or all-round light', 'For stalls, paths and crews at work'])],
     'extra': head('Event power', 'Battery power for stalls and ticketing is on the way.', 'We are preparing portable battery power for the smaller loads that often keep a generator running, such as food stalls, ticket desks and small sound systems. It is not available yet. If you have an event coming up, tell us what you run from a generator now and we will let you know when it is ready.') + '<p><a class="link-arrow" href="{R}talk-to-us/">Tell us what you need to power</a></p>',
     'related': [('Portable counting towers', 'Live attendance from a battery tower at each gate.', '{R}sensors/portable-counting/'),
                 ('People counting for events', 'How to plan counting for a festival or show.', '{R}guides/people-counting-for-events/'),
                 ('Exhibitions and events', 'What organisers learn from visitor numbers.', '{R}places/exhibitions/')],
     'faqs': [('How long will the lights stay on?', 'It depends on brightness and the number of batteries. Running at full output uses them much faster. Tell us your hours and we will size the batteries, with spares to swap if needed.'),
              ('Will the lights disturb nearby homes?', 'There is no engine, so generator noise is not an issue. Glare still can be, so we consider the direction and height of each light near houses.'),
              ('Can we get lighting without counting?', 'Yes. You can have lighting on its own, counting on its own or both.'),
              ('Can we hire the lights, or do we have to buy them?', 'Either. Hiring usually suits a one-off event, while buying can make sense if you run events all year.')]},
]
for _j in JOB_PAGES:
    job_page(_j)

# ---------------- FAQ hub ----------------
ALL_GROUPS = [('General', HOME_FAQS), ('Platform &amp; hardware', PLATFORM_FAQS), ('Real time &amp; alerts', REALTIME_FAQS), ('AI &amp; forecasting', AI_FAQS),
              ('Plans &amp; pricing', PLANS_FAQS), ('Privacy', PRIVACY_FAQS)]
faq_hub = page_hero('FAQ', 'Questions &amp; answers.', 'Everything you need to know about people counting, occupancy monitoring, space utilisation and AI insights with Place Performance.', '', [('Home', '{R}'), ('FAQ', None)], ctas=False)
for g, items in ALL_GROUPS:
    faq_hub += section('<div class="faq-group"><h2>%s</h2><div class="faq">%s</div></div>' % (g, ''.join(
        '<details class="qa"><summary><h3>%s</h3><i></i></summary><div class="qa-a"><p>%s</p></div></details>' % (q, a) for q, a in items)), 'sec-faq sec-compact')
page('faq', 'People counting & occupancy FAQ | Place Performance',
     'Answers to common questions about Place Performance: hardware, installation, privacy, real-time occupancy, alerts, forecasting, AI, plans and pricing.',
     faq_hub, [qa for _, items in ALL_GROUPS for qa in items], [('Home', ''), ('FAQ', 'faq/')])

exec(open(os.path.join(HERE, 'content_guides.py'), encoding='utf-8').read())
exec(open(os.path.join(HERE, 'content_places.py'), encoding='utf-8').read())

# ---------------- Compare: people counting systems in Australia ----------------
PROD_COLS = ['Place Performance', 'FootfallCam', 'Skyfii', 'V-Count']
PROD_ROWS = [
    ('Based in', 'Australia', 'United Kingdom', 'Australia (ASX:SKF)', 'Turkey'),
    ('How you buy and install', 'One local Australian team: survey, supply, install and support', 'Hardware brand, installed through authorised resellers', 'Analytics platform, direct and through partners', 'Hardware and platform, through partners and resellers'),
    ('Sensing technology', 'LiDAR, radar, AI cameras and specialist sensors, matched per site', '3D stereo-vision sensors', 'Camera, 3D, Wi-Fi and vehicle sensing', '3D stereo-vision sensors'),
    ('Indoor and outdoor', 'Both, including cyclists and vehicles', 'Primarily indoor', 'Both', 'Primarily indoor'),
    ('Anonymous, on-device counting', 'Yes, with LiDAR and radar sensors', 'Yes, with 3D sensors', 'Varies by sensor type', 'Yes, with 3D sensors'),
    ('Platform', 'Real time, forecasting and an AI assistant', 'Analytics software', 'Analytics platform', 'Analytics software'),
    ('Main focus', 'Councils, public realm and property across Australia', 'Retail and public venues', 'Venues, retail and public spaces', 'Retail'),
]
prod_table = '<div class="cmp-wrap reveal"><table class="cmp cmp-text"><thead><tr><th>What to compare</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (
    ''.join('<th>%s</th>' % c for c in PROD_COLS),
    ''.join('<tr><td>%s</td>%s</tr>' % (r[0], ''.join('<td>%s</td>' % x for x in r[1:])) for r in PROD_ROWS))
cmp_note = '<p class="muted cmp-note">This comparison reflects publicly available information at the time of writing and is shared in good faith to help you shortlist. Vendors update their products often, so confirm current details directly with each supplier. FootfallCam, Skyfii and V-Count are trademarks of their respective owners.</p>'
compare_body = (
    page_hero('Compare', 'Choosing a people counting system in Australia',
              'People counting is sold three ways: one local partner that does it end to end, an overseas hardware brand installed through a reseller, or do-it-yourself analytics added to existing cameras. Here is how they differ, and where Place Performance fits.',
              '', [('Home', '{R}'), ('Compare', None)]) +
    section(head('Three ways places get counted', 'Choose the model before you choose a product.') + cards([
        ('End-to-end local partner', 'One Australian team surveys the site, supplies and installs the sensors, runs the platform and supports it. Fewer handoffs and clear accountability. This is how Place Performance works.'),
        ('Overseas hardware and a reseller', 'A global sensor brand bought and installed through a local reseller, with analytics from the vendor. Proven hardware, but the hardware, installation, software and support can sit with different parties.'),
        ('DIY camera analytics', 'Counting software added to existing CCTV. Low upfront cost, but accuracy, privacy and outdoor coverage depend on cameras that were never meant for counting.'),
    ])) +
    section(head('How Place Performance compares', 'Place Performance next to three widely used people counting products.') + prod_table + cmp_note, 'sec-tint') +
    section(head('Compare', 'Comparing a specific product or vendor?') + '<div class="prose"><p>If you are weighing up a global hardware brand or an Australian analytics platform, the real question is usually not the sensor on its own, but who takes responsibility for the whole system once it is live. Place Performance is the single Australian partner for the sensor, the installation, the platform and the support, with the right sensing technology chosen per site and anonymous counting by design. See ' + L('hardware', 'the sensors we use') + ' and ' + L('privacy', 'how privacy works') + '.</p></div>') +
    section(head('Why Place Performance', 'Built for Australian places.') + cards([
        ('One partner, locally', 'Survey, supply, install, calibrate, platform and support from a single Australian team.'),
        ('Privacy you choose', 'LiDAR and radar sensors count on the device with no images and no personal data. AI cameras add video and demographics where you want them.'),
        ('The right sensor per site', 'LiDAR, radar or specialist sensors, chosen for indoor, outdoor, crowds or single events.'),
        ('Public realm and public sector', 'Councils, universities, government and property teams, across Australian conditions.'),
        ('Real time to forecast', 'Live occupancy and alerts through to reporting, forecasting, scenarios and an AI assistant.'),
        ('Built to grow', 'Start with one site and a few devices, prove value, then scale without replacing hardware.'),
    ]), 'sec-tint')
)
COMPARE_FAQS = [
    ('What is the best people counting system in Australia?', 'The best system depends on where you are counting and who will run it. For most Australian organisations the deciding factor is not the sensor alone but whether one local partner takes responsibility for the hardware, installation, platform and support. Place Performance provides all four as a single Australian team, with the right sensing technology chosen per site and anonymous counting by design.'),
    ('Is there an Australian alternative to overseas people counting brands?', 'Yes. Many people counting products are overseas hardware brands installed through third-party resellers. Place Performance is an end-to-end Australian alternative: one team surveys, supplies, installs, calibrates, runs the platform and supports it, indoors and outdoors.'),
    ('Do I need cameras to count people?', 'No. Most Place Performance sites count with LiDAR and radar, which use depth and movement rather than recognisable images. Where a wide area or mixed people and vehicle traffic suits a camera better, we offer AI cameras, which can also add video, demographics, and safety and security alerts if you choose.'),
    ('What is the difference between LiDAR and camera people counting?', 'LiDAR and depth sensors map a space in three dimensions with pulses of light and count people by shape and movement, not by their faces. They work in any light, including darkness, and do not capture recognisable images, which suits privacy-sensitive places. Camera counting relies on the image itself, which raises privacy and lighting considerations.'),
    ('How accurate is people counting?', 'Accuracy depends on the sensor and on how well it is installed and calibrated. Place Performance uses high-accuracy sensing that is validated on site during commissioning, with continuous device health monitoring so counts stay reliable.'),
]
page('compare', 'People counting systems in Australia: how to choose | Place Performance',
     'How to choose a people counting system in Australia: an end-to-end local partner versus overseas hardware and DIY camera analytics, compared. Anonymous, accurate counting indoors and outdoors.',
     compare_body, COMPARE_FAQS, [('Home', ''), ('Compare', 'compare/')],
     service='People counting systems in Australia', audience='Australian organisations comparing people counting systems')

# ---------------- Glossary ----------------
GLOSSARY = [
    ('People counting', 'people-counting', 'People counting is the automated measurement of how many people enter, leave or occupy a space, using sensors instead of manual tallies. Modern systems count anonymously, without identifying anyone.'),
    ('Footfall', 'footfall', 'Footfall is the number of people who visit a place over a period of time, such as a store, centre or street. Footfall analytics turns those counts into trends by entrance, hour, day and zone.'),
    ('Occupancy analytics', 'occupancy-analytics', 'Occupancy analytics measures how many people are in a space at a given moment and over time, so teams can manage capacity, safety, cleaning, energy and staffing against real demand.'),
    ('Live occupancy', 'live-occupancy', 'Live occupancy is the number of people currently inside a space, updated in near real time. It is often shown against a capacity limit, with alerts as the limit approaches.'),
    ('Dwell time', 'dwell-time', 'Dwell time is how long people stay in a place or a particular zone. It helps separate a busy area that holds attention from one that people simply pass through.'),
    ('Space utilisation', 'space-utilisation', 'Space utilisation is how much a room, floor or building is actually used compared with its capacity, measured over time. It guides consolidation, scheduling and investment decisions.'),
    ('Pedestrian counting', 'pedestrian-counting', 'Pedestrian counting measures how many people move along a street, path or public space, often outdoors and sometimes alongside cyclist and vehicle counts, to inform planning and investment.'),
    ('Heat map', 'heat-map', 'In place analytics, a heat map shows where people concentrate within a space, so teams can see which zones, displays or routes attract and hold attention.'),
    ('Crowd capacity monitoring', 'crowd-capacity', 'Crowd capacity monitoring tracks live occupancy against a safe or licensed limit for a venue or zone, with alerts before the limit is reached, to protect safety and experience.'),
    ('Anonymous counting', 'anonymous-counting', 'Anonymous counting measures people without identifying them. Counting is processed on the device using shape, depth or movement, so no images or personal information leave the sensor.'),
    ('LiDAR people counting', 'lidar', 'LiDAR people counting maps a space in three dimensions with pulses of light and counts people by shape and movement rather than by their faces. It works in any light and does not capture recognisable images.'),
    ('AI camera counting', 'ai-camera', 'AI camera counting uses deep-learning analytics running on the camera itself to detect, classify and count people and vehicles across count lines and within zones. The same camera can also provide video, heat maps, demographic estimates and safety and security alerts, with each feature switched on or off to suit the site.'),
    ('Conversion rate', 'conversion-rate', 'In retail analytics, conversion rate is the share of visitors who make a purchase, found by combining footfall with sales data. It shows whether visitation is turning into results.'),
]
gloss_html = '<div class="glossary prose reveal">' + ''.join('<h3 id="%s">%s</h3><p>%s</p>' % (s, t, d) for t, s, d in GLOSSARY) + '</div>'
glossary_body = (
    page_hero('Glossary', 'People counting and place analytics, defined',
              'Plain-English definitions of the terms used across people counting, footfall and occupancy analytics.',
              '', [('Home', '{R}'), ('Glossary', None)], ctas=False) +
    section(gloss_html)
)
GLOSSARY_FAQS = [
    ('What is people counting?', GLOSSARY[0][2]),
    ('What is footfall?', GLOSSARY[1][2]),
    ('What is occupancy analytics?', GLOSSARY[2][2]),
    ('What is dwell time?', GLOSSARY[4][2]),
    ('What is space utilisation?', GLOSSARY[5][2]),
    ('What is anonymous people counting?', GLOSSARY[9][2]),
]
GLOSSARY_SCHEMA = {
    '@type': 'DefinedTermSet', '@id': BASE + 'glossary/#terms',
    'name': 'People counting and place analytics glossary', 'url': BASE + 'glossary/',
    'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': t, 'description': d,
                        'url': BASE + 'glossary/#' + s, 'inDefinedTermSet': {'@id': BASE + 'glossary/#terms'}}
                       for t, s, d in GLOSSARY],
}
page('glossary', 'People counting glossary: footfall, occupancy and more | Place Performance',
     'Plain-English definitions of people counting and place analytics terms: footfall, occupancy, dwell time, space utilisation, pedestrian counting, anonymous counting and more.',
     glossary_body, GLOSSARY_FAQS, [('Home', ''), ('Glossary', 'glossary/')], schema=GLOSSARY_SCHEMA)


# ---------------- Guides (explainer articles + hub) ----------------
def article(slug, eyebrow, h1, lead, blocks, related, faqs, title, desc):
    art = ''.join(('<h2>%s</h2>' % h if h else '') + '<p>%s</p>' % p for h, p in blocks)
    aside = '<aside class="guide-aside"><p class="eyebrow">Related pages</p>' + ''.join(
        '<a href="{R}%s"><b>%s</b><span>%s</span></a>' % r for r in related) + '</aside>'
    prose = section('<div class="guide reveal"><article class="prose">%s</article>%s</div>' % (art, aside))
    body = page_hero(eyebrow, h1, lead, '', [('Home', '{R}'), ('Guides', '{R}guides/'), (h1, None)], ctas=False) + prose
    page('guides/' + slug, title, desc, body, faqs,
         [('Home', ''), ('Guides', 'guides/'), (h1, 'guides/' + slug + '/')], service=None, nav_key='guides')


article('how-people-counting-works', 'Guide', 'How people counting works',
        'From the sensor on the wall to the number on your dashboard, here is how modern, anonymous people counting actually works.',
        [('', 'People counting replaces manual clickers and guesswork with sensors that measure how many people enter, leave and occupy a space. The best systems do this anonymously, counting people as shapes in motion rather than recording who they are.'),
         ('Counting happens on the device', 'Each sensor processes what it sees on the spot. It detects a person, follows their movement across a line or through a zone, and adds to a count. Only the anonymous numbers leave the device, so no images or personal information are sent anywhere.'),
         ('Shapes and movement, not faces', 'Depth and movement sensing recognises the shape of a person and the direction they travel. Because it does not rely on recognisable images, it avoids the privacy and lighting problems of camera-based approaches and keeps working in the dark.'),
         ('From count to dashboard in seconds', 'Counts are sent to the platform over a single network or mobile connection and appear within seconds. From there they become live occupancy, peak periods, dwell time, heat maps and trends, with alerts when a space approaches a limit.'),
         ('Indoors, outdoors and in any light', 'Different sites need different sensing. Overhead depth sensors suit entrances and indoor zones, while all-weather sensors count people, cyclists and vehicles outdoors, including temporary and single-event deployments on battery and mobile data.'),
         ('Keeping the numbers reliable', 'Accuracy comes from good placement and calibration during installation, then continuous device health monitoring so a sensor that goes quiet is flagged early. That is the difference between a count you report on and one you second-guess.')],
        [('compare/', 'Compare systems', 'How the three approaches differ'), ('sensors/', 'Sensors &amp; cameras', 'LiDAR, radar, AI cameras and the right sensor per site'), ('privacy-by-design/', 'Privacy by design', 'Why counting is anonymous'), ('glossary/', 'Glossary', 'Key terms defined')],
        [('Does people counting use cameras?', 'Not necessarily. Depth and movement sensors count people by shape without capturing recognisable images. Where a camera suits the site better, an AI camera counts on the device too, and can add video and demographics if you choose them.'),
         ('How does a people counter know direction?', 'Sensors track a person as they cross a line or move through a zone, so they record entries and exits separately and can measure flow between areas.'),
         ('How quickly does the data update?', 'Counts usually appear in the platform within a few seconds, which is what makes live occupancy and capacity alerts possible.')],
        'How people counting works | Place Performance',
        'How modern people counting works: anonymous on-device counting by shape and movement, real-time occupancy, and what keeps the numbers accurate, explained in plain English.')

article('lidar-vs-camera-people-counting', 'Guide', 'LiDAR vs camera people counting',
        'The main ways to count people differ on accuracy, privacy, light and the outdoors. Here is how to tell them apart.',
        [('', 'Most people counting uses one of a few sensing technologies. They are not equally good at every job, and the right choice depends on where you are counting and how much privacy matters.'),
         ('3D LiDAR and depth sensors', 'These map a space in three dimensions and count people by shape and height, not by their faces. They are highly accurate, work in any light including darkness, handle groups and tailgating well, and do not capture recognisable images, which suits privacy-sensitive places.'),
         ('Cameras and video analytics', 'Camera-based counting runs analytics on a video image. Counting software added to existing CCTV is inexpensive, but those cameras were never placed or tuned for counting, so accuracy depends on lighting and angle. Purpose-built AI cameras are different: they run deep learning on the camera itself, cover wide areas and long distances, tell people from vehicles and vehicle types apart, and count at night with infrared. Because any camera works from an image, it is not anonymous by default: you choose what it does, from counting-only with faces and bodies masked to full video and demographics.'),
         ('Radar and mmWave', 'Radar detects people and vehicles by their movement. It works outdoors in all weather, sees through rain and glare, and can run on battery, solar and mobile data, which makes it well suited to streets, parks, temporary sites and single events.'),
         ('Wi-Fi and device counting', 'Counting phones and Wi-Fi signals is cheap to deploy but estimates people indirectly. It misses anyone without a discoverable device and is affected by privacy controls in modern phones, so it is better for rough trends than exact counts.'),
         ('Which to choose', 'There is rarely a single best sensor. Indoor entrances and zones often suit overhead depth sensing, outdoor and mixed traffic suit radar, wide open areas with long sightlines can suit an AI camera, and the strongest deployments match the technology to each site. That is the approach Place Performance takes.')],
        [('sensors/', 'Sensors &amp; cameras', 'The sensors and how we choose them'), ('compare/', 'Compare systems', 'Approaches compared'), ('privacy-by-design/', 'Privacy by design', 'Anonymous counting'), ('glossary/', 'Glossary', 'Key terms defined')],
        [('Is LiDAR better than a camera for people counting?', 'At entrances and in privacy-sensitive spaces, LiDAR has clear advantages because it counts by shape rather than from a recognisable image and works in any light. Purpose-built AI cameras are stronger over wide areas and long distances and can recognise vehicle types, but because they work from an image they need privacy configuration. Retrofitted CCTV is cheapest but least reliable for counting.'),
         ('What counts people outdoors?', 'Radar and mmWave sensors are well suited to the outdoors. They work in all weather and can run on battery, solar and mobile data, so they suit streets, parks and temporary sites.'),
         ('Is Wi-Fi tracking accurate for counting people?', 'Wi-Fi counting estimates people indirectly from devices, misses anyone without a discoverable phone, and is affected by modern privacy controls, so it is better for rough trends than exact counts.')],
        'LiDAR vs camera people counting | Place Performance',
        'LiDAR, camera, radar and Wi-Fi people counting compared on accuracy, privacy, light and outdoor use, so you can match the right sensing technology to each site.')

article('how-accurate-are-people-counters', 'Guide', 'How accurate are people counters?',
        'Accuracy is the first question buyers ask. Here is what drives it, how it is measured, and how to keep counts reliable.',
        [('', 'A people counter is only useful if you trust the number. Good systems are accurate, but accuracy is not a single fixed figure. It depends on the sensor, the installation and how the system is looked after.'),
         ('What accuracy means', 'Accuracy is how closely the automated count matches the true number of people. Well-installed 3D and depth sensors commonly reach the high nineties in percentage terms, while simpler methods such as single beams or Wi-Fi estimates sit lower.'),
         ('What affects accuracy', 'Placement and field of view, calibration, how busy the space is, groups and tailgating, and lighting all affect the result. A sensor that is well chosen for the site and carefully commissioned will hold accuracy that a poorly placed one never reaches.'),
         ('How accuracy is measured', 'Accuracy is checked by comparing the sensor count against a known ground truth, usually a manual count over a set period, at the site itself. A figure proven in your own space matters far more than a number on a brochure.'),
         ('Keeping accuracy high over time', 'Counts drift if a sensor is knocked, obscured or goes offline. Continuous device health monitoring flags problems early, and periodic validation confirms the numbers are still right, so the data stays dependable long after installation.')],
        [('compare/', 'Compare systems', 'Approaches compared'), ('sensors/', 'Sensors &amp; cameras', 'The sensors and how we choose them'), ('platform/', 'Platform', 'From sensor to decision'), ('glossary/', 'Glossary', 'Key terms defined')],
        [('How accurate is people counting?', 'Accuracy depends on the sensor and on how well it is installed and calibrated. Well-installed 3D and depth sensors commonly reach the high nineties in percentage terms, validated against a manual count on site, with device health monitoring to keep them reliable.'),
         ('How is people counting accuracy tested?', 'By comparing the sensor count against a manual ground-truth count over a set period at the site itself, which proves accuracy in the real environment rather than in a lab.'),
         ('Why do people counts drift over time?', 'A sensor can be knocked, obscured or go offline. Continuous device health monitoring catches these early and periodic validation confirms the counts are still accurate.')],
        'How accurate are people counters? | Place Performance',
        'What drives people counting accuracy, how it is measured against a ground-truth count on site, and how device health monitoring keeps counts reliable over time.')

article('anonymous-people-counting-privacy', 'Guide', 'Anonymous people counting and privacy',
        'People counting measures how many, not who. Here is how modern sensors count without identifying anyone, and why that matters.',
        [('', 'Counting people and respecting their privacy are not in tension. Modern people counting is built to measure how many people are in a space, and never who they are.'),
         ('Counting bodies, not identities', 'Depth and movement sensors detect a person as a shape in motion and add to a count. They do not recognise faces, read features or match anyone to a record. The output is a number, not an identity.'),
         ('Processed on the device', 'Counting happens inside the sensor. Only anonymous totals leave it, so no images or personal information travel across the network or sit in a database to be lost or misused.'),
         ('What is never collected', 'No faces, no photographs, no names, no device identifiers and no personal information. There is nothing that could identify an individual, which is what makes the approach suitable for public and sensitive places.'),
         ('Why it matters', 'Councils, libraries, workplaces and retailers increasingly have to show that monitoring is proportionate and privacy-safe. Anonymous counting clears that bar, and often removes the need for the consent and data-handling that camera-based approaches require.'),
         ('A selling point, not a hurdle', 'Because it carries far fewer privacy concerns, anonymous counting is easier to deploy in community spaces, easier to explain to residents and staff, and easier to pass procurement.')],
        [('privacy-by-design/', 'Privacy by design', 'How anonymous counting works'), ('sensors/', 'Sensors &amp; cameras', 'The technology behind it'), ('glossary/', 'Glossary', 'Key terms defined'), ('compare/', 'Compare systems', 'Approaches compared')],
        [('Does people counting identify individuals?', 'No. People are counted as anonymous shapes and movement. No faces, images or personal information are captured, and counting is processed on the device.'),
         ('Is anonymous counting better for privacy than cameras?', 'Yes. Because no recognisable images are captured and nothing identifies an individual, it carries far fewer privacy concerns than camera-based approaches and is well suited to public spaces.'),
         ('Do we need signage or consent?', 'Requirements vary by site and jurisdiction, but because no personal information is collected, anonymous counting generally involves far lighter obligations than identifying methods. Confirm specifics with your own privacy adviser.')],
        'Anonymous people counting and privacy | Place Performance',
        'How anonymous people counting works: counting bodies not identities, processed on the device, with no faces, images or personal information collected, and why it suits public and sensitive places.')

article('people-counting-vs-wifi-tracking', 'Guide', 'People counting vs Wi-Fi tracking',
        'Counting people directly and estimating them from phone signals are not the same. Here is how they differ on accuracy and privacy.',
        [('', 'Two common ways to gauge how busy a space is are counting people directly with a sensor, and estimating them from the Wi-Fi and Bluetooth signals their phones give off. They produce very different numbers.'),
         ('How Wi-Fi tracking works', 'Wi-Fi and Bluetooth tracking listens for signals from nearby phones and estimates the number of people from them. It is cheap to deploy where access points already exist, but it counts devices, not people.'),
         ('How sensor counting works', 'A people counter detects each person directly as they cross a line or occupy a zone, and counts them on the device. It measures people, not the phones they happen to be carrying.'),
         ('Accuracy', 'Wi-Fi estimates miss anyone without a discoverable device, double-count people carrying several, and are increasingly affected by the privacy features in modern phones that randomise or hide signals. Direct sensor counting is far more accurate and consistent.'),
         ('Privacy', 'Wi-Fi tracking works from device identifiers, which are personal data and raise consent and handling questions. Anonymous sensor counting captures nothing that identifies a person.'),
         ('Which to choose', 'Wi-Fi tracking can be useful for rough, large-area trends on the cheap. For accurate, privacy-safe counts of actual people at entrances, zones and events, direct sensor counting is the stronger choice.')],
        [('sensors/', 'Sensors &amp; cameras', 'How we count people directly'), ('compare/', 'Compare systems', 'Approaches compared'), ('privacy-by-design/', 'Privacy by design', 'Anonymous counting'), ('glossary/', 'Glossary', 'Key terms defined')],
        [('Is Wi-Fi tracking accurate for counting people?', 'Not very. It counts devices rather than people, misses anyone without a discoverable phone, and is affected by modern privacy controls, so it is better for rough trends than exact counts.'),
         ('Is Wi-Fi tracking a privacy risk?', 'It works from device identifiers, which are personal data and raise consent and data-handling questions. Anonymous sensor counting avoids this because it captures nothing that identifies a person.'),
         ('Can you combine both?', 'They can be used together, but for accurate, privacy-safe counts at entrances, zones and events, direct sensor counting is the reliable source.')],
        'People counting vs Wi-Fi tracking | Place Performance',
        'People counting versus Wi-Fi tracking compared: counting people directly with a sensor versus estimating them from phone signals, on accuracy and privacy.')

article('counting-people-outdoors', 'Guide', 'Counting people outdoors',
        'Trails, streets, parks and events bring challenges that indoor counting does not. Here is how outdoor people counting works.',
        [('', 'Counting people outdoors is a different problem from counting them at an indoor doorway. There is weather, often no power or network, wide open spaces, and a mix of pedestrians, cyclists and vehicles to tell apart.'),
         ('Weather, power and connectivity', 'Outdoor sensors are weatherproof and can run on battery, solar and mobile data, so they work on remote trails, in reserves and at temporary sites where there is no fixed power or network.'),
         ('Radar for open spaces', 'Radar sensing suits the outdoors. It works in all weather, sees through rain and glare, covers a wide area from a single mount, and detects people, cyclists and vehicles by their movement, with direction and speed.'),
         ('AI cameras for wide areas', 'Where a plaza, street or car park entry is too large for one radar, an AI camera on a pole can frame the whole scene. It runs deep-learning analytics on the camera, counts across lines and zones, recognises vehicle types from bicycles and e-scooters to buses and trucks, and counts after dark with infrared. It needs a wired network and power, and can also provide video and safety alerts if you choose.'),
         ('People, cyclists and vehicles', 'On shared paths and streets, telling pedestrians, cyclists and vehicles apart matters. Multi-modal sensors separate them, which is what lets councils size shared paths and reduce conflict.'),
         ('Temporary and event deployments', 'Because outdoor units need no fixed infrastructure, they can be installed for a festival, market or works period and removed afterwards, with live data throughout.'),
         ('Accuracy outdoors', 'Open-air counting can undercount, especially in crowds, so accuracy comes from choosing the right sensor for the site and calibrating against manual counts, rather than quoting a single headline figure.')],
        [('sensors/', 'Sensors &amp; cameras', 'LiDAR, radar, AI cameras and the right sensor'), ('industries/parks-and-streets/', 'Parks, trails and streets', 'Outdoor counting in practice'), ('deployments/trails-and-reserves/', 'Trails and reserves', 'A real deployment'), ('glossary/', 'Glossary', 'Key terms defined')],
        [('How do you count people where there is no power or internet?', 'Outdoor counters run on battery, solar and mobile data, so they work on remote trails, in reserves and at temporary sites with no fixed power or network.'),
         ('Can you tell pedestrians, cyclists and vehicles apart?', 'Yes. Radar separates pedestrians, cyclists and vehicles with direction and speed, and AI cameras go further and recognise vehicle types, which is what shared paths and streets need.'),
         ('Does it work in all weather?', 'Yes. Outdoor sensors are weatherproof, and radar in particular works through rain, glare and darkness.')],
        'Counting people outdoors | Place Performance',
        'How outdoor people counting works: weatherproof, solar and battery sensors, radar and AI cameras for open spaces, and pedestrian, cyclist and vehicle counts for trails, parks, streets and events.')

article('what-is-occupancy-analytics', 'Guide', 'What occupancy analytics tells you',
        'Footfall is how many visit. Occupancy is how many are in right now. Here is what occupancy analytics measures and why it matters.',
        [('', 'People counting produces more than a single visitor total. Occupancy analytics turns counts into a live and historical picture of how a space is actually used.'),
         ('Footfall versus occupancy', 'Footfall is how many people visit over a period. Occupancy is how many are inside at a given moment. You need both: footfall for demand and trends, occupancy for capacity, safety and real-time decisions.'),
         ('Live occupancy and capacity', 'Live occupancy shows how many people are in a space right now, usually against a capacity limit, with alerts as the limit approaches. It is the number that keeps venues safe and within their limits.'),
         ('Dwell, zones and flow', 'Beyond totals, occupancy analytics measures how long people stay, which zones they use, and how they move between them, so you can see which areas hold attention and which are passed straight through.'),
         ('From data to decisions', 'The value is in the decisions it drives: staffing to real demand, cleaning and energy to actual use, capacity management for safety, and evidence for funding, leasing and planning.'),
         ('Real time to forecast', 'A good platform runs from live occupancy and alerts through to reporting, forecasting and scenario planning, so you can both react now and plan ahead.')],
        [('real-time/', 'Real time', 'Live occupancy and alerts'), ('ai-forecasting/', 'AI and forecasting', 'Forecasts and scenarios'), ('glossary/', 'Glossary', 'Key terms defined'), ('platform/', 'Platform', 'From sensor to decision')],
        [('What is the difference between footfall and occupancy?', 'Footfall is how many people visit over a period. Occupancy is how many are inside at a given moment. Footfall shows demand and trends; occupancy supports capacity, safety and real-time decisions.'),
         ('What is live occupancy?', 'Live occupancy is the number of people currently in a space, updated in near real time and usually shown against a capacity limit, with alerts as the limit approaches.'),
         ('Can occupancy analytics measure specific zones?', 'Yes. Separate counts per zone give occupancy and dwell for each area, not just a single building total.')],
        'What occupancy analytics tells you | Place Performance',
        'What occupancy analytics measures: footfall versus occupancy, live occupancy and capacity, dwell, zones and flow, and how the data drives staffing, safety and planning decisions.')

article('people-counting-for-events', 'Guide', 'People counting for events and temporary sites',
        'Pop-ups, festivals and expos need counting that goes in fast, runs anywhere and comes out afterwards. Here is how it works.',
        [('', 'Events and temporary sites need people counting that can be installed quickly, run without fixed infrastructure, and be removed when the event ends, all while producing numbers you can report with confidence.'),
         ('Fast, temporary installs', 'Counters for temporary sites install quickly and can be set up for a single event, a short lease or a works period, with live dashboards from the first day.'),
         ('No fixed power or network', 'Battery, solar and mobile-data sensors need no power or cabling at the counting point, so they work at outdoor festivals, pop-ups and sites with no fixed infrastructure.'),
         ('Crowd safety and capacity', 'For dense temporary crowds, live occupancy and crowd density, with alert thresholds, let control teams act before conditions become unsafe.'),
         ('Venues with power and network', 'At stadiums, showgrounds and event precincts with power and a network, an AI camera on a pole or wall can cover a whole concourse, plaza or gate area. It counts across lines and zones, builds heat maps of where crowds gather, and can raise alerts for crowding in a zone, an unattended bag, a fall or a fight, with video available if you switch it on.'),
         ('Reporting to sponsors and funders', 'Objective attendance, by entrance and hour, with staff and re-entries handled, turns a busy day into a defensible number for sponsors, exhibitors and funders.'),
         ('Removed afterwards', 'When the event ends, temporary sensors come out. You keep the data and the report without a permanent install.')],
        [('deployments/expos-and-trade-shows/', 'Expos and trade shows', 'Events in practice'), ('deployments/street-festivals-and-town-centres/', 'Street festivals', 'Outdoor events'), ('deployments/retail-pop-ups/', 'Retail pop-ups', 'Short activations'), ('sensors/', 'Sensors &amp; cameras', 'The technology behind it')],
        [('How quickly can counting be set up for an event?', 'Counters for temporary sites install quickly and run on battery and mobile data, so an event can be measured from the first day with no cabling.'),
         ('Can it be installed just for the event?', 'Yes. Temporary deployments are set up for the event and removed afterwards, with live dashboards throughout. You keep the data and the report.'),
         ('Can it keep crowds safe?', 'Yes. Live occupancy and crowd density, with alert thresholds, let control teams manage dense crowds before conditions become unsafe.')],
        'People counting for events and temporary sites | Place Performance',
        'People counting for events and temporary sites: fast temporary installs on battery, solar and mobile data, crowd safety and capacity, and defensible attendance for sponsors and funders.')

guides_body = (
    page_hero('Guides', 'Understand people counting and place analytics',
              'Short, practical explainers on how counting works, how the technologies compare, and how to trust the numbers.',
              '', [('Home', '{R}'), ('Guides', None)], ctas=False) +
    section(cards([
        ('How people counting works', 'From the sensor on the wall to the number on your dashboard, in plain English.', '{R}guides/how-people-counting-works/'),
        ('What occupancy analytics tells you', 'Footfall versus occupancy, live capacity, dwell, zones and flow.', '{R}guides/what-is-occupancy-analytics/'),
        ('LiDAR vs camera people counting', 'How the main sensing technologies differ on accuracy, privacy, light and the outdoors.', '{R}guides/lidar-vs-camera-people-counting/'),
        ('How accurate are people counters?', 'What drives accuracy, how it is measured, and how to keep counts reliable.', '{R}guides/how-accurate-are-people-counters/'),
        ('People counting vs Wi-Fi tracking', 'Counting people directly versus estimating them from phone signals.', '{R}guides/people-counting-vs-wifi-tracking/'),
        ('Anonymous people counting and privacy', 'How sensors count how many, never who, and why that matters.', '{R}guides/anonymous-people-counting-privacy/'),
        ('Counting people outdoors', 'Weatherproof, solar and radar sensing for trails, streets, parks and events.', '{R}guides/counting-people-outdoors/'),
        ('People counting for events', 'Fast temporary installs, crowd safety and defensible attendance.', '{R}guides/people-counting-for-events/'),
        ('Glossary', 'Plain-English definitions of the key people counting and place analytics terms.', '{R}glossary/'),
    ], cols=3))
)
page('guides', 'Guides: how people counting and place analytics work | Place Performance',
     'Practical guides to people counting and place analytics: how counting works, occupancy versus footfall, LiDAR versus cameras, accuracy, Wi-Fi tracking, privacy, outdoor and event counting, and a glossary.',
     guides_body, None, [('Home', ''), ('Guides', 'guides/')])

# --------------------------------------------------------------------------
# Render
# --------------------------------------------------------------------------
TEMPLATE = '''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Place Performance">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}assets/screens/home.jpg">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{base}assets/screens/home.jpg">
<meta name="theme-color" content="#0a2540">
<link rel="icon" href="{R}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{R}styles.css">
<script type="application/ld+json">
{jsonld}
</script>
</head>
<body>
{nav}
<main id="top">
{body}
{faq}
{cta}
</main>
{footer}
<script src="{R}main.js"></script>
</body>
</html>
'''


def render(p):
    depth = p['slug'].count('/') + 1 if p['slug'] else 0
    R = '../' * depth
    url = BASE + (p['slug'] + '/' if p['slug'] else '')
    faq = faq_html(p['faqs']) if p['faqs'] and p['slug'] != 'faq' else ''
    html = TEMPLATE.format(title=escape(strip(p['title'])), desc=escape(p['desc']), url=url, base=BASE, R='{R}',
                           jsonld=jsonld(p, url), nav=nav(p['nav_key']), body=p['body'] + GUIDES.get(p['slug'], ''), faq=faq,
                           cta=cta_band() if p['slug'] != 'contact' else '', footer=FOOTER)
    html = html.replace('{APP}', APP_URL).replace('{R}', R)
    path = os.path.join(OUT, p['slug'], 'index.html') if p['slug'] else os.path.join(OUT, 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    return url


urls = [render(p) for p in PAGES]


def write_redirect(old_slug, target_slug):
    """Emit a meta-refresh redirect stub so old /solutions/ URLs still resolve."""
    target = BASE + (target_slug + '/' if target_slug else '')
    html = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<title>Redirecting</title><link rel="canonical" href="%s">'
            '<meta http-equiv="refresh" content="0; url=%s">'
            '<meta name="robots" content="noindex"></head>'
            '<body><p>This page has moved to <a href="%s">%s</a>.</p></body></html>\n') % (
        target, target, target, target)
    path = os.path.join(OUT, old_slug, 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)


write_redirect('solutions', 'industries')
for _s, _n, _d, _img in SOLUTIONS:
    write_redirect('solutions/' + _s, 'industries/' + _s)
write_redirect('hardware', 'sensors')

with open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u, p in zip(urls, PAGES):
        f.write('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n' % (u, TODAY, '1.0' if not p['slug'] else '0.8'))
    f.write('</urlset>\n')

with open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % BASE)

with open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('# Place Performance\n\n> End-to-end people counting and place analytics for councils, universities, government and property owners in Australia: privacy-safe 3D people counting sensors, radar and AI cameras, design, installation and local support by Place Performance, and a real-time analytics and AI platform built on Rayven.\n\n')
    f.write('Key facts:\n- Measures visitors, entries and exits, live occupancy vs capacity, peak periods, dwell time, repeat visitation, movement between zones, and outdoors pedestrians, cyclists and vehicles.\n- Real-time occupancy refreshes every few seconds; alerts by email, SMS, Microsoft Teams and in-app.\n- Reporting, forecasting, scenario planning, AI insights and a plain-English Place Assistant.\n- Two sensing options: anonymous LiDAR and radar sensors (no images, no personal information collected), or AI cameras whose features (video, face detection with age and gender estimates, attributes, safety and security alerts) the customer chooses. No facial recognition.\n- Four plan levels: Essentials, Insights, Professional, Executive. Every plan includes sensors, installation, platform and support.\n\n')
    f.write('## Pages\n')
    for u, p in zip(urls, PAGES):
        f.write('- [%s](%s): %s\n' % (strip(p['title']).split(' | ')[0], u, p['desc']))
    f.write('\n## Questions and answers\n')
    seen = set()
    for p in PAGES:
        for q, a in p['faqs']:
            if q in seen:
                continue
            seen.add(q)
            f.write('\n### %s\n%s\n' % (strip(q), strip(a).replace('{R}', '')))

print('built %d pages' % len(PAGES))
for u in urls:
    print(' ', u)
