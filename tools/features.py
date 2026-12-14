#!/usr/bin/env python3
"""The feature pages: /features/ with everything MimoDays does, and one page for each feature people search for.

  python3 tools/features.py   -> public/features/…; then `i18n.py build`, as after tools/pages.py

The head, header and footer come from the support page (pages.shell); the little editor comes from the home page, so it
is written once. /features/ is translated, the pages below it are in English only (ENGLISH_ONLY in tools/i18n.py)."""
import html
import json
import re
from pathlib import Path

from pages import PUBLIC, SITE, STORE, shell, write

HOME = (PUBLIC / "index.html").read_text()


def section(name):
    """One section of the home page, as it is there."""
    return re.search(rf'    <section class="{name}".*?</section>\n', HOME, re.S).group(0).rstrip("\n")


def img(name, alt="", cls=""):
    """A picture from /assets/home/ with its real size, which the home page already states."""
    w, h = re.search(rf'/assets/home/{name}\.webp"[^>]*? width="(\d+)" height="(\d+)"', HOME).groups()
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="/assets/home/{name}.webp" alt="{html.escape(alt, quote=True)}" width="{w}" height="{h}">'


def badge():
    return (f'<a class="store store--large" href="{STORE}"><img src="/assets/badges/app-store-en.svg" '
            'alt="Download on the App Store" width="150" height="50"></a>')


def page(title, description, path, main, faq=()):
    text = shell(title, description, path, main + "\n" + section("last"), "/features/")
    text = text.replace("<body>", '<body class="home fpage">', 1)
    text = re.sub(r'(  <link rel="stylesheet" href="/assets/site\.css[^>]*>\n)', r'\1  <link rel="stylesheet" href="/assets/home.css">\n', text)
    text = re.sub(r'(  <script src="/assets/site\.js[^>]*></script>\n)', r'\1  <script src="/assets/home.js" defer></script>\n', text)
    write(PUBLIC / path.strip("/") / "index.html", text)


# ---- /features/ ---------------------------------------------------------------------------------------------------

GROUPS = [
    ("Film it", "dog", [
        ("A surprise at a random time", "You choose how often, on which days and between which hours. Skip it and nothing is lost."),
        ("Both cameras at once", "What was in front of you and how it felt, on iPhones that can use both cameras together."),
        ("One press away", "Open the camera from the Lock Screen, Control Center, Siri or the Action button."),
        ("Hold to record", "Clips from one second to a minute, slow motion at 120 or 240 fps, steady video."),
        ("Stickers and effects on the camera", "Put them in before you film, or while you do."),
        ("Trim the ends", "Cut a video’s beginning and end right after you take it."),
    ]),
    ("No camera needed", "coffee", [
        ("A line or a page", "Write a moment when there’s nothing to film."),
        ("Your voice", "Record a voice note. On iOS 26 and later it is written down for you, in 17 languages."),
        ("A mood", "Choose one of five faces and add a few words about how you felt."),
        ("Old photos and videos", "Bring in photos, Live Photos and videos, or share them to MimoDays from any app."),
        ("Journaling Suggestions", "Start from a workout, a song, a place or photos that iOS suggests on your iPhone."),
    ]),
    ("Find it again", "picnic", [
        ("Calendar, mosaic, map, timeline", "Four ways to look at the same life."),
        ("On this day", "The same date in earlier years, also as a widget."),
        ("Then and now", "Film the same place again and see both side by side."),
        ("Search", "It looks at notes, places, tags, moods and the words of your voice notes."),
        ("Collections", "Keep a trip, a person or a summer together."),
        ("Widgets", "On the Home Screen, the Lock Screen and in StandBy."),
    ]),
    ("Make a movie", "cake", [
        ("A month, a year, a trip", "Pick the time and MimoDays puts the moments in order."),
        ("Text, stickers, effects", "Confetti, fireworks, sparklers, snow and hearts. Move, turn and resize them with your fingers."),
        ("Looks", "Old film, faded, warm, cold, black and white, punchy."),
        ("Music and your voice", "Several songs and voice-overs in one movie, with smooth fades."),
        ("One second per day", "One second for each day of the month or the year."),
        ("Vertical, wide or square", "Save it for Reels, TikTok and Shorts, or just for the family. No watermark."),
    ]),
    ("Keep it yours", "cat", [
        ("No account", "Your diary lives on your iPhone. There is no MimoDays server."),
        ("Face ID or a pattern", "For the whole app, a day, a collection or a single moment."),
        ("A hidden vault", "It shows nowhere until you open it."),
        ("Backups you hold", "One file in Files, iCloud Drive or on a computer."),
        ("Export", "Moments as you see them, or the separate photos and videos."),
        ("Free", "Every feature. An optional tip doesn’t unlock anything."),
    ]),
]

DEEP = [
    ("/features/movie-maker/", "market", "Movie maker", "Turn a month or a year into a movie."),
    ("/features/diary-lock/", "cat", "Diary lock", "Face ID, a pattern and a hidden vault."),
    ("/features/memory-map/", "train", "Memory map", "Every place you chose to keep."),
]


def hub():
    cards = "\n".join(
        f'          <li><a class="deep cut" data-radius="28" data-amp="4" href="{href}">{img(pic)}'
        f'<strong>{name}</strong><span>{line}</span></a></li>' for href, pic, name, line in DEEP)
    groups = []
    for n, (name, pic, items) in enumerate(GROUPS):
        gid = "group-" + re.sub(r"\W+", "-", name.lower())
        rows = "\n".join(f'          <li><h3>{t}</h3><p>{d}</p></li>' for t, d in items)
        groups.append(f"""    <section class="group" aria-labelledby="{gid}">
      <div class="wrap group__row">
        <div class="group__side"><h2 class="h2" id="{gid}">{name}</h2>{img(pic)}</div>
        <ul class="group__list">
{rows}
        </ul>
      </div>
    </section>""")
    main = f"""    <section class="fhero" aria-labelledby="page-title">
      <div class="wrap fhero__row">
        <div class="fhero__words">
          <p class="eyebrow">Features</p>
          <h1 class="h1" id="page-title">Everything MimoDays does.</h1>
          <p class="lead">A private video diary for iPhone and iPad, with reminders at random times and a movie editor for what you kept. Every feature is free.</p>
          <div class="cta-row">{badge()}</div>
        </div>
        <ul class="deeps">
{cards}
        </ul>
      </div>
    </section>

{chr(10).join(groups)}

    <section class="group group--more"><div class="wrap"><h2 class="h2">Not sure yet?</h2><p class="more"><a href="/compare/">Compare MimoDays with other diary apps</a></p></div></section>"""
    page("MimoDays features: video diary, movie maker, lock and map",
         "Everything in MimoDays: random reminders, both cameras at once, voice notes, moods, a memory map, a movie editor, a pattern lock and a hidden vault. All free.",
         "/features/", main)


# ---- One page per feature, in English -----------------------------------------------------------------------------

def steps(title, items):
    lis = "\n".join(f'          <li class="cut" data-radius="26" data-amp="4"><h3 class="h3">{t}</h3><p>{d}</p></li>' for t, d in items)
    return f"""    <section class="steps" aria-labelledby="steps-title">
      <div class="wrap">
        <h2 class="h2" id="steps-title">{title}</h2>
        <ol class="steps__list">
{lis}
        </ol>
      </div>
    </section>"""


def questions(items):
    lis = "\n".join(f'          <div class="faq__item cut" data-amp="3"><details{" open" if n == 0 else ""}><summary>{q}</summary><p>{a}</p></details></div>'
                    for n, (q, a) in enumerate(items))
    return f"""    <section class="faq" id="faq" aria-labelledby="faq-title">
      <div class="wrap faq__row">
        <div class="faq__side"><h2 class="h2" id="faq-title">Questions</h2><p>Another question? <a href="/support/">Write to me</a>. I’ll reply personally.</p></div>
        <div class="faq__list">
{lis}
        </div>
      </div>
    </section>"""


def more(links):
    lis = "\n".join(f'          <li><a class="cut" data-radius="18" data-amp="3" href="{h}">{t}</a></li>' for h, t in links)
    return f"""    <section class="related" aria-labelledby="related-title">
      <div class="wrap">
        <h2 class="h3" id="related-title">Read next</h2>
        <ul>
{lis}
        </ul>
      </div>
    </section>"""


def fhero(eyebrow, title, lead, picture):
    return f"""    <section class="fhero" aria-labelledby="page-title">
      <div class="wrap fhero__row">
        <div class="fhero__words">
          <p class="eyebrow"><a href="/features/">Features</a> · {eyebrow}</p>
          <h1 class="h1" id="page-title">{title}</h1>
          <p class="lead">{lead}</p>
          <div class="cta-row">{badge()}</div>
          <p class="hero__free">Free on iPhone and iPad. No account, no subscription.</p>
        </div>
        <div class="fhero__view">
{picture}
        </div>
      </div>
    </section>"""


def movie_maker():
    film = re.search(r'          <div class="movie frame">.*?\n          </div>\n', HOME, re.S).group(0).rstrip("\n")
    editor = section("editor")
    main = "\n\n".join([
        fhero("Movie maker", "A movie maker for your video diary.",
              "Pick a month, a year or a trip. MimoDays puts your moments in order. You can trim clips, add text and music, or record your own voice.", film),
        editor,
        steps("From a month to a movie", [
            ("Pick the time", "A month, a year, a place or any stretch of days. Or tap the moments yourself. One moment is enough."),
            ("Change what you like", "Trim clips, move them around, write over them, throw in confetti or snow, give each clip its own look."),
            ("Add sound", "A song from Files, your voice over the movie, or both. Each clip keeps its own sound, with smooth fades."),
            ("Save it", "Vertical, wide or square. On iOS 26 the movie keeps exporting after you leave the app."),
        ]),
        questions([
            ("What can go into a movie?", "Videos, photos, Live Photos, moments in words and moods. Your captions and voice notes can come along too."),
            ("Is there a watermark?", "No. The movie is yours, and the editor is free like everything else in MimoDays."),
            ("Can I make a one second a day video?", "Yes. In Movies, tap New movie, then One second per day, and pick a month or a year. Each day gets exactly one second."),
            ("Can I use videos I filmed before?", "Yes. Bring photos, Live Photos and videos from your library and they join the movie with their dates."),
            ("Do my videos leave my iPhone?", "No. The movie is made on your iPhone. It goes somewhere else only when you share it."),
        ]),
        more([("/guides/year-in-review-video-iphone/", "How to make a year in review video on iPhone"),
              ("/guides/1-second-a-day-video/", "How to make a 1 second a day video"),
              ("/features/memory-map/", "Memory map")]),
    ])
    page("Free video diary movie maker for iPhone | MimoDays",
         "Turn your video diary into a movie on iPhone: trim, text, stickers, effects, looks, music and voice-over. Vertical, wide or square. Free, with no watermark.",
         "/features/movie-maker/", main)


def diary_lock():
    vault = re.search(r'        <div class="vault">.*?\n        </div>\n', HOME, re.S).group(0).rstrip("\n").replace(' loading="lazy"', "")
    pattern = re.search(r'<svg class="tile__pattern".*?</svg>', HOME, re.S).group(0)
    main = "\n\n".join([
        fhero("Diary lock", "A diary with a lock, for iPhone.",
              "Lock the whole app, a day or a single moment with Face ID or a pattern. Keep your most private moments in a vault that stays hidden until you open it.", vault),
        f"""    <section class="locks" aria-labelledby="locks-title">
      <div class="wrap">
        <h2 class="h2" id="locks-title">Three ways to keep it to yourself</h2>
        <div class="locks__row">
          <article class="tile cut" data-radius="30" data-amp="4"><h3 class="h3">The whole app</h3><p>Choose what opens MimoDays: Face ID, your pattern, or Face ID and then the pattern.</p>{pattern}</article>
          <article class="tile tile--old-lock cut" data-radius="30" data-amp="4"><h3 class="h3">A day or a moment</h3><p>Hand someone your phone with the diary open. What you locked stays covered until you open it with Face ID or your pattern.</p><div class="covered">{img("rain")}{img("baking")}</div></article>
          <article class="tile tile--vault cut" data-radius="30" data-amp="4"><h3 class="h3">The vault</h3><p>Shake your iPhone, draw the pattern, and it opens. Moments in the vault show nowhere else: not in Memories, search, widgets, movies or counts.</p></article>
        </div>
      </div>
    </section>""",
        steps("Set it up in a minute", [
            ("Set a pattern", "In Settings › Privacy &amp; App Lock, tap Set pattern, choose 3 × 3, 4 × 4 or 5 × 5, and draw a line through at least 4 dots, twice."),
            ("Lock what matters", "Open a moment, tap •••, then Lock this moment. To lock a day, touch and hold it in the calendar."),
            ("Move things to the vault", "Open a moment, tap •••, then Move to the vault. To bring it back, tap Select in the vault, then Move out."),
        ]),
        questions([
            ("What if I forget the pattern?", "It can’t be reset. There is no account and no server, so nobody can do it for you, me included. Choose one you’ll remember."),
            ("Is the diary encrypted?", "The pattern keeps others from browsing your diary. It doesn’t encrypt your entries or protect backups saved outside the app, so keep those somewhere safe."),
            ("Where is my diary stored?", "On your iPhone, in MimoDays. There is no account and no MimoDays server, no ads and no tracking in the app."),
            ("Does the lock cost anything?", "No. The lock, the pattern and the vault are free, like everything in MimoDays."),
            ("What happens to the vault in a backup?", "A backup keeps the vault’s moments too. That’s why it’s worth saving it where only you can open it."),
        ]),
        more([("/privacy-policy/", "How MimoDays keeps your diary private"),
              ("/guides/private-bereal-for-yourself/", "A private BeReal, just for yourself"),
              ("/features/movie-maker/", "Movie maker")]),
    ])
    page("Diary app with lock and Face ID for iPhone | MimoDays",
         "A free diary app with a lock for iPhone: Face ID or a pattern for the app, a day or one moment, and a hidden vault. No account, and your diary stays on your iPhone.",
         "/features/diary-lock/", main)


def memory_map():
    view = f"""          <div class="mapview">{img("screen-map", "The Map in MimoDays: photos and videos at the places where they were taken, with recent places below", "mapview__phone")}
            {img("sea", "", "piece piece--m1")}{img("train", "", "piece piece--m2")}{img("hike", "", "piece piece--m3")}{img("snow", "", "piece piece--m4")}</div>"""
    main = "\n\n".join([
        fhero("Memory map", "A journal with a map of your memories.",
              "Every moment you kept with a place is on the map: the beach in spring, the kitchen at your parents’, the street you lived on. Tap a place and you’re back.", view),
        f"""    <section class="places" aria-labelledby="places-title">
      <div class="wrap places__row">
        <div>
          <h2 class="h2" id="places-title">Go back to a street, not a file name.</h2>
          <p class="lead">See the photos, videos, voice notes and lines you saved in each place. Pick a city and watch what happened there, or make a movie from just that place.</p>
        </div>
        <div class="places__map frame"><div class="frame__in">{img("crop-map", "A part of the map with two memories on it")}</div></div>
      </div>
    </section>""",
        steps("Places, only if you want them", [
            ("It’s optional", "MimoDays looks for a place only while you’re saving a moment or using the map, never in the background. You can turn it off."),
            ("As precise as you like", "Choose how exact the places are in Settings. A city is enough to remember a trip."),
            ("Add one by hand", "No location for an old photo? Pick the moments and give them a place yourself."),
            ("Imported photos", "Photos with location data appear on the map automatically."),
        ]),
        questions([
            ("Who can see my places?", "Nobody but you. Places are stored on your iPhone. To look up a place’s name, MimoDays sends its coordinates to Apple’s map service, and nothing else."),
            ("Do I have to share my location?", "No. MimoDays works without it. Moments without a place are still in the calendar, the mosaic and the timeline."),
            ("Is the place in the photos I share?", "Exports leave out the exact place unless you include it."),
            ("Can I remove all places?", "Yes. You can turn places off or remove them all, and the moments stay. Imported photos and videos keep any location saved in their files."),
            ("Is the map free?", "Yes, like every feature in MimoDays."),
        ]),
        more([("/guides/video-diary-iphone/", "How to keep a video diary on iPhone"),
              ("/features/movie-maker/", "Movie maker"),
              ("/features/diary-lock/", "Diary lock")]),
    ])
    page("Journal app with a map for iPhone | MimoDays",
         "See your life on a map: photos, videos and voice notes at the places where they happened. A private, free journal for iPhone. Location is optional, and the journal stays on your iPhone.",
         "/features/memory-map/", main)


if __name__ == "__main__":
    hub()
    movie_maker()
    diary_lock()
    memory_map()
