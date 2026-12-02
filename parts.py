"""Reusable HTML pieces for the landing and features pages (phone mockups, cards, store badge)."""
import random

APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.4 12.6c0-2.4 2-3.5 2.1-3.6-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.15-2.9.9-3.7.9s-1.9-.85-3.2-.8c-1.6 0-3.1.95-4 2.4-1.7 3-.45 7.3 1.2 9.7.8 1.2 1.8 2.5 3 2.4 1.2 0 1.7-.8 3.1-.8s1.9.8 3.2.8 2.1-1.2 2.9-2.3c.9-1.3 1.3-2.6 1.3-2.7 0 0-2.4-.9-2.4-3.7zM14.1 5.5c.65-.8 1.1-1.9 1-3-1 0-2.1.65-2.8 1.4-.6.7-1.15 1.8-1 2.9 1.1.1 2.2-.55 2.8-1.3z"/></svg>'

PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20.5v-17c0-.59.34-1.11.84-1.35L13.69 12l-9.85 9.85c-.5-.25-.84-.76-.84-1.35zm13.81-5.38L6.05 21.34l8.49-8.49 2.27 2.27zm3.35-4.31c.34.27.59.69.59 1.19s-.22.9-.57 1.18l-2.29 1.32-2.5-2.5 2.5-2.5 2.27 1.31zM6.05 2.66l10.76 6.22-2.27 2.27-8.49-8.49z"/></svg>'

# Paste the store links here at launch; every badge and header button on the site switches from "Coming soon" to a live link.
APP_STORE_URL = ''
PLAY_URL = ''
_STORES = [(APPLE, 'App Store', APP_STORE_URL, 'Download on the', 'Coming soon on the'),
           (PLAY, 'Google Play', PLAY_URL, 'Get it on', 'Coming soon on')]


def _badge(icon, name, url, live, soon):
    label = live if url else soon
    tag, href = ('a', f' href="{url}"') if url else ('span', '')
    return f'<{tag} class="store"{href} aria-label="{label} {name}">{icon}<span><small>{label}</small><b>{name}</b></span></{tag}>'


STORE = '<div class="stores">' + ''.join(_badge(*s) for s in _STORES) + '</div>'
# Hero: until the store links exist the badges are dead spans, so the hero shows one quiet line and the early-access button leads.
STORE_HERO = STORE if (APP_STORE_URL or PLAY_URL) else '<p class="fine soon">Coming soon on the App Store and Google Play</p>'


def header_stores(root):
    """Header action. Until a store link exists it is one early-access button (the store buttons would only scroll to the form)."""
    if not (APP_STORE_URL or PLAY_URL):
        return f'<a class="hs hs-cta" href="{root}#start">Get early access</a>'
    return ''.join(f'<a class="hs" href="{url or root + "#start"}" aria-label="{name}">{icon}<span>{name}</span></a>'
                   for icon, name, url, _, _ in _STORES)


def phone(inner):
    return f'<div class="sb"><span>9:41</span><span>5G</span></div>{inner}'


def row_img(n, name, sub, tag, green):
    return (f'<div class="row"><img src="patterns/s/{n}.webp" width="32" height="32" alt="">'
            f'<span><b>{name}</b><i>{sub}</i></span><span class="tag{" g" if green else ""}">{tag}</span></div>')


PH_LIST = phone('<span class="mono">Patterns</span><h3>Pick a pour</h3>' + ''.join(
    row_img(*r) for r in [('heart', 'Heart', '2 chapters', 'Start here', 1), ('tulip', 'Tulip', 'Stacked petals', 'Tier 2', 0),
                          ('rosetta', 'Rosetta', 'Wiggle and pull', 'Tier 3', 0), ('swan', 'Swan', 'The showpiece', 'Tier 5', 0)]
) + '<div class="btn-m">Start guided pour</div>')

PH_POUR = phone('''<span class="mono">Heart &middot; phase 2 of 2</span><h3>Pull through</h3>
<div class="disc"><svg viewBox="0 0 200 200"><path class="trail" d="M100 150 C 60 130, 55 80, 100 62 C 145 80, 140 130, 100 150" fill="none" stroke="#FFF6EC" stroke-width="9" stroke-linecap="round"/><circle cx="100" cy="150" r="6" fill="#E4572E"/></svg></div>
<div class="readout"><div><span class="mono">Tilt</span><br><big>28&deg;</big></div><div style="text-align:right"><span class="mono">Phase</span><br><b style="font-size:15px;color:var(--ink)">2 of 2</b></div></div>
<div class="bar"><i style="width:68%"></i></div><div class="mono" style="margin-top:6px">68% of the pattern</div>''')

PH_TILT = phone('''<span class="mono">Live tilt</span><h3>Hold steady</h3>
<svg viewBox="0 0 200 120" style="width:100%;margin-top:12px"><path d="M20 110 A80 80 0 0 1 180 110" fill="none" stroke="#2a211c" stroke-width="14" stroke-linecap="round"/><path class="tarc" pathLength="100" d="M20 110 A80 80 0 0 1 180 110" fill="none" stroke="#7FB069" stroke-width="14" stroke-linecap="round" stroke-dasharray="59 100"/><text class="tnum" x="100" y="100" text-anchor="middle" font-family="Archivo" font-weight="600" font-size="40" fill="#F4ECE4">28&deg;</text></svg>
<div class="row"><span><b>In range</b><i>Target 25 to 35&deg;</i></span><span class="tag g tag-r">Good</span></div>
<div class="row"><span><b>Hold steady</b><i>Keep the phone still</i></span><span class="tag g tag-r">Good</span></div>''')

PH_TRACE = phone('''<span class="mono">Dry rehearsal</span><h3>Mirror the trace</h3>
<svg viewBox="0 0 200 250" style="width:100%;margin-top:10px"><path d="M100 0 C 140 20, 60 40, 140 60 S 60 100, 140 120 S 100 150, 100 170 L100 245" fill="none" stroke="#E4572E" stroke-width="5" stroke-linecap="round" stroke-dasharray="6 8" opacity=".6"/><path class="rtrace" pathLength="1" d="M100 0 C 140 20, 60 40, 140 60 S 60 100, 140 120 S 100 150, 100 170 L100 245" fill="none" stroke="#FFF6EC" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 2" stroke-dashoffset="-.0"/><circle class="rdot" cx="0" cy="0" r="8" fill="#E4572E"/></svg>
<div class="btn-m">Nice. Try it for real?</div>''')

PH_MILK = phone('<span class="mono">Milk</span><h3>Perfect your milk</h3>' + ''.join(
    f'<div class="row"><span class="tag{" g" if d else ""}">{n}</span><span><b>{s}</b><i>{x}</i></span></div>'
    for n, s, x, d in [('1', 'Aeration', 'Add air until it feels warm', 1), ('2', 'Incorporation', 'Fold the foam through', 1),
                       ('3', 'Height', 'Judge it by how far it rises', 0), ('4', 'Sound', 'Listen for the change', 0)]))

_rnd = random.Random(7)
_heat = ''.join(f'<i class="{_rnd.choice(["", "l1", "l2", "l3", "l3"])}" style="--i:{n}"></i>' for n in range(56))
PH_PROG = phone(f'''<span class="mono">Progress</span><h3>Confident</h3>
<div class="bar"><i style="width:72%"></i></div><div class="mono" style="margin-top:5px">72% to Café Ready</div>
<div class="heat">{_heat}</div>
<div class="row"><span><b>9 day streak</b><i>Poured today</i></span><span class="tag g tag-r">Best</span></div>
<div class="row"><span><b>41 pours logged</b><i>Private by default</i></span></div>''')

_CARDS = [
    ('guided', 'Guided pours', 'A path draws across the cup in time with the pour, built for wet hands.', '<path d="M4 18c4-10 12-10 16 0M12 4v6"/>'),
    ('tilt', 'Live tilt', 'See your cup angle in degrees, green when you are in range.', '<path d="M4 18a8 8 0 0 1 16 0M12 18l4-6"/>'),
    ('rehearsal', 'Dry rehearsal', 'Practise the motion with an empty jug and a scrolling trace.', '<path d="M3 12c3-6 5 6 8 0s5 6 8 0"/>'),
    ('milk', 'Perfect your milk', 'Aeration and incorporation, with height and sound cues to judge your milk.', '<path d="M8 3h8l-1 5 2 4v9H7v-9l2-4z"/>'),
    ('progress', 'Progress and streaks', 'Log pours, keep your flame lit and unlock five tiers.', '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>'),
    ('patterns', 'Pattern library', 'Nine patterns from a first heart to a swan.', '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M7 12h10"/>'),
]
CARDS = ''.join(
    f'<a class="fcard rv" href="features/#{k}"><span class="ic"><svg viewBox="0 0 24 24">{ic}</svg></span><h3>{h}</h3><p>{p}</p><span class="more">Learn more &rarr;</span></a>'
    for k, h, p, ic in _CARDS)


# The cup from the home hero, shared with the pattern guide. Gradients live in CUP_DEFS so a page with several cups
# can define them once (one hidden <svg>) and every cup just references them.
CUP_DEFS = '<defs>\n<radialGradient id="cf" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#A8744A"/><stop offset=".6" stop-color="#7A4F33"/><stop offset="1" stop-color="#4A2F1E"/></radialGradient>\n<radialGradient id="sc" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#F6EEE4"/><stop offset="1" stop-color="#CBBBA9"/></radialGradient>\n<radialGradient id="mg" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#FFFaF2"/><stop offset="1" stop-color="#DCCDBC"/></radialGradient>\n</defs>\n'
CUP_BODY = '<circle cx="200" cy="200" r="192" fill="url(#sc)"/>\n<circle cx="200" cy="200" r="168" fill="none" stroke="#B9A794" stroke-width="2" opacity=".6"/>\n<path d="M318 168h50a30 30 0 0 1 0 64h-50v-18h48a12 12 0 0 0 0-28h-48z" fill="url(#mg)" stroke="#BFAF9C" stroke-width="2"/>\n<circle cx="200" cy="200" r="148" fill="url(#mg)"/>\n<circle cx="200" cy="200" r="130" fill="#C9B9A6"/>\n<circle cx="200" cy="200" r="124" fill="url(#cf)"/>\n<circle cx="200" cy="200" r="124" fill="none" stroke="rgba(0,0,0,.25)" stroke-width="3"/>\n'
CUP_SVG = '<svg viewBox="0 0 400 400" aria-hidden="true">\n' + CUP_DEFS + CUP_BODY + '</svg>\n'

SUBS = {'{cup_svg}': CUP_SVG, '{store}': STORE, '{store_hero}': STORE_HERO, '{store_dark}': STORE, '{ph_list}': PH_LIST, '{ph_pour}': PH_POUR, '{ph_tilt}': PH_TILT,
        '{ph_trace}': PH_TRACE, '{ph_milk}': PH_MILK, '{ph_prog}': PH_PROG, '{cards}': CARDS}
