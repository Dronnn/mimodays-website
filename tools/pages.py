#!/usr/bin/env python3
"""English source pages made from data: What's new and the comparisons with other apps.

  tools/pages.py   -> public/whats-new/index.html, public/compare/index.html, public/compare/<app>/index.html,
                      public/guides/index.html, public/guides/<slug>/index.html (from guides/<slug>.md)

The pages take the support page's head, header and footer, so they look like the rest of the site. After running it:
tools/i18n.py extract, update the languages, check, build (README, Languages).

Facts about other apps were read on their App Store pages (US) and websites on CHECKED. "Not mentioned" means
neither said anything about it. Check them again before changing CHECKED.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
SITE = "https://mimodays.com"
STORE = "https://apps.apple.com/app/id6835025354"
CHECKED = "1 December 2026"

# ---- What's new ---------------------------------------------------------------------------------------------------

RELEASES = [
    ("1.0.10", "December 2026", [
        "Bug fix: on some newer iPhones the camera picture could be on its side. It’s upright now. Sorry about that!",
    ]),
    ("1.0.9", "December 2026", [
        "Text, stickers, confetti, fireworks, sparklers, snow and hearts over your videos: move, turn and resize them with your fingers.",
        "Video looks: old film, faded, warm, cold, black and white, punchy.",
        "Several songs and voice-overs in one movie, each where you want it, and every clip’s sound with smooth fades.",
        "A movie from just one moment.",
        "Hold the shutter to record.",
        "Slow motion at 120 or 240 fps, and 30 or 60 fps video.",
        "Video stabilization.",
        "Add stickers and effects right on the camera, before or while you film.",
        "Take a moment from the Lock Screen without unlocking.",
        "Trim a video’s ends after you take it.",
        "Keep only one of a moment’s two cameras.",
        "A moment that’s just a voice note.",
        "Journaling Suggestions bring in everything: photos, videos, workouts, songs, places.",
        "Lock moments, days and collections with a pattern or Face ID.",
        "A hidden vault that shows nowhere until you open it.",
        "Your moments as a Mosaic, with a date tab to jump through the months.",
        "A waiting surprise on the Lock Screen.",
        "Smoother scrolling.",
    ]),
    ("1.0.8", "December 2026", [
        "Log a mood: a new item in Add a moment. Pick one of five faces, add a few words if you like, and the day keeps how it felt.",
        "Add to MimoDays from any app: share photos, Live Photos, videos or text, and they become moments. Import from Photos is now in Add a moment too.",
        "Finer control over how many seconds a video lasts.",
        "Optional auto-record when the camera opens from a surprise or a control.",
        "Movies take every kind of moment: videos, photos, Live Photos, moments in words and moods. One second per day now gives each day exactly one second.",
        "Your year as a movie: from December 31, MimoDays suggests it, ready in 9:16 for TikTok, Instagram Reels and YouTube Shorts.",
        "Lock Screen and StandBy widgets, and widgets now update as soon as you save a moment. On this day no longer waits a year: until there’s a moment from past years, it shows an earlier one.",
        "Voice notes are written down for you on iOS 26 and later, in 17 languages.",
        "A Focus filter, and Playing at once can now be turned off.",
        "Small celebrations at milestones.",
        "Fixes: with the selfie window hidden, your face never becomes the photo; Retake asks before dropping a take with tags or a mood; a saved surprise no longer looks unanswered; plus fixes for VoiceOver and Voice Control.",
    ]),
    ("1.0.7", "December 2026", [
        "The camera in one press: open it from the Lock Screen, Control Center, Siri or the Action button.",
        "Widgets: On this day and Random memory on your Home Screen.",
        "Moments in words: write a moment when there’s nothing to film.",
        "From your photo library: bring in photos, Live Photos with their motion, and videos. On a day with no moment yet, MimoDays offers what you took that day.",
        "Journaling Suggestions: start a moment from a suggestion iOS makes on your iPhone.",
        "Tags and mood: mark a moment your way and find it again in Search.",
        "Hide from memories: keep a moment or a whole day out of On this day, widgets and automatic movies.",
        "Then &amp; Now: capture the same scene again and see both side by side.",
        "One second a day: a movie of your month or year, one beat per day.",
        "Remind me later on a surprise, and an optional reminder at a fixed time on a day without one.",
        "On iOS 26, movies keep exporting when you leave the app.",
        "Zoom and tap to focus in the camera, and a choice of video size to keep your library smaller.",
        "Storage: Make smaller shrinks older videos, and Move originals keeps the full-size files in a Files folder or on a drive, with a compact copy on your iPhone.",
        "Many fixes for VoiceOver, Voice Control, larger text and right-to-left languages.",
    ]),
    ("1.0.5", "November 2026 · the first release", [
        "A surprise at a random moment: a notification asks you to capture what’s around you, right then. You choose how often, on which days and between which hours.",
        "Both cameras at once: the scene in front of you and your face in a small window, on iPhones that can use both cameras together.",
        "Photos and videos with a caption, a note or a voice note. The time is kept automatically; the place only if you want it.",
        "Memories by date and place: a calendar, a map, a timeline, Collections and On this day.",
        "Movies: pick a month, a year, a place or any stretch of time, and MimoDays makes a short movie with your captions and voices. Trim it, reorder it, add music and export it.",
        "Private by design: no account, no feed, no ads, no tracking. Your moments stay on your iPhone, App Lock keeps them behind Face ID, and backups are files you keep.",
        "22 languages, and you can switch the language in Settings.",
    ]),
]

COMING = [
    "A new Today screen.",
    "Full-size originals in your own iCloud, with a smaller copy on your iPhone.",
    "MimoDays on Apple Watch.",
    "Subtitles from what’s said in your videos. This one is being explored first, so it may change.",
    "Live Photos in the MimoDays camera. This one is being explored first, so it may change.",
]

# ---- Comparisons --------------------------------------------------------------------------------------------------

NM = "Not mentioned"
ROWS = ["Price", "Account needed", "Where your moments live", "A reminder at a random moment", "Both cameras at once",
        "What you can keep", "Movies made from your moments", "One second per day", "On this day", "Map of places",
        "Social feed", "Ads and tracking", "Devices", "Languages"]
MIMODAYS = ["Every feature is free. A tip is optional and unlocks nothing.", "No", "On your iPhone. Backups are files you keep.",
            "Yes, at a random time within the hours you choose", "Yes, on iPhones that can use both together",
            "Photos, videos, moments in words, voice notes and moods", "Yes: a month, a year, a trip or a place, with music, text, effects and voice-overs. No watermark.",
            "Yes", "Yes", "Yes", "None", "None", "iPhone and iPad", "22"]
NO_TRACKING = "No tracking label on its App Store page"

APPS = [
    {
        "slug": "1-second-everyday", "name": "1 Second Everyday",
        "intro": "1 Second Everyday made the idea of filming one second a day famous. It puts those seconds together into a movie. MimoDays sends you a surprise reminder during the hours you choose. You can film what’s happening, take a photo or leave yourself a voice note.",
        "cells": ["Free app. 1SE Pro is $9.99 a month or $49.99 a year, with a lifetime option.", NM,
                  "Cloud backup with Pro", "Reminders, but random timing isn’t mentioned", NM,
                  "Video clips with notes", "Yes, it’s the core of the app", "Yes, it’s the core of the app", NM, NM,
                  "No feed. Share links, and invite friends with Pro.", NO_TRACKING, "iPhone and Android",
                  "1 (English)"],
        "strong": ["It’s been around for years and has 4.8 stars from 49K ratings in the US.",
                   "It runs on Android too.",
                   "With Pro, you and your friends can add clips to the same project."],
        "different": ["You choose the hours. MimoDays picks a random time to remind you. Busy? Skip it. You won’t lose anything.",
                      "Both cameras at once: what was in front of you and how it felt, in one moment.",
                      "Some days, a photo or a few words are enough. You can also record a voice note.",
                      "Every feature is free. There’s no subscription.",
                      "22 languages."],
        "which": "If you like the idea of filming one second every day or you use Android, 1 Second Everyday is a good fit. Try MimoDays if you want a free, private diary with surprise reminders. You can also turn a whole trip into a movie, add your favorite songs and record a voice-over.",
    },
    {
        "slug": "bereal", "name": "BeReal",
        "intro": "Once a day, BeReal sends you a surprise notification. You take a photo with both cameras and share it with friends. MimoDays gives you the same surprise, but the moment stays in your private diary. On supported iPhones, both cameras capture what was in front of you and how it felt.",
        "cells": ["Free, with ads. A paid No Ads option in the US.", "Yes: phone number, name, email and date of birth",
                  "On BeReal’s servers", "Yes, once a day, with two minutes to post on time; late posts are allowed", "Yes", "Photos and videos with captions",
                  NM, NM, "A Memories archive of your posts", NM, "Yes: friends, Friends of Friends and chat",
                  "Ads in the free app", "iPhone and Android", "Not checked"],
        "strong": ["You get a glimpse of your friends’ day, even if they’re just making dinner.",
                   "You and your friends get the same daily surprise. Both cameras capture the moment."],
        "different": ["Nobody else sees your diary. There’s no feed to keep up with.",
                      "Your moments stay on your iPhone. You don’t need an account, and the app has no ads or analytics.",
                      "There’s no two-minute timer. Busy? Skip it. Nothing is lost.",
                      "You can record a video, write a note or leave a voice note. Turn a month or a trip into a movie and add music or a voice-over. You can also find old moments on the map or see them again in On this day."],
        "which": "Choose BeReal if you want to see what your friends are up to and share your day with them. Choose MimoDays if you’d rather keep those moments to yourself and make a movie to watch a year from now.",
    },
    {
        "slug": "day-one", "name": "Day One",
        "intro": "Day One is a journal for writing. You can start an entry on your phone and finish it on your Mac. MimoDays is a video diary. It surprises you with a reminder to film a little of your day. Later, you can turn those clips into a movie.",
        "cells": ["Free Basic plan. Silver is $49.99 a year, Gold $74.99 a year.", "For sync and backups",
                  "Day One’s cloud, end-to-end encrypted", "Reminders, but random timing isn’t mentioned", NM,
                  "Text and photos; video and audio with a paid plan", NM, NM, "Yes", "Yes",
                  "No feed. Private shared journals.", NO_TRACKING, "iPhone, iPad, Mac, Android, the web and more",
                  "26"],
        "strong": ["Day One has 4.8 stars from 119K ratings on the US App Store.",
                   "It syncs across iPhone, iPad, Mac, Android and the web.",
                   "You can share a journal with people you choose."],
        "different": ["You choose the hours. MimoDays picks a random time to remind you to film what’s around you. Busy? Skip it. You lose nothing.",
                      "Both cameras at once: what was in front of you and how it felt, in one moment.",
                      "Turn a month or a trip into a movie. Add your favorite songs, tell the story in your own voice or let it snow over the last scene.",
                      "You can record videos and voice notes for free. You don’t need an account."],
        "which": "If you like writing long entries and reading them on different devices, Day One is a good fit. If you’d rather film a few seconds of your walk home and watch a whole month of those walks together, try MimoDays.",
    },
    {
        "slug": "journey", "name": "Journey",
        "intro": "Journey lets you write in the same journal on your phone and computer. It syncs through Journey Cloud Sync or your Google Drive. MimoDays keeps your diary on your iPhone. It surprises you with a reminder, and you can record with both cameras on supported iPhones. Later, you can turn those moments into a movie.",
        "cells": ["Free. Membership costs $6.99 a month, $49.99 a year or $199 for life.", "Sign-in for cloud features",
                  "Journey Cloud Sync or your Google Drive", "A daily reminder; random timing not mentioned", NM,
                  "Text, photos, videos and audio", NM, NM, "Throwback reminders", "Yes",
                  "No feed. Shared journals and web links.", NO_TRACKING,
                  "iPhone, iPad, Mac, Android, Windows and the web", "16"],
        "strong": ["You can use Journey on iPhone, iPad, Mac, Android and Windows, or in a browser.",
                   "You can keep a journal together or send someone a link to an entry."],
        "different": ["You choose the hours. MimoDays picks a random time to remind you. Busy? Skip it. You won’t lose anything.",
                      "On supported iPhones, you can use both cameras at once to capture what was in front of you and how it felt. Later, you can make a movie of a trip and add music or record your own voice-over.",
                      "Every feature is free. You don’t need an account.",
                      "22 languages."],
        "which": "If you like to write on your phone and finish an entry on your Windows computer or in a browser, Journey is a good fit. If you’d like to film little moments on your iPhone and make a movie of your month, try MimoDays.",
    },
    {
        "slug": "daylio", "name": "Daylio",
        "intro": "In Daylio, you tap to record how you feel and what you did. Charts help you spot patterns over time. In MimoDays, you can film a rainy walk home and hear the rain again months later.",
        "cells": ["Free. You can subscribe to Premium or pay $59.99 once for lifetime access.", NM, "On your phone, with an optional backup",
                  "Reminders, but random timing isn’t mentioned", NM, "Moods, activities, text, photos and voice memos",
                  NM, NM, "Yes", NM, "No feed. You can share entries with others.", NO_TRACKING, "iPhone, iPad, Apple Watch and Android",
                  "47"],
        "strong": ["Tracking your mood takes seconds, and the charts show patterns over time.",
                   "Daylio is available in 47 languages and works on Apple Watch and Android."],
        "different": ["On supported iPhones, you can use both cameras at once to capture what you saw and how it felt. Add a few words or a voice note if you like.",
                      "You choose the hours. MimoDays sends a surprise notification at a random time within them. Busy? Skip it. You lose nothing.",
                      "You can turn a trip into a movie, add a few songs and record your own voice-over. You can also look back through your diary on a map or a calendar.",
                      "Every feature is free."],
        "which": "If you want to track your mood and see the patterns in charts, Daylio is great at that. If you’d like to see and hear your days again and turn a month of them into a movie, try MimoDays.",
    },
    {
        "slug": "diarium", "name": "Diarium",
        "intro": "Diarium lets you keep a private journal on your phone or computer. You don’t need an account or a subscription. MimoDays is a private video diary for iPhone and iPad. It surprises you with a reminder to record a little of your day.",
        "cells": ["Free. Pro costs $14.99 as a one-time purchase. No subscription.", "No", "On your device; sync to your own cloud with Pro",
                  "A daily reminder at a time you choose", NM, "Text, photos, videos and audio", NM, NM, "Yes", "Yes",
                  "No feed. You can share entries with others.", "No ads", "iPhone, iPad, Mac, Android and Windows", "36"],
        "strong": ["It runs on Windows and Android as well as Apple devices.",
                   "With Pro, you can sync your journal through a cloud service you already use."],
        "different": ["You choose the hours. MimoDays picks a random time to send you a reminder. Busy? Skip it. You won’t lose anything.",
                      "Both cameras at once: what was in front of you and how it felt, in one moment.",
                      "Turn a month or a trip into a movie. Add your favorite songs, tell the story in your own voice or let it snow over the last scene.",
                      "Every feature is free, with nothing to unlock."],
        "which": "If you like to write on your phone and finish an entry on your Windows PC, Diarium is a good fit. If you’d rather film little moments on your iPhone and make a movie of your month, try MimoDays.",
    },
    {
        "slug": "apple-journal", "name": "Apple Journal",
        "intro": "Apple’s Journal app comes with your iPhone and suggests things from your day to write about. MimoDays can use those suggestions too. It also sends a reminder at a random time. On supported iPhones, both cameras can capture what you saw and how it felt.",
        "cells": ["Free, part of iPhone", "An Apple Account for iCloud sync", "On your iPhone, with optional iCloud sync",
                  "Scheduled reminders or reminders based on your routine. The timing isn’t random.", NM,
                  "Text, photos, videos and audio", NM, NM, NM, "Yes", NM, NO_TRACKING, "iPhone, iPad and Mac",
                  "Not checked"],
        "strong": ["It’s free and comes with your iPhone.",
                   "Journaling Suggestions can give you something to write about, like a place you visited.",
                   "Entries can sync through iCloud."],
        "different": ["You pick the hours. MimoDays picks a random time to remind you. Busy? Skip it.",
                      "On supported iPhones, you can use both cameras at once to capture what was in front of you and how it felt. Later, you can make a movie of a trip and add music or record your own voice-over.",
                      "Turn a month or a trip into a movie. Add a few songs, record a voice-over or make it look like old film.",
                      "You can also use Apple’s Journaling Suggestions to start an entry in MimoDays."],
        "which": "If you like writing about your day, Apple Journal is already on your iPhone. If you’d like to film little moments and turn them into a movie with music and your own voice, try MimoDays.",
    },
]


def shell(title, description, path, main, current=None):
    """The support page around new content: same head, header and footer, in the look of the home page."""
    source = (PUBLIC / "support" / "index.html").read_text()
    source = re.sub(r"\n?[ \t]*<!-- i18n:(\w+) -->.*?<!-- /i18n:\1 -->", "", source, flags=re.S)
    url = f"{SITE}{path}"
    old_title = re.search(r"<title>([^<]*)</title>", source).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', source).group(1)
    source = source.replace(f"<title>{old_title}</title>", f"<title>{title}</title>")
    source = source.replace(f'content="{old_title}"', f'content="{html.escape(title, quote=True)}"')
    source = source.replace(f'content="{old_desc}"', f'content="{html.escape(description, quote=True)}"')
    source = source.replace(f"{SITE}/support/", url)
    source = re.sub(r"<main id=\"main\">.*?</main>", lambda _: f'<main id="main">\n{main}\n  </main>', source, flags=re.S)
    source = source.replace(' aria-current="page"', "")
    if current:
        source = source.replace(f'<a href="{current}">', f'<a href="{current}" aria-current="page">', 1)
    return source


# Photo pieces from the home page, with their sizes; each page picks three that fit its topic.
PIECES = {"baking": (440, 543), "blossom": (349, 383), "cake": (400, 527), "cat": (440, 475), "coffee": (540, 362),
          "dinner": (349, 383), "dog": (319, 464), "hike": (440, 458), "market": (380, 443), "picnic": (380, 413),
          "rain": (349, 476), "sea": (480, 347), "snow": (349, 383), "snowdog": (319, 439), "train": (440, 319)}


def piece(name, lazy=True):
    w, h = PIECES[name]
    lazy = ' loading="lazy"' if lazy else ""
    return f'<img src="/assets/home/{name}.webp" alt="" width="{w}" height="{h}"{lazy}>'


def pieces(names):
    return f'<div class="gpieces" aria-hidden="true">{"".join(piece(n, lazy=False) for n in names)}</div>'


def hero(eyebrow, title, lead, names, extra=""):
    """The top of every page: words on the left, three photo pieces on the right."""
    return f"""    <section class="fhero ghero" aria-labelledby="page-title">
      <div class="wrap fhero__row">
        <div class="fhero__words">
          <p class="eyebrow">{eyebrow}</p>
          <h1 class="h1" id="page-title">{title}</h1>
          <p class="lead">{lead}</p>{extra}
        </div>
        <div class="fhero__view">{pieces(names)}</div>
      </div>
    </section>"""


def cards(items, title=None):
    """Cards with a photo piece, a linked title and a line. The title link keeps the old list's text, so it keeps
    its translations; the whole card is clickable."""
    lis = "\n".join(
        f'          <li class="card"><div class="card__in cut" data-radius="26" data-amp="4">{piece(pic)}'
        f'<h3><a href="{href}">{name}</a></h3>' + (f"<p>{line}</p>" if line else "") + "</div></li>"
        for href, name, line, pic in items)
    head = f'\n        <h2 class="h2" id="cards-title">{title}</h2>' if title else ""
    label = ' aria-labelledby="cards-title"' if title else ""
    cls = "reads" if title else "reads reads--list"
    return f"""    <section class="{cls}"{label}>
      <div class="wrap">{head}
        <ul class="cards">
{lis}
        </ul>
      </div>
    </section>"""


def last(title=None, lead=None, store=STORE):
    """The home page's ending; a guide brings its own words."""
    home = (PUBLIC / "index.html").read_text()
    block = re.search(r'    <section class="last".*?</section>', home, re.S).group(0)
    if title:
        block = re.sub(r'(<h2 class="h2" id="final-title">).*?(</h2>)', lambda m: m.group(1) + title + m.group(2), block, flags=re.S)
        block = re.sub(r'(<p class="lead">).*?(</p>)', lambda m: m.group(1) + lead + m.group(2), block, flags=re.S)
        block = block.replace(f'href="{STORE}"', f'href="{store}"')
    return block


STAR = '<img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">'


def whats_new():
    blocks = []
    for version, when, items in RELEASES:
        lis = "\n".join(f"            <li>{i}</li>" for i in items)
        vid = "v" + version.replace(".", "")
        blocks.append(f"""          <section class="release cut" data-radius="26" data-amp="3" aria-labelledby="{vid}">
            <p class="release__when">{when}</p>
            <h2 class="h3" id="{vid}">Version {version}</h2>
            <ul>
{lis}
            </ul>
          </section>""")
    coming = "\n".join(f"            <li>{i}</li>" for i in COMING)
    main = f"""{hero(STAR + "Updates", "What’s new in MimoDays", "Every version and what it brought, and what I’m working on next. Every feature is free, and so is every update.", ("cake", "blossom", "coffee"))}

    <section class="news">
      <div class="wrap news__row">
        <div class="news__next cut" data-radius="30" data-amp="4">
          <h2 class="h3" id="next">Coming next</h2>
          <p>Planned for the next versions, in no particular order. No dates: each one ships when it’s ready.</p>
          <ul class="next">
{coming}
          </ul>
          <p>Have an idea? Write to <a href="mailto:mimodays@mrmaier.com">mimodays@mrmaier.com</a>.</p>
        </div>
        <div class="news__list">
{chr(10).join(blocks)}
        </div>
      </div>
    </section>

{last()}"""
    return shell("What’s new in MimoDays: updates and release notes",
                 "Every MimoDays version and what it brought, from the first release, and what’s coming next. Every update is free.",
                 "/whats-new/", main, "/whats-new/")


# Three photo pieces per comparison; the first one also goes on its card.
COMPARE_PIECES = {"1-second-everyday": ("snow", "dog", "sea"), "bereal": ("dinner", "coffee", "hike"),
                  "day-one": ("coffee", "train", "blossom"), "journey": ("train", "sea", "picnic"),
                  "daylio": ("rain", "cake", "baking"), "diarium": ("blossom", "market", "cat"),
                  "apple-journal": ("picnic", "snowdog", "coffee")}


def compare_page(app):
    name = app["name"]
    if not len(ROWS) == len(MIMODAYS) == len(app["cells"]):
        raise SystemExit(f"{name}: {len(app['cells'])} cells for {len(ROWS)} rows")
    rows = "\n".join(
        f'              <tr><th scope="row">{r}</th><td>{m}</td><td>{c}</td></tr>'
        for r, m, c in zip(ROWS, MIMODAYS, app["cells"]))
    strong = "\n".join(f"            <li>{s}</li>" for s in app["strong"])
    different = "\n".join(f"            <li>{s}</li>" for s in app["different"])
    others = [a for a in APPS if a is not app]
    start = APPS.index(app) % len(others)
    others = (others[start:] + others[:start])[:3]
    main = f"""{hero('<a href="/compare/">Compare</a>', f"MimoDays vs {name}", app["intro"], COMPARE_PIECES[app["slug"]])}

    <section class="cmp" aria-labelledby="side-title">
      <div class="wrap">
        <h2 class="h2" id="side-title">Side by side</h2>
        <div class="compare-table cut" data-radius="28" data-amp="4" role="region" tabindex="0" aria-labelledby="compare-caption">
          <table>
            <caption class="visually-hidden" id="compare-caption">MimoDays and {name} side by side</caption>
            <thead>
              <tr><td></td><th scope="col">MimoDays</th><th scope="col">{name}</th></tr>
            </thead>
            <tbody>
{rows}
            </tbody>
          </table>
        </div>
        <p class="compare-note">I checked each app’s App Store page and website on {CHECKED}. Prices are in US dollars. “Not mentioned” means I couldn’t find it in either place.</p>
      </div>
    </section>

    <section class="cmp-two">
      <div class="wrap cmp-two__row">
        <div class="cmp-card cmp-card--them cut" data-radius="30" data-amp="4">
          <h2 class="h3">Where {name} is strong</h2>
          <ul>
{strong}
          </ul>
        </div>
        <div class="cmp-card cmp-card--us cut" data-radius="30" data-amp="4">
          <h2 class="h3">What MimoDays does differently</h2>
          <ul>
{different}
          </ul>
        </div>
      </div>
    </section>

    <section class="prose cmp-which">
      <div class="wrap prose__col">
        <h2>Which one is for you</h2>
        <p>{app["which"]}</p>
        <p class="compare-note">{name} is a trademark of its owner. MimoDays isn’t affiliated with it. Something out of date? Write to <a href="mailto:mimodays@mrmaier.com">mimodays@mrmaier.com</a>.</p>
      </div>
    </section>

{cards([(f"/compare/{a['slug']}/", f"MimoDays vs {a['name']}", "", COMPARE_PIECES[a["slug"]][0]) for a in others], "Read next")}

{last()}"""
    # Titles name the search people make ("<app> alternative"); the page itself says "MimoDays vs <app>".
    return shell(f"{name} alternative: MimoDays vs {name}",
                 f"Looking for {'an' if name[0] in 'AEIOU' else 'a'} {name} alternative? MimoDays and {name} side by side: price, privacy, cameras, movies and more. Checked on {CHECKED}.",
                 f"/compare/{app['slug']}/", main)


def compare_index():
    items = [(f"/compare/{a['slug']}/", f"MimoDays vs {a['name']}", a["intro"], COMPARE_PIECES[a["slug"]][0]) for a in APPS]
    main = f"""{hero(STAR + "Compare", "MimoDays and other apps", "See how MimoDays compares with other diary, journal and one-second-a-day apps. Find out what each app costs, where it keeps your memories and what it does well.", ("coffee", "picnic", "train"), f'<p class="hero__free">I checked each app’s App Store page and website on {CHECKED}.</p>')}

{cards(items)}

{last()}"""
    return shell("Diary and journal app alternatives: MimoDays compared",
                 "Compare MimoDays with 1 Second Everyday, BeReal, Day One, Journey, Daylio, Diarium and Apple Journal. See prices, privacy details and features.",
                 "/compare/", main, "/compare/")


# ---- Guides --------------------------------------------------------------------------------------------------------
# Each guide is a small Markdown file in guides/: front matter (slug, order, published, title, description), then
# # heading, paragraphs, lists, tables, ![alt](/assets/guides/x.jpg) pictures, [[store]] for an App Store badge, and
# after a closing --- line the call to action: **Heading.** [link text](App Store link) — lead.
# Translations go through i18n.py like every other page; the Russian guide texts were approved by Andrew.

GUIDES_DIR = ROOT / "guides"


def badge(href):
    return (f'<a class="store" href="{href}"><img src="/assets/badges/app-store-en.svg" '
            'alt="Download on the App Store" width="120" height="40"></a>')


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: f'<a href="{m.group(2)}"{" download" if m.group(2).endswith(".png") else ""}>{m.group(1)}</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<em>\1</em>", text)
    return text


def guide_body(body, store):
    """Markdown blocks to the site's markup."""
    out, lines, i = [], body.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.strip() == "[[store]]":
            out.append(f'      <p class="guide-store">{badge(store)}</p>')
            i += 1
        elif line.strip() == "[[calendar]]":
            out.append("""      <section class="year-cal" aria-label="Calendar of prompts">
        <div class="year-cal__panel cut" data-radius="26" data-amp="3" aria-live="polite">
          <p class="year-cal__label">Today’s prompt</p>
          <p class="year-cal__date"></p>
          <p class="year-cal__prompt"></p>
        </div>
        <div class="year-cal__months"></div>
        <div class="year-cal__tip" role="tooltip" hidden></div>
      </section>
      <script src="/assets/calendar.js" defer></script>""")
            i += 1
        elif m := re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line.strip()):
            out.append(f'      <figure class="guide-shot cut" data-radius="30" data-amp="3"><img src="{m.group(2)}" '
                       f'alt="{html.escape(m.group(1), quote=True)}" width="552" height="1200" loading="lazy"></figure>')
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head = "".join(f'<th scope="col">{inline(c)}</th>' for c in rows[0][1:])
            body_rows = "\n".join(
                f'              <tr><th scope="row">{inline(r[0])}</th>' + "".join(f"<td>{inline(c)}</td>" for c in r[1:]) + "</tr>"
                for r in rows[1:])
            out.append(f"""      <div class="compare-table cut" data-radius="24" data-amp="3" role="region" tabindex="0">
        <table>
          <thead>
            <tr><td></td>{head}</tr>
          </thead>
          <tbody>
{body_rows}
          </tbody>
        </table>
      </div>""")
        elif m := re.match(r"^(#{1,2}) (.*)$", line):
            tag = "h1" if len(m.group(1)) == 1 else "h2"
            text, anchor = re.match(r"^(.*?)(?: \{#([a-z0-9-]+)\})?$", m.group(2)).groups()
            ident = f' id="{anchor}"' if anchor else ""
            out.append(f"      <{tag}{ident}>{inline(text)}</{tag}>")
            i += 1
        elif re.match(r"^- ", line) or re.match(r"^\d+\. ", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items = []
            while i < len(lines) and re.match(r"^(\d+\.|-) ", lines[i]):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            # A numbered list may go on after a heading (6., 7., ...): it keeps its numbers.
            first = int(re.match(r"^(\d+)\.", line).group(1)) if ordered else 1
            start = f' start="{first}"' if first != 1 else ""
            lis = "\n".join(f"        <li>{inline(x)}</li>" for x in items)
            out.append(f"      <{tag}{start}>\n{lis}\n      </{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#|- |\d+\. |\||!\[|\[\[)", lines[i]):
                para.append(inline(lines[i].strip()))
                i += 1
            text = "<br>".join(para)
            cls = ' class="compare-note"' if re.fullmatch(r"<em>.*</em>", text) else ""
            out.append(f"      <p{cls}>{text}</p>")
    return "\n".join(out)


def read_guide(path):
    source = path.read_text()
    front, rest = re.match(r"(?s)^---\n(.*?)\n---\n(.*)$", source).groups()
    meta = dict(re.findall(r"^(\w+): (.*)$", front, re.M))
    body, _, tail = rest.rpartition("\n---\n")
    cta = re.match(r"^\*\*(.+?)\*\*\s*\[[^\]]*\]\(([^)]+)\)\s*[—-]\s*(.*)$", tail.strip().split("\n")[0])
    meta["cta_title"], meta["store"], meta["cta_lead"] = cta.group(1), cta.group(2), cta.group(3)
    meta["footnote"] = "\n".join(tail.strip().split("\n")[1:]).strip()
    meta["body"] = body
    meta["h1"] = re.search(r"^# (.*)$", body, re.M).group(1)
    return meta


def guides():
    return sorted((read_guide(p) for p in GUIDES_DIR.glob("*.md")), key=lambda g: int(g["order"]))


def today():
    """The publishing day (UTC). TODAY=YYYY-MM-DD pretends another day; GUIDES_ALL=1 publishes every guide (checks)."""
    import datetime
    import os
    if os.environ.get("GUIDES_ALL"):
        return "9999-12-31"
    return os.environ.get("TODAY") or datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def published(items):
    """Guides go live on their date: a queued guide has no page, no index entry and no sitemap URL yet."""
    return [g for g in items if g["published"] <= today()]


# Three photo pieces per guide, by topic; the first one also goes on its card.
GUIDE_PIECES = {
    "1-second-a-day-video": ("dog", "snow", "sea"), "1-second-everyday-alternatives": ("train", "coffee", "blossom"),
    "baby-first-year-video": ("cake", "picnic", "snowdog"), "dual-camera-iphone": ("hike", "market", "coffee"),
    "everyday-life-video-reels-tiktok": ("market", "dinner", "rain"), "hide-photos-iphone": ("cat", "coffee", "rain"),
    "mood-journal-iphone": ("rain", "coffee", "blossom"), "memory-journal-ideas": ("picnic", "cake", "train"),
    "movie-from-iphone-videos-voice-notes": ("sea", "hike", "cake"), "pattern-lock-iphone": ("cat", "baking", "snow"),
    "30-day-photo-challenge": ("blossom", "dog", "baking"), "photo-a-day-challenge": ("snow", "cake", "sea"),
    "private-bereal-for-yourself": ("dinner", "coffee", "hike"),
    "private-diary-app-iphone": ("cat", "coffee", "rain"), "travel-diary-iphone-map": ("train", "sea", "hike"),
    "video-diary-iphone": ("coffee", "dog", "market"), "video-diary-prompts": ("rain", "baking", "dog"),
    "year-in-review-video-iphone": ("snow", "cake", "blossom"),
}


def guide_card(g):
    return (f"/guides/{g['slug']}/", inline(g["h1"]), html.escape(g["description"], quote=False), GUIDE_PIECES[g["slug"]][0])


def guide_page(g, items=()):
    body = re.sub(r"^# .*\n+", "", g["body"].lstrip("\n"), count=1)
    lead = ""
    first, _, rest = body.partition("\n\n")
    if first.strip() and not re.match(r"^(#|- |\d+\. |\||!\[|\[\[)", first):
        lead, body = "<br>".join(inline(x.strip()) for x in first.split("\n")), rest
    note = guide_body(g["footnote"], g["store"]) if g["footnote"] else ""
    others = [x for x in items if x["slug"] != g["slug"]]
    if others:
        at = next((n for n, x in enumerate(items) if x["slug"] == g["slug"]), 0) % len(others)
        others = (others[at:] + others[:at])[:3]
    cta_lead = g["cta_lead"][:1].upper() + g["cta_lead"][1:]
    main = f"""{hero('<a href="/guides/">Guides</a>', inline(g["h1"]), lead, GUIDE_PIECES[g["slug"]])}

    <article class="prose guide">
      <div class="wrap prose__col">
{guide_body(body, g["store"])}
{note}
      </div>
    </article>
""" + (cards([guide_card(x) for x in others], "Read next") + "\n\n" if others else "") + last(inline(g["cta_title"]), inline(cta_lead), g["store"])
    page = shell(g["title"], g["description"], f"/guides/{g['slug']}/", main)
    return page.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)


def guides_index(items):
    main = f"""{hero(STAR + "Guides", "Guides: video diary, movies and everyday moments", "How to keep a video diary on iPhone, make a movie of your month or year, and keep everyday moments just for you.", ("rain", "picnic", "cake"))}

{cards([guide_card(g) for g in items])}

{last()}"""
    return shell("Guides: video diary, everyday moments and movies on iPhone",
                 "How-to guides for a video diary on iPhone: what to film, how to make a movie of your month or year, private alternatives to BeReal and 1 Second Everyday.",
                 "/guides/", main, "/guides/")


def latest_guides(items, count=3):
    """Puts the newest published guides on the home page, between the questions and the final call."""
    newest = sorted(items, key=lambda g: (g["published"], g["order"]), reverse=True)[:count]
    lis = "\n".join(
        f'          <li class="compare-list__item cut" data-radius="22" data-amp="3"><a href="/guides/{g["slug"]}/">{inline(g["h1"])}</a></li>'
        for g in newest)
    block = f"""    <!-- latest-guides -->
    <section class="latest" aria-labelledby="latest-title">
      <div class="wrap">
        <p class="eyebrow" id="latest-title"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Guides</p>
        <ul class="compare-list">
{lis}
        </ul>
        <p class="latest__all"><a href="/guides/">All guides</a></p>
      </div>
    </section>
    <!-- /latest-guides -->"""
    home = PUBLIC / "index.html"
    text = re.sub(r"    <!-- latest-guides -->.*?<!-- /latest-guides -->", lambda m: block, home.read_text(), count=1, flags=re.S)
    home.write_text(text)


def write(path, text):
    out = PUBLIC / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    write("whats-new/index.html", whats_new())
    write("compare/index.html", compare_index())
    for app in APPS:
        write(f"compare/{app['slug']}/index.html", compare_page(app))
    import shutil
    every = guides()
    items = published(every)
    write("guides/index.html", guides_index(items))
    latest_guides(items)
    for g in items:
        write(f"guides/{g['slug']}/index.html", guide_page(g, items))
    # A guide moved to a later date leaves no page behind, in any language.
    for g in every:
        if g not in items:
            for folder in [PUBLIC / "guides" / g["slug"], *PUBLIC.glob(f"*/guides/{g['slug']}")]:
                shutil.rmtree(folder, ignore_errors=True)
