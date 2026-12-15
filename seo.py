"""SEO pages built from the app's own data: the patterns guide and the learn-latte-art guide.

Two pages on purpose, one per search intent, with no overlap: /latte-art-patterns/ answers "what are the patterns and how do
I pour each one", /learn-latte-art/ answers "how do I start at home". Pattern names, tiers and milk sizes are read from
LatteLearn/src/data/patterns.ts and milk.ts at build time, so the site never drifts from the app. Copy rules are in
Marketing/0_Brand_Book.md: no AI scoring claim, no prices, no reviews, no em dashes, never call Pour Score a course.
"""
import html
import re
from pathlib import Path

from parts import CUP_BODY, CUP_DEFS

HERE = Path(__file__).parent
TS = HERE.parent / 'LatteLearn' / 'src' / 'data' / 'patterns.ts'
MILK_TS = TS.parent / 'milk.ts'
BASE = 'https://pourscoreapp.com/'
HUB = 'latte-art-patterns/'
LEARN = 'learn-latte-art/'
FAQ = 'faq/'
WHICH = 'which-latte-art-app/'
NB = ' '  # keeps '100 ml' on one line in narrow tables
LEVELS = {'beginner': 'Beginner', 'home_pourer': 'Home Pourer', 'confident': 'Confident', 'cafe_ready': 'Café Ready', 'barista': 'Barista'}
TIERS = list(LEVELS.values())  # lowest tier first, used for the tier ladder
SLUGS = {'dot': 'monks-head', 'stacked_tulip': 'stacked-tulip', 'stacked_heart': 'rippled-heart', 'stacked_rosetta': 'stacked-rosetta', 'etched': 'etched-animals'}
HOME_TITLE = 'Pour Score: Latte Art App for the Home Barista'
HOME_DESC = 'Learn latte art at home with Pour Score: barista lessons on your phone, guided pours, a live tilt reading and dry rehearsal for nine coffee art patterns.'
_Q = r"""(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")"""


def _str(m):
    return next(g for g in m.groups() if g is not None).replace("\\'", "'")


def load():
    """(patterns by key, display order) parsed from the app's patterns.ts."""
    t = TS.read_text()
    heads = list(re.finditer(r"\n  (\w+): \{\n    key: '(\w+)',", t))
    pats = {}
    for i, h in enumerate(heads):
        b = t[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        get = lambda n: _str(re.search(r'\n\s+' + n + r':\s*' + _Q, b))
        pats[h.group(2)] = {
            'key': h.group(2), 'name': get('name'), 'tier': LEVELS[re.search(r"level: '(\w+)'", b).group(1)],
            'canvas': int(re.search(r'canvas: (\d+)', b).group(1)),
            'tagline': get('tagline'), 'fix': get('fix'),
            'blurb': re.sub(r'\s*Unlocks once.*$', '', get('blurb')),  # that sentence is about scoring, which is not live
            'phases': [(m.group(1) or m.group(2), (m.group(3) or m.group(4)).replace("\\'", "'"))
                       for m in re.finditer(r"label: " + _Q + r",\n\s+variable: '\w+',\n(?:\s+w: \d+,\n)?\s+cue: " + _Q, b)],
        }
    groups = re.findall(r"label: '([^']+)',[^}]*?keys: \[([^\]]*)\]", t[t.index('PATTERN_GROUPS'):])
    order = [(LEVELS[lab.lower().replace(' ', '_').replace('é', 'e')], re.findall(r"'(\w+)'", ks)) for lab, ks in groups]
    return pats, order


def load_milk():
    """Jugs, drinks, cups and steaming steps from the app's milk.ts (the data behind its Station, Milk Math and Milk First screens)."""
    t = MILK_TS.read_text()
    g = lambda m, *ix: next(m.group(i) for i in ix if m.group(i) is not None).replace("\\'", "'").replace('–', ' to ')
    jugs = [(g(m, 1, 2), g(m, 4, 5)) for m in re.finditer(r"\{ name: " + _Q + r", cap: (\d+), note: " + _Q, t.split('export type Drink')[0])]
    drinks = [(g(m, 1, 2), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6)), g(m, 7, 8))
              for m in re.finditer(r"\{ name: " + _Q + r", cup: (\d+), esp: (\d+), milk: \[(\d+), (\d+)\], build: " + _Q, t)]
    cups = [(g(m, 1, 2), int(m.group(3)), g(m, 4, 5)) for m in re.finditer(r"\{ name: " + _Q + r", oz: (\d+), note: " + _Q, t)]
    steps = [(g(m, 5, 6), g(m, 7, 8)) for m in re.finditer(r"kicker: " + _Q + r",\s+meta: " + _Q + r",\s+title: " + _Q + r",\s+body:\s+" + _Q, t)]
    return jugs, drinks, cups, steps


def slug(key):
    return SLUGS.get(key, key)


def esc(s):
    return html.escape(s, quote=True)


def lc(s):
    return s[0].lower() + s[1:]


def strip(s):
    return re.sub(r'<[^>]+>', '', s)


def crumbs(*items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(items, 1)]}


def table(head, rows):
    return ('<div class="table"><table><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{esc(str(c))}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>')


def drinks_table(drinks):
    """Drink and typical milk, nothing else: common knowledge, and enough to answer the search. Cup, espresso and build notes are the
    app's Milk Math. A normal table on desktop; under 600px each row is a card with the milk amount as the big number (style.css .cards).
    The role attributes keep it a table for screen readers when the CSS makes the rows blocks."""
    rows = ''.join(
        f'<tr role="row"><td role="cell" data-k="name">{esc(n)}</td>'
        f'<td role="cell" data-k="milk"><span class="big">{lo} to {hi}</span><small>ml<span class="mm"> milk</span></small></td></tr>'
        for n, c, e, lo, hi, b in drinks)
    return ('<div class="table cards"><table role="table"><thead><tr role="row"><th role="columnheader">Drink</th><th role="columnheader">Milk</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div>')


def head(kicker, title, lead, wm, root='../'):
    """The glass page head: kicker, h1 and lead on a panel in the page colour, with a faint pattern as watermark."""
    return (f'<div class="pagehead"><img class="wm" src="{root}patterns/{wm}.webp" width="480" height="480" alt="" loading="lazy" decoding="async">'
            f'<p class="kicker">{kicker}</p>\n<h1>{title}</h1>\n<p class="lead">{lead}</p></div>')


def ladder(tier):
    """Five bars, passed tiers edged, this pattern's tier lit (the home page's tier ladder, small)."""
    i = TIERS.index(tier)
    return '<span class="lad" aria-hidden="true">' + ''.join(f'<i class="{"on" if j == i else "done" if j < i else ""}"></i>' for j in range(5)) + '</span>'


CTA = '''<section class="final"><img class="l" src="../patterns/rosetta.webp" width="480" height="480" alt="" loading="lazy" decoding="async"><img class="r" src="../patterns/heart.webp" width="480" height="480" alt="" loading="lazy" decoding="async">
<div class="inner"><h2>Practise it with Pour Score</h2>
<p>Pour Score draws the path across your cup in time with the pour and shows your jug angle live. Rehearse the movement with an empty jug first, then pour. Free to start on the App Store.</p>
<a class="btn" href="https://apps.apple.com/app/id6819602549">Download on the App Store</a></div></section>'''


# The short "get the app" strip near the top of the pages that already pull search visits. Christmas wording: take it out in January.
STRIP = '''<aside class="note"><p><strong>New machine this Christmas?</strong> Pour Score guides your first pours live on your iPhone and shows your jug angle as you pour. Start with the free plan.</p>
<a class="btn sm" href="https://apps.apple.com/app/id6819602549">Get Pour Score on the App Store</a></aside>'''


ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def tiles(pats, order, prefix=''):
    """The nine pattern tiles in learning order. prefix is '' on the patterns page (hash links that site.js opens) or the path to that
    page elsewhere (plain links)."""
    out = ''
    for k in [k for _, ks in order for k in ks]:
        name, n = esc(pats[k]['name']), TIERS.index(pats[k]['tier'])
        out += (f'<li><a class="ptile" href="{prefix}#{slug(k)}" data-tier="{n + 1}"><span class="pt-tier">Tier {n + 1}</span>'
                f'<span class="pt-name">{name}</span><span class="pcup"><svg viewBox="0 0 400 400" aria-hidden="true">{CUP_BODY}</svg>'
                f'<img src="../patterns/{k}.webp" width="480" height="480" alt="The {name} latte art pattern" loading="lazy"></span>'
                f'<span class="pt-go" aria-hidden="true">{ARROW}</span></a></li>')
    return out


def heart_trace():
    """The Heart's guided path drawn on the cup: the pool grows, then one line is pulled through (paths from the app's patterns.ts,
    in its 200 unit box). Only the Heart gets this, because it is the sample; the other patterns' paths are the lessons."""
    return ('<g class="trace" transform="translate(76 76) scale(1.24)" fill="none" stroke="#FFF6EC" stroke-width="5" stroke-linecap="round">'
            '<circle class="tr-pool" cx="100" cy="108" r="34"/><path class="tr-line" d="M100 150 L100 46" pathLength="1"/></g>')


def patterns_page(pats, order):
    """(title, description, body, json-ld) for latte-art-patterns/ (root ../). A grid of nine tiles in learning order; tap one and a
    glass box shows what it is, its tier, a cup with the art pouring in and a way into the app (site.js moves it under the tile's row).
    The nine boxes are real sections in the page, so search engines and no-JS readers get them. Only the Heart, the free sample, comes
    with a how-to; every other pattern's steps stay in the app."""
    details = ''
    for k in [k for _, ks in order for k in ks]:
        p, name, n = pats[k], esc(pats[k]['name']), TIERS.index(pats[k]['tier'])
        chapters = len(p['phases'])
        extra = heart_trace() if k == 'heart' else ''
        more = ('<a href="#how-to-pour-a-heart">How to pour it is below.</a>' if k == 'heart'
                else f'Guided live in Pour Score: {chapters} chapter{"" if chapters == 1 else "s"}, with the path drawn on your cup.')
        details += (f'<section class="pdetail" id="{slug(k)}" aria-label="{name}"><div class="pd-text"><p class="tier">{ladder(p["tier"])}'
                    f'<span class="ml">Tier {n + 1} of 5 &middot; {p["tier"]}</span></p><h3>{name}</h3><p>{esc(p["blurb"])}</p>'
                    f'<p class="teach">{more}</p><a class="btn sm" href="https://apps.apple.com/app/id6819602549">Get Pour Score</a></div>'
                    f'<div class="pcup pd-cup"><svg viewBox="0 0 400 400" aria-hidden="true">{CUP_BODY}{extra}</svg>'
                    f'<img src="../patterns/{k}.webp" width="480" height="480" alt="" loading="lazy"></div></section>')
    h = pats['heart']
    parts = [('Lay the base', f"Fill the cup to about {h['canvas']}% first.")] + [(lab.capitalize(), cue) for lab, cue in h['phases']]
    moves = ''.join(f'<li><span class="mv-n">{i:02d}</span><b>{esc(t)}</b><span class="mv-t">{esc(c)}</span></li>' for i, (t, c) in enumerate(parts, 1))
    lead = 'Nine coffee art patterns, grouped by the tier Pour Score teaches them in. Tap one to see what it is.'
    body = f'''<svg class="cupdefs" width="0" height="0" aria-hidden="true" focusable="false">{CUP_DEFS}</svg>
{head('Pour Score &middot; Patterns', "Latte art designs and patterns, from monk's head to swan", lead, 'swan')}
<h2>The nine latte art patterns</h2>
<ul class="pgrid">{tiles(pats, order, '')}</ul>
<div class="pdetails">{details}</div>
<p>Pour Score groups the nine patterns into five tiers: Beginner, Home Pourer, Confident, Café Ready and Barista. Each tier unlocks as you log pours.</p>
<section class="fbub how" id="how-to-pour-a-heart"><span class="num">Free guide</span><h2>How to pour a heart</h2>
<p>A free guide to your first latte art heart, in three moves.</p>
<ol class="moves">{moves}</ol>
<p class="how-foot">In Pour Score the path is drawn across your cup and timed for you.</p></section>
<p>New to all of this? Read <a href="../{LEARN}">learn latte art at home</a> first.</p>
{CTA}'''
    desc = "Nine latte art designs in learning order, from monk's head to swan, with a how-to for the latte art heart."
    return ('Latte Art Designs and Patterns: Heart to Swan | Pour Score', desc, body, crumbs(('Home', ''), ('Latte art patterns', HUB)))


def faq():
    """(question, answer html) pairs. Every answer comes from the app or its approved store description."""
    return [
        ('Can you learn latte art at home?',
         "Yes, if you have an espresso machine, a milk jug and a cup. Pour Score is built for this: it guides each pour step by step "
         "and gives you a short drill to practise each day."),
        ('Are there online barista lessons for home baristas?',
         "Pour Score's lessons run on your phone, at your own pace, beside your own espresso machine. They cover milk texture and latte art, from a first monk's head to a swan. "
         "Pour Score is not a video course, a qualification or an accredited course, and there is no live tutor. It does not cover espresso extraction or running a café bar."),
        ('What is the difference between latte art and coffee art?',
         "In everyday use the two terms mean the same thing: patterns made with steamed milk on an espresso drink, such as a heart, a tulip or a rosetta. "
         "Pour Score teaches poured patterns first and finishes with etched designs such as a bear, a kitten or a seahorse."),
        ('How does the live tilt reading work?',
         "Your phone knows its own angle. Rest it against the jug or the cup and Pour Score shows the angle live in degrees, turning green when you are in range for that phase of the pour."),
        ('How do the five tiers work?',
         "Pour Score has five tiers: Beginner, Home Pourer, Confident, Café Ready and Barista. Each one unlocks as you log pours, and you cannot be ranked against anyone. "
         "Your tier moves when your pours do."),
        ('Is Pour Score available now?',
         "Yes. Pour Score is on the App Store and free to get started. "
         "<a href=\"https://apps.apple.com/app/id6819602549\">Get it on the App Store</a>."),
    ]


def learn_page():
    """(title, description, body, json-ld) for learn-latte-art/ (root ../). The one beginner guide: kit, typical milk, where to start, practice, questions."""
    drinks = load_milk()[1]
    pat = lambda k: f'../{HUB}#{slug(k)}'
    qs = faq()
    questions = ''.join(f'<h3>{esc(q)}</h3>\n<p>{a}</p>\n' for q, a in qs)
    lead = "Latte art for beginners: what a home barista needs, how much milk each drink takes, and where to go next. The milk sizes are the ones Pour Score's coach uses."
    body = f'''{head('Pour Score &middot; Learn', 'Learn latte art at home: a guide for the home barista', lead, 'rosetta')}
{STRIP}
<h2>What a home barista needs to start</h2>
<p>An espresso machine, a milk jug, a cup and a phone you can prop up. The size of your jug and cup changes how much room you have for a pattern, so Pour Score asks about your coffee station once and fits the guide to it.</p>
<h3>How much milk for each drink</h3>
<p>Typical starting points. Pour Score's Milk Math fits them to your own jug and cup.</p>
{drinks_table(drinks)}
<h2>Steam the milk first</h2>
<p>Texture decides whether a pattern holds. Pour Score's milk chapters cover aeration, incorporation, and how to judge your milk by height and sound.</p>
<h2>Which latte art pattern to learn first</h2>
<p>Pour Score teaches nine patterns across five tiers, from the <a href="{pat('dot')}">monk's head</a> to the <a href="{pat('swan')}">swan</a>, each tier unlocked as you log pours. See <a href="../{HUB}">all nine latte art patterns</a> and the tier each one belongs to.</p>
<h2>Practise without wasting milk</h2>
<p>For latte art practice that costs no milk, rehearse the movement dry. In Pour Score's dry rehearsal a trace scrolls down the screen and you mirror it with an empty jug, so you can practise the rocking and the pull-through before you steam any milk. Rehearse in the evening, pour in the morning.</p>
<p>Choosing between apps? See <a href="../{WHICH}">which kind of latte art app suits you</a>.</p>
<h2>Common questions</h2>
{questions}{CTA}'''
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in qs]}
    desc = 'Learn latte art at home: what a home barista needs, how much milk each drink takes, where to start and how to practise without wasting milk.'
    return "Learn Latte Art at Home: A Home Barista's Guide | Pour Score", desc, body, [ld, crumbs(('Home', ''), ('Learn latte art at home', LEARN))]


def faq_page():
    """(title, description, body, json-ld) for faq/ (root ../). Nine short answers, data in faq.json, each linking to the full guide."""
    import json
    qs = json.loads((Path(__file__).parent / 'faq.json').read_text())
    items = ''.join(f"<h2>{esc(x['q'])}</h2>\n<p>{x['a']}</p>\n<p>{x['link']}</p>\n" for x in qs)
    lead = 'Short answers for home baristas. Each links to the page with the full guide.'
    body = f"{head('Pour Score &middot; Questions', 'Latte art questions, answered', lead, 'heart')}\n{items}{CTA}"
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': x['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': strip(x['a'])}} for x in qs]}
    desc = 'Plain answers to common latte art questions: learning at home, practising without wasting milk, steaming milk, which pattern first, and course or app.'
    return 'Latte Art Questions Answered for Home Baristas | Pour Score', desc, body, [ld, crumbs(('Home', ''), ('Questions answered', FAQ))]


def which_faq():
    """(question, answer html) for /which-latte-art-app/. Kinds of app only: the brand book says never name a competitor in public copy."""
    return [
        ('Is there an app that can help me practise latte art?',
         "Yes, and they do different jobs. Simulators let you pour virtual milk on a screen. Practice journals keep a record of your real pours. "
         "Photo scorers mark a finished cup. A coach, such as Pour Score, guides the pour you make with real milk."),
        ('What is the best app to learn latte art?',
         "It depends which job you need done. To play with flow and wiggle with no milk, a simulator. To track progress, a journal. "
         "To be guided through a real pour as you make it, a coach. Pour Score is a coach, on the App Store for iPhone."),
        ('Can I practise latte art without milk?',
         "Yes. A simulator lets you pour on a screen. In Pour Score, dry rehearsal has you follow a moving path with an empty jug, "
         "so you rehearse the movement before you steam any milk."),
        ('Is there a free latte art app?',
         "Many simulators are free. Pour Score has a free plan: the monk's head and the heart in full."),
        ('Is there a latte art app for Android?',
         "Pour Score is on the App Store for iPhone only, with no Android version yet. Simulators from other makers run on Android and in a web browser."),
        ('Do latte art apps score your pour?',
         "Some do, from a photo of the finished cup. Pour Score gives a star score out of 5, never a mark out of 100, and never ranks you against anyone."),
    ]


def which_page():
    """(title, description, body, json-ld) for which-latte-art-app/ (root ../). Compares the four KINDS of latte art app, naming no product:
    the brand book (section 1) says never name a competitor in public copy. Pour Score's own facts come from section 4 of the brand book."""
    rows = [
        ('Simulator or game', 'You pour virtual milk on a screen with a finger, a pen or a mouse.',
         'Getting a feel for flow and wiggle, with no milk at all.', 'Show you your own jug, cup or milk.'),
        ('Practice journal', 'You photograph each real pour and log the milk, the cup and the pattern.',
         'Seeing your progress over weeks.', 'Guide you while you pour.'),
        ('Photo scorer', 'You photograph a finished cup and get a mark back.',
         'A quick verdict on a pour you have already made.', 'Guide the pour itself. They judge a cup you have already poured.'),
        ('Live coach', 'It guides the real pour as you make it, using your phone as a jug-angle sensor and a path to follow.',
         'A home barista who cannot pour a heart yet.', 'Replace the machine. You still need an espresso machine and milk.'),
    ]
    tbl = ('<div class="table cards"><table role="table"><thead><tr role="row"><th role="columnheader">Kind</th><th role="columnheader">What it does</th>'
           '<th role="columnheader">Good for</th><th role="columnheader">Cannot do</th></tr></thead><tbody>'
           + ''.join(f'<tr role="row"><td role="cell" data-k="name">{esc(a)}</td><td role="cell" data-k="new"><span class="mm">What it does: </span>{esc(b)}</td>'
                     f'<td role="cell" data-k="move"><span class="mm">Good for: </span>{esc(c)}</td><td role="cell" data-k="move"><span class="mm">Cannot do: </span>{esc(d)}</td></tr>'
                     for a, b, c, d in rows) + '</tbody></table></div>')
    qs = which_faq()
    questions = ''.join(f'<h3>{esc(q)}</h3>\n<p>{a}</p>\n' for q, a in qs)
    lead = 'Four kinds of latte art app, what each is good for, and how to choose. Compared by what they do, not by name.'
    body = f"""{head('Pour Score &middot; Compare', 'Which latte art app is right for you?', lead, 'tulip')}
<p><strong>Pick a simulator to play, a practice journal to track real pours, a photo scorer for a verdict, or a coach to be guided through the pour itself. Pour Score is a coach, for iPhone.</strong></p>
{STRIP}
<p>Most latte art apps do one of four jobs. Knowing which one you need saves you downloading three.</p>
<h2>The four kinds of latte art app</h2>
{tbl}
<h2>How to choose</h2>
<ol>
<li><strong>Do you own an espresso machine with a steam wand?</strong> If not, a simulator is the honest answer. Pour Score is built for people with a machine. It is not for pod machines or milk-only automatic machines.</li>
<li><strong>Can you pour a heart yet?</strong> If not, you need guidance during the pour more than a record after it.</li>
<li><strong>Do you want a mark or a method?</strong> A mark says how the last cup went. A method says what to do with the next one.</li>
<li><strong>iPhone or Android?</strong> Pour Score is on the App Store for iPhone only, with no Android version yet.</li>
</ol>
<h2>What to check before you download any of them</h2>
<ul>
<li>Does it work with your real milk and cup, or on a screen only?</li>
<li>What happens to your photos? Pour Score's <a href="../privacy/">privacy policy</a> says what is sent, to whom, and only after you agree.</li>
<li>What is actually free? Pour Score's free plan has the monk's head and the heart in full.</li>
<li>Does it teach the milk? Most faults are milk faults. See <a href="../tips/bubbly-or-thin-how-to-read-your-milk-before-you-pour/">bubbly or thin: how to read your milk before you pour</a>.</li>
</ul>
<h2>Where Pour Score fits</h2>
<p>Pour Score is a coach first. It draws a path across your cup in time with the pour, reads your jug angle live, and lets you rehearse with an empty jug first. It teaches nine patterns in five tiers, from the <a href="../{HUB}#monks-head">monk's head</a> to the <a href="../{HUB}#swan">swan</a>. Then you can snap your cup for a star score out of 5 and log the pour.</p>
<p>It also covers part of what a journal and a scorer do, but it is not a game, and there is no leaderboard. It is for adults, 18 and over. If you are weighing a course against an app, read <a href="../tips/latte-art-course-or-an-app/">latte art course or an app</a>.</p>
<h2>Common questions</h2>
{questions}{CTA}"""
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in qs]},
          crumbs(('Home', ''), ('Which latte art app?', WHICH))]
    desc = 'Simulator, practice journal, photo scorer or live coach? A plain guide to the four kinds of latte art app, who each suits and how to choose.'
    return 'Which Latte Art App? Four Kinds Compared | Pour Score', desc, body, ld


def home_ld():
    """Organisation, site and app facts for the home page. Only what is true and visible: no rating, no price."""
    org = BASE + '#org'
    return {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': org, 'name': 'Pour Score', 'url': BASE, 'logo': BASE + 'apple-touch-icon.png',
         'email': 'support@pourscoreapp.com',
         'sameAs': ['https://apps.apple.com/app/id6819602549', 'https://www.instagram.com/pourscoreapp/', 'https://www.tiktok.com/@pourscoreapp']},
        {'@type': 'WebSite', 'name': 'Pour Score', 'url': BASE, 'inLanguage': 'en-GB', 'publisher': {'@id': org}},
                {'@type': 'MobileApplication', 'name': 'Pour Score', 'url': BASE, 'description': HOME_DESC, 'inLanguage': 'en-GB',
         'applicationCategory': 'EducationalApplication', 'operatingSystem': 'iOS', 'installUrl': 'https://apps.apple.com/app/id6819602549', 'downloadUrl': 'https://apps.apple.com/app/id6819602549',
         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'GBP'}, 'publisher': {'@id': org},
         'featureList': ['Guided pours with a path that draws itself across the cup', 'Live tilt angle reading',
                         "Dry rehearsal with no milk", 'Milk texture lessons',
                         "Nine latte art patterns from monk's head to swan", 'Pour log with photo, streak and five tiers']},
    ]}
