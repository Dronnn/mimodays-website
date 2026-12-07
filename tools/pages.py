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
SITE = "https://mimodays.mrmaier.com"
STORE = "https://apps.apple.com/app/id6835025354"
CHECKED = "1 December 2026"

# ---- What's new ---------------------------------------------------------------------------------------------------

RELEASES = [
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
MIMODAYS = ["Free, every feature. An optional tip unlocks nothing.", "No", "On your iPhone. Backups are files you keep.",
            "Yes, that’s the idea: a surprise at a random moment", "Yes, on iPhones that can use both together",
            "Photos, videos and moments in words, with notes and voice notes", "Yes: a month, a year, a place or any stretch of time",
            "Yes", "Yes", "Yes", "None", "None", "iPhone and iPad", "22"]
NO_TRACKING = "No tracking label on its App Store page"

APPS = [
    {
        "slug": "1-second-everyday", "name": "1 Second Everyday",
        "intro": "1 Second Everyday is the app behind the one-second-a-day idea: film a little every day, and it strings the seconds together. MimoDays comes at everyday memories from another side: a surprise at a random moment, both cameras, and photos, notes and voice next to video.",
        "cells": ["Free app. 1SE Pro is $9.99 a month or $49.99 a year, with a lifetime option.", NM,
                  "Cloud backup with Pro", "Reminders; random timing not mentioned", NM,
                  "Video clips with notes", "Yes, it’s the core of the app", "Yes, it’s the core of the app", NM, NM,
                  "No feed. Share links, and invite friends with Pro.", NO_TRACKING, "iPhone and Android",
                  "1 (English)"],
        "strong": ["It made one second a day famous and has kept it going for years, with 4.8 stars from 49K ratings in the US.",
                   "It runs on Android too.",
                   "With Pro, friends can add to a project together."],
        "different": ["You don’t pick your second. A surprise comes at a random moment, so you keep a real piece of an ordinary day.",
                      "Both cameras at once: the scene and your face in one moment.",
                      "Photos, notes and voice notes, not just video.",
                      "Every feature is free. There’s no subscription.",
                      "22 languages."],
        "which": "If you want a strict video habit of one second every day, or you use Android, 1 Second Everyday is made for that. If you’d rather be surprised, and keep photos, videos and words for free and in private, try MimoDays.",
    },
    {
        "slug": "bereal", "name": "BeReal",
        "intro": "BeReal sends everyone the same notification once a day and shares your front and back photo with your friends. MimoDays borrows the surprise and the two cameras, but keeps the moment for you alone.",
        "cells": ["Free, with ads. A paid No Ads option in the US.", "Yes: phone number, name, email and date of birth",
                  "On BeReal’s servers", "Yes, once a day, with two minutes to post", "Yes", "Photos and videos with captions",
                  NM, NM, "A Memories archive of your posts", NM, "Yes: friends, a discovery feed and chat",
                  "Ads in the free app", "iPhone and Android", "Not checked"],
        "strong": ["It’s made for friends: you see what they are doing right now.",
                   "The daily notification and the front-and-back photo are what it’s known for."],
        "different": ["It’s only for you: no friends, no feed, no followers, no likes.",
                      "No account, no ads, no tracking. Your moments stay on your iPhone.",
                      "No two-minute rush. Busy? Skip it, nothing is lost.",
                      "Videos, notes and voice notes, and moments become movies, with On this day and a map."],
        "which": "If you want to share the day with friends, BeReal is built for that. If you want the same surprise but a private diary that’s only yours, try MimoDays.",
    },
    {
        "slug": "day-one", "name": "Day One",
        "intro": "Day One is a well-known journal for writing, with sync across many devices. MimoDays is a camera-first diary: a surprise asks for a quick capture, and the moments become movies.",
        "cells": ["Free Basic plan. Silver is $49.99 a year, Gold $74.99 a year.", "For sync and backups",
                  "Day One’s cloud, end-to-end encrypted", "Reminders; random timing not mentioned", NM,
                  "Text and photos; video and audio with a paid plan", NM, NM, "Yes", "Yes",
                  "No feed. Private shared journals.", NO_TRACKING, "iPhone, iPad, Mac, Android, the web and more",
                  "26"],
        "strong": ["It’s one of the best-known journals, with 4.8 stars from 119K ratings in the US.",
                   "It syncs across iPhone, iPad, Mac, Android and the web.",
                   "You can share a journal with people you choose."],
        "different": ["You don’t sit down to write. A surprise asks for a quick capture of what’s around you.",
                      "Both cameras at once: the scene and your face in one moment.",
                      "Movies made from your moments.",
                      "Video and voice notes are free, like every feature. No account."],
        "which": "If you write long entries and want them on every device, Day One fits. If you’d rather catch small moments as they happen and watch them as a movie later, try MimoDays.",
    },
    {
        "slug": "journey", "name": "Journey",
        "intro": "Journey is a journal and diary that runs on almost any device and syncs through its own cloud or your Google Drive. MimoDays stays on your iPhone and starts with a surprise, both cameras and a movie at the end.",
        "cells": ["Free. Membership is $6.99 a month or $49.99 a year, or $199 for life.", "Sign-in for cloud features",
                  "Journey Cloud Sync or your Google Drive", "A daily reminder; random timing not mentioned", NM,
                  "Text, photos, videos and audio", NM, NM, "Throwback reminders", "Yes",
                  "No feed. Shared journals and web links.", NO_TRACKING,
                  "iPhone, iPad, Mac, Android, Windows and the web", "16"],
        "strong": ["It runs on almost everything, Windows and the web included.",
                   "Shared journals and links you can send."],
        "different": ["A surprise at a random moment instead of a fixed reminder.",
                      "Both cameras at once, and movies made from your moments.",
                      "Every feature is free, with no account.",
                      "22 languages."],
        "which": "If you need your journal on Windows or the web, Journey covers that. If you live on your iPhone and want small surprises that turn into a movie, try MimoDays.",
    },
    {
        "slug": "daylio", "name": "Daylio",
        "intro": "Daylio is a mood diary: a few taps for your mood and activities, then charts and statistics. MimoDays keeps the moments themselves: what you saw, who you were with, and how it sounded.",
        "cells": ["Free. Premium as a subscription, or $59.99 for life.", NM, "On your phone, with an optional backup",
                  "Reminders; random timing not mentioned", NM, "Moods, activities, text, photos and voice memos",
                  NM, NM, "Yes", NM, "No feed. You can share out.", NO_TRACKING, "iPhone, iPad, Apple Watch and Android",
                  "47"],
        "strong": ["Tracking your mood takes seconds, and the charts show patterns over time.",
                   "It speaks 47 languages and runs on Apple Watch and Android."],
        "different": ["It keeps the moment itself: a photo or video from both cameras, with a note or your voice.",
                      "A surprise at a random moment, not a set time.",
                      "Movies made from your moments, a map and a calendar.",
                      "Every feature is free."],
        "which": "If you want to track your mood and see the numbers, Daylio is great at that. If you want to see and hear your days again, try MimoDays.",
    },
    {
        "slug": "diarium", "name": "Diarium",
        "intro": "Diarium is a private journal on many platforms, with no account and no subscription. MimoDays shares that privacy and adds a surprise at a random moment, both cameras and movies.",
        "cells": ["Free. Pro is $14.99 once, no subscription.", "No", "On your device; sync to your own cloud with Pro",
                  "A daily reminder at a time you choose", NM, "Text, photos, videos and audio", NM, NM, "Yes", "Yes",
                  "No feed. You can share out.", "No ads", "iPhone, iPad, Mac, Android and Windows", "36"],
        "strong": ["It runs on Windows and Android as well as Apple devices.",
                   "With Pro it syncs through a cloud you already use."],
        "different": ["A surprise at a random moment instead of a reminder at a set time.",
                      "Both cameras at once: the scene and your face in one moment.",
                      "Movies made from your moments.",
                      "Every feature is free, with nothing to unlock."],
        "which": "If you write on a Windows PC or an Android phone, Diarium goes there. If your days happen on your iPhone and you want them captured by surprise and turned into a movie, try MimoDays.",
    },
    {
        "slug": "apple-journal", "name": "Apple Journal",
        "intro": "Apple’s Journal app comes with iPhone and suggests what to write about from your day. MimoDays asks at a random moment instead and keeps the scene with both cameras.",
        "cells": ["Free, part of iPhone", "An Apple Account for iCloud sync", "iCloud",
                  "Reminders on a schedule or at times it picks from your routine; not random", NM,
                  "Text, photos, videos and audio", NM, NM, NM, "Yes", NM, NO_TRACKING, "iPhone, iPad and Mac",
                  "Not checked"],
        "strong": ["It’s already on your iPhone and free.",
                   "Its Journaling Suggestions turn your day into ideas to write about.",
                   "Entries sync through iCloud."],
        "different": ["A surprise at a random moment, so the moment isn’t planned.",
                      "Both cameras at once, and movies made from your moments.",
                      "On this day, a calendar and Collections.",
                      "MimoDays can start a moment from a Journaling Suggestion too."],
        "which": "If you mostly write and want it built in, Apple Journal is right there. If you want to catch the moment itself and watch your year as a movie, try MimoDays.",
    },
]


def shell(title, description, path, main, current=None):
    """The support page around new content: same head, header and footer."""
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


CTA = f"""    <section class="final final--plain" aria-labelledby="final-title">
      <div class="wrap">
        <div class="final__panel cut" data-amp="4" data-radius="36">
          <img src="/assets/star.svg" alt="MimoDays" aria-hidden="true" width="17">
          <h2 class="h2" id="final-title">One ordinary day. <br>A story worth keeping.</h2>
          <p class="lead">Start collecting life’s little pieces with MimoDays.</p>
          <div class="cta-row">
            <a class="store" href="{STORE}"><img src="/assets/badges/app-store-en.svg" alt="Download on the App Store" width="120" height="40"></a>
            <span class="hand">Made for real life, not a highlight reel.</span>
          </div>
        </div>
      </div>
    </section>"""


def whats_new():
    blocks = []
    for version, when, items in RELEASES:
        lis = "\n".join(f"          <li>{i}</li>" for i in items)
        vid = "v" + version.replace(".", "")
        blocks.append(f"""      <section class="release cut" data-radius="26" data-amp="3" aria-labelledby="{vid}">
        <p class="release__when">{when}</p>
        <h2 id="{vid}">Version {version}</h2>
        <ul>
{lis}
        </ul>
      </section>""")
    coming = "\n".join(f"        <li>{i}</li>" for i in COMING)
    main = f"""    <article class="doc doc--wide">
      <p class="eyebrow"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Updates</p>
      <h1>What’s new in MimoDays</h1>
      <p class="intro">Every version and what it brought, and what I’m working on next. Every feature is free, and so is every update.</p>
      <h2 id="next">Coming next</h2>
      <p>Planned for the next versions, in no particular order. No dates: each one ships when it’s ready.</p>
      <ul class="next">
{coming}
      </ul>
      <p>Have an idea? Write to <a href="mailto:mimodays@mrmaier.com">mimodays@mrmaier.com</a>.</p>
{chr(10).join(blocks)}
    </article>
{CTA}"""
    return shell("What’s new in MimoDays: updates and release notes",
                 "Every MimoDays version and what it brought, from the first release, and what’s coming next. Every update is free.",
                 "/whats-new/", main, "/whats-new/")


def compare_page(app):
    name = app["name"]
    if not len(ROWS) == len(MIMODAYS) == len(app["cells"]):
        raise SystemExit(f"{name}: {len(app['cells'])} cells for {len(ROWS)} rows")
    rows = "\n".join(
        f'              <tr><th scope="row">{r}</th><td>{m}</td><td>{c}</td></tr>'
        for r, m, c in zip(ROWS, MIMODAYS, app["cells"]))
    strong = "\n".join(f"        <li>{s}</li>" for s in app["strong"])
    different = "\n".join(f"        <li>{s}</li>" for s in app["different"])
    main = f"""    <article class="doc doc--wide">
      <p class="eyebrow"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Compare</p>
      <h1>MimoDays vs {name}</h1>
      <p class="intro">{app["intro"]}</p>
      <h2>Side by side</h2>
      <div class="compare-table cut" data-radius="24" data-amp="3" role="region" tabindex="0" aria-labelledby="compare-caption">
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
      <p class="compare-note">Checked on {CHECKED} on each app’s App Store page and website. Prices are in US dollars. “Not mentioned” means neither said anything about it.</p>
      <h2>Where {name} is strong</h2>
      <ul>
{strong}
      </ul>
      <h2>What MimoDays does differently</h2>
      <ul>
{different}
      </ul>
      <h2>Which one is for you</h2>
      <p>{app["which"]}</p>
      <p class="compare-note">{name} is a trademark of its owner. MimoDays isn’t affiliated with it. Something out of date? Write to <a href="mailto:mimodays@mrmaier.com">mimodays@mrmaier.com</a>.</p>
      <p><a href="/compare/">All comparisons</a></p>
    </article>
{CTA}"""
    # Titles name the search people make ("<app> alternative"); the page itself says "MimoDays vs <app>".
    return shell(f"{name} alternative: MimoDays vs {name}",
                 f"Looking for {'an' if name[0] in 'AEIOU' else 'a'} {name} alternative? MimoDays and {name} side by side: price, privacy, cameras, movies and more. Checked on {CHECKED}.",
                 f"/compare/{app['slug']}/", main)


def compare_index():
    items = "\n".join(
        f'        <li class="compare-list__item cut" data-radius="22" data-amp="3"><a href="/compare/{a["slug"]}/">MimoDays vs {a["name"]}</a></li>'
        for a in APPS)
    main = f"""    <article class="doc doc--wide">
      <p class="eyebrow"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Compare</p>
      <h1>MimoDays and other apps</h1>
      <p class="intro">How MimoDays compares with other diary, journal and one-second-a-day apps. Honest tables, what each does well, and who each one is for.</p>
      <ul class="compare-list">
{items}
      </ul>
      <p class="compare-note">Checked on {CHECKED} on each app’s App Store page and website.</p>
    </article>
{CTA}"""
    return shell("Diary and journal app alternatives: MimoDays compared",
                 "Looking for a diary or one-second-a-day app? MimoDays next to 1 Second Everyday, BeReal, Day One, Journey, Daylio, Diarium and Apple Journal.",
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
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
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
            out.append(f"      <{tag}>{inline(m.group(2))}</{tag}>")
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


def guide_page(g):
    body = guide_body(g["body"], g["store"])
    note = guide_body(g["footnote"], g["store"]) if g["footnote"] else ""
    main = f"""    <article class="doc doc--wide guide">
      <p class="eyebrow"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Guide</p>
{body}
{note}
      <p><a href="/guides/">All guides</a></p>
    </article>
    <section class="final final--plain" aria-labelledby="final-title">
      <div class="wrap">
        <div class="final__panel cut" data-amp="4" data-radius="36">
          <img src="/assets/star.svg" alt="MimoDays" aria-hidden="true" width="17">
          <h2 class="h2" id="final-title">{inline(g["cta_title"])}</h2>
          <p class="lead">{inline(g["cta_lead"][:1].upper() + g["cta_lead"][1:])}</p>
          <div class="cta-row">
            {badge(g["store"])}
          </div>
        </div>
      </div>
    </section>"""
    page = shell(g["title"], g["description"], f"/guides/{g['slug']}/", main)
    return page.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)


def guides_index(items):
    lis = "\n".join(
        f'        <li class="compare-list__item cut" data-radius="22" data-amp="3"><a href="/guides/{g["slug"]}/">{inline(g["h1"])}</a></li>'
        for g in items)
    main = f"""    <article class="doc doc--wide">
      <p class="eyebrow"><img src="/assets/star.svg" alt="MimoDays" aria-hidden="true">Guides</p>
      <h1>Guides: video diary, movies and everyday moments</h1>
      <p class="intro">How to keep a video diary on iPhone, make a movie of your month or year, and keep everyday moments just for you.</p>
      <ul class="compare-list">
{lis}
      </ul>
    </article>
{CTA}"""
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
        write(f"guides/{g['slug']}/index.html", guide_page(g))
    # A guide moved to a later date leaves no page behind, in any language.
    for g in every:
        if g not in items:
            for folder in [PUBLIC / "guides" / g["slug"], *PUBLIC.glob(f"*/guides/{g['slug']}")]:
                shutil.rmtree(folder, ignore_errors=True)
