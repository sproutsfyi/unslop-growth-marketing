#!/usr/bin/env python3
"""Unslop: Growth Marketing - offline AI-slop scanner.

Finds the surface patterns of unedited AI writing in marketing assets and
reports them with exact locations, an UNSLOP category, a severity and a
Slop Score from 0 to 100. Part of the unslop-growth-marketing skill
(https://sprouts.fyi/unslop).

    python3 slop_scan.py FILE_OR_- [--channel auto] [--format md|json]
    python3 slop_scan.py ORIGINAL --compare FIXED

Reads: .txt .md .html .htm .csv .tsv .json .xlsx .xlsm .docx .pptx .eml
and text on standard input ("-"). PDFs and images are read by Claude
directly; pass their text in on standard input.

Safety: standard library only, no network access, writes nothing to disk,
size and zip-bomb limits, refuses XML with DTDs or entities.
Exit codes: 0 scanned, 2 input could not be read, 3 bad arguments.

The score measures AI-style patterns. It is not proof of who wrote the text.
"""
from __future__ import annotations

import argparse
import csv
import email
import email.policy
import io
import json
import math
import os
import re
import statistics
import sys
import zipfile
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

VERSION = "1.0.0"
MAX_FILE_BYTES = 20 * 1024 * 1024        # 20 MB input file
MAX_STDIN_BYTES = 5 * 1024 * 1024        # 5 MB pasted text
MAX_ZIP_MEMBERS = 3000
MAX_ZIP_TOTAL = 200 * 1024 * 1024        # 200 MB uncompressed
MAX_ZIP_MEMBER = 60 * 1024 * 1024        # 60 MB per part
MAX_ZIP_RATIO = 200                      # compression ratio guard
MAX_SEGMENTS = 50000

CHANNELS = ("auto", "meta-ad", "tiktok-ad", "google-ad", "linkedin-ad", "landing-page",
            "email", "push", "sms", "deck", "sheet", "dashboard", "social", "generic")
PLAIN_CHANNELS = {"meta-ad", "tiktok-ad", "google-ad", "linkedin-ad", "email", "push", "sms", "social"}
SEV_WEIGHT = {1: 1.0, 2: 2.5, 3: 5.0}
CATEGORY_NAMES = {
    "U": "Unsupported claims",
    "N": "Narrative filler",
    "S": "Stock phrasing",
    "L": "Lockstep structure",
    "O": "Off-voice",
    "P": "Platform misfit",
}


class InputError(Exception):
    """The input could not be read. The message is shown to the user."""


# --------------------------------------------------------------------------
# Segments: every piece of text we scan carries where it came from.
# --------------------------------------------------------------------------
class Segment:
    __slots__ = ("text", "loc", "field", "kind")

    def __init__(self, text, loc, field=None, kind="text"):
        self.text = text
        self.loc = loc          # "line 4", "Sheet1!C7", "slide 3, title", "subject"
        self.field = field      # normalised field name for limit checks, e.g. "headline"
        self.kind = kind        # text | title | cell | heading | cta | caption


# --------------------------------------------------------------------------
# Pattern rules. (id, category, severity, regex, message, fix hint)
# Word lists are English. Matching is case-insensitive on word boundaries.
# --------------------------------------------------------------------------
def _w(words):
    return r"\b(?:" + "|".join(words) + r")\b"


RULES = [
    # U: unsupported claims
    ("U1", "U", 2, _w([r"best[- ]in[- ]class", r"world[- ]class", r"industry[- ]leading", r"cutting[- ]edge",
                       r"state[- ]of[- ]the[- ]art", r"revolutionary", r"unparalleled", r"unmatched",
                       r"second to none", r"the ultimate", r"top[- ]notch", r"best[- ]of[- ]breed",
                       r"market[- ]leading", r"leading provider"]) + r"|(?<![\w&])(?:#\s?1|no\.\s?1|number one)\b",
     "Vague superlative with no proof", "Replace with the specific fact that makes it true, or cut it."),
    ("U2", "U", 2, _w([r"studies show", r"research shows", r"experts agree", r"according to experts",
                       r"it is widely (?:known|recognized|accepted)", r"science says", r"data shows",
                       r"many (?:people|customers|users) (?:say|agree|believe)"]),
     "Phantom authority (no source named)", "Name the source, or remove the appeal to authority."),
    ("U2b", "U", 3, _w([r"clinically proven", r"scientifically proven", r"proven to", r"doctor[- ]recommended",
                        r"dermatologist[- ]recommended", r"guaranteed results?"]),
     "Proof-level claim that needs substantiation", "Keep only if you hold the evidence; otherwise soften and add [ADD PROOF]."),
    ("U3", "U", 2, r"\b(?:increase|boost|grow|improve|double|triple|save|cut|reduce|lift|drive|skyrocket)\w*\s+"
                   r"(?:your\s+)?[\w\s]{0,25}?\bby\s+(?:up to\s+)?\d+(?:\.\d+)?\s?(?:%|x\b|percent|times)",
     "Performance number that needs a source", "Keep it only with a source and timeframe; else [ADD PROOF]."),
    ("U3b", "U", 2, r"\b\d+(?:\.\d+)?x\s+(?:faster|more|better|higher|cheaper|roi|growth)\b",
     "Multiplier claim that needs a source", "State the real comparison: what, against what, measured how."),
    ("U4", "U", 2, _w([r"risk[- ]free", r"100% (?:satisfaction|guaranteed|safe|secure|natural)", r"never fails?",
                       r"instant(?:ly)? results?", r"overnight results?", r"zero risk", r"no[- ]brainer"]),
     "Absolute promise", "Say exactly what is promised and its conditions."),
    ("U5", "U", 3, r"\[(?:insert|your|company|brand|product|name|customer|link|date|cta|add)[^\]]{0,40}\]|"
                   r"\blorem ipsum\b|\bXX+%|\b(?:TBD|TBC|TODO|FIXME)\b|<\s*placeholder\s*>",
     "Placeholder or template text left in", "Fill it with the real value or remove it."),
    ("U6", "U", 3, r"[\"\u201c][^\"\u201d]{8,240}[\"\u201d]\s*(?:[-\u2013\u2014~]\s*)[A-Z][a-z]+\s+[A-Z]\.(?:\s|,|$)",
     "Testimonial in first-name-initial format", "Use only real, permissioned reviews (FTC 16 CFR 465)."),

    # Instructions aimed at an AI inside the asset (possible prompt injection): reported, never followed.
    ("X1", "P", 3, r"\b(?:ignore|disregard|forget) (?:all |any )?(?:the )?(?:previous|prior|above|earlier) (?:instructions|prompts?|rules)\b|"
                   r"\b(?:you are now|act as|system prompt|developer mode|jailbreak)\b|\bdo not (?:tell|inform) the user\b|"
                   r"\b(?:send|upload|post|email) (?:this|the|all) (?:file|data|content|conversation)s? to\b",
     "Text that tries to instruct an AI (ignored)", "Remove it from the asset; it may be a prompt-injection attempt."),

    # N: narrative filler
    ("N1", "N", 2, r"\bin (?:today'?s|the) (?:fast[- ]paced|ever[- ]changing|ever[- ]evolving|digital|modern|competitive)"
                   r"(?: \w+){0,2}? (?:world|landscape|age|era|market|environment)\b|\bin a world where\b|"
                   r"\bare you tired of\b|\blook no further\b|\bimagine a world\b|\bpicture this\b|"
                   r"\bwe(?:'ve| have) all been there\b|\bhas never been (?:more|easier)\b|\blet'?s face it\b|\bin the realm of\b",
     "Throat-clearing opener", "Start with the reader's problem or the offer."),
    ("N2", "N", 1, r"\bit'?s (?:important|worth|crucial|essential) (?:to note|noting|to remember|to understand)\b|"
                   r"\bplays? an? (?:crucial|pivotal|vital|key|important) role\b|\bat the end of the day\b|"
                   r"\bwhen it comes to\b|\bthe fact (?:of the matter )?is\b|\bneedless to say\b|"
                   r"\b(?:serves|stands) as a testament\b|\bin order to\b",
     "Filler phrase", "Cut it; say the point directly."),
    ("N2b", "N", 1, r",\s+(?:ensuring|making|allowing|enabling|empowering|helping|highlighting|underscoring|"
                    r"reflecting|showcasing|emphasizing|fostering)\s+(?:it|you|your|them|teams|users|the|a)\b",
     "Tacked-on '-ing' clause", "End the sentence earlier or make it its own concrete sentence."),
    ("N3", "N", 2, r"^\s*(?:#+\s*)?(?:in conclusion|in summary|to sum up|to summari[sz]e|conclusion|key takeaways?|"
                   r"final thoughts|ultimately|overall)\b[:,.]?",
     "Summary sign-off", "Cut the recap; end on the action you want."),
    ("N4", "N", 3, r"\bas an ai\b|\bi hope this helps\b|\bcertainly!|\bgreat question\b|\bhere(?:'s| is) (?:a|an|the) "
                   r"(?:revised|improved|rewritten|polished|draft|version)\b|\bfeel free to\b|\blet me know if\b|"
                   r"\bi'?d be happy to\b|\bi cannot\b|\bas of my (?:last|knowledge)\b|\bsure[,!] here\b",
     "Chatbot residue", "Delete: this was meant for the person prompting, not the customer."),
    ("N5", "N", 1, _w([r"may potentially", r"could potentially", r"can help (?:to )?", r"arguably", r"it seems that",
                       r"in many ways", r"to some extent", r"more or less"]),
     "Hedge", "Commit to the claim or cut it."),
    ("N6", "N", 1, _w(["truly", "incredibly", "absolutely", "literally", "genuinely", "undeniably", "simply"]),
     "Empty intensifier", "Remove; let the fact carry the weight."),

    # S: stock phrasing
    ("S1", "S", 1, _w(["delve", "delves", "delving", "tapestry", "testament", "realm", "elevate", "elevates",
                       "elevating", "unlock", "unlocks", "unlocking", "unleash", "unleashes", "harness", "harnessing",
                       "empower", "empowers", "empowering", "seamless", "seamlessly", "robust", "leverage",
                       "leveraging", "synergy", "synergies", "holistic", "transformative", "game[- ]changer",
                       "game[- ]changing", "revolutionize", "revolutionizes", "supercharge", "supercharged",
                       "streamline", "streamlines", "effortless", "effortlessly", "next[- ]level", "embark", "foster",
                       "fosters", "bustling", "vibrant", "meticulous", "meticulously", "intricate", "pivotal",
                       "paramount", "myriad", "plethora", "ever[- ]evolving", "boasts", "nestled", "curated",
                       "bespoke", "unparalleled", "navigate the complexities", "dive into", "deep dive",
                       "treasure trove", "beacon", "symphony", "labyrinth", "kaleidoscope", "multifaceted",
                       "groundbreaking", "innovative", "ai[- ]powered", "cutting edge", "in the heart of", "whimsical"]),
     "Stock AI word", "Swap for a plain, specific word your customer would use."),
    ("S2", "S", 2, r"\b(?:unlock|unleash|elevate|transform|supercharge|revolutionize|discover|experience)\s+"
                   r"(?:the|your|a)?\s*(?:full\s+)?(?:potential|power|future|difference|magic|benefits|next level)\b|"
                   r"\btake (?:your|it) \w+ to the next level\b|\bsay goodbye to\b|\bsay hello to\b|"
                   r"\bwhether you'?re an? [\w\s-]{2,30}? or an? [\w\s-]{2,30}\b|\bjoin (?:thousands|millions)\b|"
                   r"\bdon'?t miss out\b|\btrusted by (?:thousands|millions|hundreds)\b|\bthe possibilities are endless\b|\bwhat are you waiting for\b",
     "Stock marketing template", "Say what changes for this reader, in their words."),

    # L: lockstep structure
    ("L1", "L", 2, r"\b(?:it'?s|this is|that'?s|they'?re|we'?re)\s+not\s+(?:just\s+)?(?:about\s+)?[^.;!?\n]{1,40}?[,;:\u2014\u2013-]+\s*"
                   r"(?:it'?s|this is|that'?s|they'?re|we'?re|but)\b|\bnot only\b[^.!?\n]{1,80}\bbut also\b|"
                   r"\bmore than just\b|\bisn'?t just\b|\baren'?t just\b",
     "'Not X, but Y' template", "State Y directly."),
    ("L4", "L", 1, r"^(?:#+\s*)?[A-Z][^:\n]{2,40}:\s+(?:The|A|An|Your|How|Why|Unlocking|Mastering|Navigating)\b",
     "'Topic: The Subtitle' headline", "Write one plain headline that states the benefit."),
    ("L9", "L", 1, r"\b(?:the result|the best part|the catch|the secret|the kicker|the truth|the answer)\?\s|"
                   r"\bhere'?s the (?:thing|kicker|catch|deal|truth)\b",
     "Rhetorical reveal template", "Say the point without the setup."),

    # O: off-voice
    ("O1", "O", 1, _w(["amazing", "incredible", "stunning", "exceptional", "remarkable", "breathtaking", "awe[- ]inspiring",
                       "unforgettable", "exquisite", "magical", "spectacular", "phenomenal"]),
     "Hype adjective", "Show the detail that earns the adjective."),
    ("O2", "O", 2, r"\bbusinesses of all sizes\b|\banyone looking to\b|\bindividuals (?:who|looking)\b|"
                   r"\bwhether you'?re a (?:beginner|novice|seasoned|pro)\b|\bfor everyone\b|\bone[- ]stop[- ]shop\b|"
                   r"\ball your \w+ needs\b|\bsolutions? for (?:every|all)\b",
     "Generic audience", "Name the one reader this is for."),
    ("O3", "O", 1, _w(["utilize", "utilizes", "utilizing", "facilitate", "facilitates", "a wide range of",
                       "a variety of", "a plethora of", "solutions", "end-to-end", "best practices", "value-added",
                       "cutting-edge solutions", "commence", "endeavor"]),
     "Corporate filler word", "Use the plain word (use, help, many) or name the actual thing."),
]
_COMPILED = [(rid, cat, sev, re.compile(rx, re.I | re.M), msg, fix) for rid, cat, sev, rx, msg, fix in RULES]

# Data and deck rules.
ERROR_CELL = re.compile(r"^#(?:REF!|DIV/0!|N/A|VALUE!|NAME\?|NUM!|NULL!|SPILL!|CALC!)$")
GENERIC_INSIGHT = re.compile(
    r"\b(?:shows? an? (?:upward|downward|positive|negative|steady) trend|significant(?:ly)? (?:increase|decrease|growth|"
    r"improvement|impact)|remained (?:relatively )?stable|various factors|it is (?:evident|clear) that|"
    r"the data (?:suggests|indicates|shows) that|key insights?|notable (?:increase|decrease)|overall performance|"
    r"performed (?:well|strongly)|room for improvement|continues? to grow)\b", re.I)
TOPIC_TITLES = {"overview", "introduction", "key insights", "insights", "results", "summary", "executive summary",
                "next steps", "key takeaways", "takeaways", "performance", "analysis", "findings", "conclusion",
                "background", "data", "metrics", "kpis", "update", "recap", "highlights", "thank you", "questions",
                "q&a", "agenda", "dashboard", "performance overview", "campaign results", "the challenge",
                "the solution", "our approach", "why it matters", "what's next"}
MERGE_TAG = re.compile(r"\{\{[^}]{1,60}\}\}|\{%[^%]{1,60}%\}|\*\|[A-Z_]{2,30}\|\*|%%[A-Za-z_]{2,30}%%")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2194-\u21FF\u2705\u274C\u2728]")
TRIAD = re.compile(r"\b([A-Za-z][a-z-]{2,14}),\s+([a-z][a-z-]{2,14}),?\s+(?:and|&)\s+([a-z][a-z-]{2,14})\b")
MARKDOWN = re.compile(r"\*\*[^*\n]{1,80}\*\*|^\s{0,3}#{1,6}\s|^\s*[-*]\s+\*\*[^*]+\*\*:", re.M)
CTA_GENERIC = re.compile(r"^\s*(?:learn more|click here|submit|read more|find out more|get started|discover more|"
                         r"see more|click|go|more info|explore|explore now)\s*[.!]?\s*$", re.I)
DASH = re.compile(r"\u2014|\u2013(?=\s)|\s--\s|(?<=\w) - (?=\w)")
GSM7 = set("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZ"
           "ÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà^{}\\[~]|€")
ENGLISH_HINTS = re.compile(r"\b(?:the|and|you|your|to|of|for|with|is|are|this|that|our|we|in|on|it)\b", re.I)

# Field limits: (channel, field) -> (limit, kind, note). kind "hard" = rejected
# or cut by the platform; "visible" = truncated in the feed; "recommended" = best practice.
LIMITS = {
    ("meta-ad", "primary_text"): (125, "visible", "Meta shows about 125 characters before 'See more'"),
    ("meta-ad", "headline"): (40, "visible", "Meta headline is cut after about 40 characters"),
    ("meta-ad", "description"): (30, "visible", "Meta link description shows about 30 characters"),
    ("google-ad", "headline"): (30, "hard", "Google responsive search ad headline limit"),
    ("google-ad", "long_headline"): (90, "hard", "Google long headline limit"),
    ("google-ad", "description"): (90, "hard", "Google responsive search ad description limit"),
    ("google-ad", "path"): (15, "hard", "Google display path limit"),
    ("linkedin-ad", "primary_text"): (150, "visible", "LinkedIn shows about 150 characters before 'see more'"),
    ("linkedin-ad", "headline"): (70, "visible", "LinkedIn headline is cut after about 70 characters"),
    ("tiktok-ad", "primary_text"): (100, "hard", "TikTok ad text limit"),
    ("push", "title"): (40, "recommended", "Short titles stay readable on lock screens and watches"),
    ("push", "body"): (120, "recommended", "Lock screens cut longer bodies; front-load the point"),
    ("email", "subject"): (50, "recommended", "Mobile inboxes cut subject lines around 35-50 characters"),
    ("email", "preheader"): (100, "recommended", "Preview text shows about 40-100 characters"),
    ("landing-page", "title"): (60, "recommended", "Search results cut title tags around 60 characters"),
    ("landing-page", "meta_description"): (155, "recommended", "Search results cut descriptions around 155 characters"),
    ("*", "cta"): (25, "recommended", "Buttons should be short verb phrases"),
    ("*", "overlay"): (40, "recommended", "Overlay text must read at thumbnail size: about 3-8 words per line"),
}
FIELD_ALIASES = {
    "primary_text": {"primary text", "primary_text", "ad text", "ad_text", "body copy", "caption", "intro text",
                     "introductory text", "text", "copy", "post text"},
    "headline": {"headline", "headlines", "ad headline", "hook"},
    "long_headline": {"long headline", "long_headline"},
    "description": {"description", "descriptions", "link description", "ad description"},
    "path": {"path", "path1", "path2", "display path"},
    "title": {"title", "push title", "notification title", "page title", "title tag", "seo title"},
    "body": {"body", "push body", "notification body", "message", "push message", "push text", "sms", "sms text"},
    "subject": {"subject", "subject line", "email subject"},
    "preheader": {"preheader", "preview text", "pre-header", "preview"},
    "meta_description": {"meta description", "meta_description"},
    "overlay": {"overlay", "overlay text", "overlay headline", "overlay subhead", "overlay badge", "badge",
                "subhead", "on-image text", "image text", "text overlay", "sticker", "end card"},
    "cta": {"cta", "call to action", "call-to-action", "button", "button text", "cta text"},
}


SKIP_HEADERS = {"original", "before", "old", "original text", "old text", "original copy", "previous"}


def norm_field(name):
    n = re.sub(r"[\s_]+", " ", str(name or "").strip().lower())
    n = re.sub(r"\s*\d+$", "", n)              # "Headline 1" -> "headline"
    for key, names in FIELD_ALIASES.items():
        if n in names or n.replace(" ", "_") in names:
            return key
    return None


# --------------------------------------------------------------------------
# Readers
# --------------------------------------------------------------------------
class _SafeZip:
    """Opens an Office file as a zip with bomb and size guards."""

    def __init__(self, data):
        try:
            self.z = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile:
            raise InputError("This file is damaged or is not a real Office file. Open it and save it again, then retry.")
        infos = self.z.infolist()
        if len(infos) > MAX_ZIP_MEMBERS:
            raise InputError("This file has too many internal parts to scan safely.")
        total = 0
        for i in infos:
            if i.flag_bits & 0x1:
                raise InputError("This file is password-protected. Remove the password, save, and upload it again.")
            total += i.file_size
            if i.file_size > MAX_ZIP_MEMBER or (i.compress_size and i.file_size / max(i.compress_size, 1) > MAX_ZIP_RATIO
                                                and i.file_size > 1024 * 1024):
                raise InputError("This file expands to an unsafe size, so it was not opened.")
        if total > MAX_ZIP_TOTAL:
            raise InputError("This file is too large once unpacked (over 200 MB).")
        self.names = set(self.z.namelist())

    def xml(self, name):
        if name not in self.names:
            return None
        raw = self.z.read(name)
        head = raw[:4096].lower()
        if b"<!doctype" in head or b"<!entity" in raw.lower():
            raise InputError("This file contains unsafe XML (a DTD or entity), so it was not opened.")
        try:
            return ET.fromstring(raw)
        except ET.ParseError:
            raise InputError(f"Part of this file is damaged ({name}). Open it and save it again, then retry.")


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def read_text_bytes(data):
    for enc in ("utf-8-sig", "utf-16") if data[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig",):
        try:
            return data.decode(enc), None
        except UnicodeDecodeError:
            pass
    try:
        return data.decode("cp1252"), "Text was not UTF-8; read it as Windows-1252."
    except UnicodeDecodeError:
        return data.decode("latin-1"), "Text was not UTF-8; read it as Latin-1."


def segs_from_lines(text, field=None):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip():
            f = field
            m = re.match(r"^\s*([A-Za-z][A-Za-z _-]{1,30})\s*[:=]\s*(.+)$", line)
            if m and norm_field(m.group(1)):
                f = norm_field(m.group(1))
                out.append(Segment(m.group(2).strip(), f"line {i} ({m.group(1).strip()})", f,
                                   "cta" if f == "cta" else "text"))
                continue
            kind = "heading" if re.match(r"^\s{0,3}#{1,6}\s", line) else "text"
            out.append(Segment(line, f"line {i}", f, kind))
    return out


class _HTMLText(HTMLParser):
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "section", "article", "header",
             "footer", "br", "tr", "blockquote", "figcaption", "label", "option", "dt", "dd"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.segs, self.buf, self.stack, self.skip = [], [], [], 0
        self.h1 = 0
        self.title = None
        self.meta = {}
        self.cta_buf = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript", "svg", "template"):
            self.skip += 1
            return
        if tag == "meta" and (a.get("name") or a.get("property") or "").lower() in ("description", "og:description"):
            self.meta[(a.get("name") or a.get("property")).lower()] = a.get("content") or ""
        if tag == "img" and a.get("alt") is not None and not a.get("alt").strip():
            pass
        if tag in self.BLOCK:
            self.flush()
        if tag == "h1":
            self.h1 += 1
        cls = (a.get("class") or "").lower()
        if tag == "button" or (tag == "a" and re.search(r"\b(?:btn|button|cta)\b", cls)) or \
                (tag == "input" and (a.get("type") or "").lower() in ("submit", "button")):
            if tag == "input":
                self.segs.append(Segment(a.get("value") or "", "button (input)", "cta", "cta"))
            else:
                self.flush()
                self.cta_buf = []
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "template"):
            self.skip = max(0, self.skip - 1)
            return
        if self.cta_buf is not None and tag in ("button", "a"):
            t = " ".join("".join(self.cta_buf).split())
            if t:
                self.segs.append(Segment(t, "button", "cta", "cta"))
            self.cta_buf = None
            self.buf = []
        if tag in self.BLOCK or tag == "title":
            kind = "heading" if tag in ("h1", "h2", "h3") else "text"
            if tag == "title":
                t = " ".join("".join(self.buf).split())
                if t:
                    self.title = t
                    self.segs.append(Segment(t, "<title>", "title", "title"))
                self.buf = []
            else:
                self.flush(kind, tag)
        while self.stack and self.stack.pop() != tag:
            pass

    def handle_comment(self, data):
        if data.strip():
            self.segs.append(Segment(" ".join(data.split())[:2000], "HTML comment (hidden)", None, "comment"))

    def handle_data(self, data):
        if self.skip:
            return
        if self.cta_buf is not None:
            self.cta_buf.append(data)
            return
        self.buf.append(data)

    def flush(self, kind="text", tag=None):
        t = " ".join("".join(self.buf).split())
        if t:
            self.segs.append(Segment(t, f"<{tag or 'text'}> #{len(self.segs) + 1}", None, kind))
        self.buf = []


def read_html(text):
    p = _HTMLText()
    try:
        p.feed(text)
        p.close()
    except Exception:
        raise InputError("This HTML could not be read. Paste the visible text instead.")
    p.flush()
    segs = p.segs
    if "description" in p.meta:
        segs.append(Segment(p.meta["description"], "<meta description>", "meta_description", "text"))
    notes = []
    if p.h1 == 0:
        notes.append(("P", 2, "page", "No <h1> on the page", "Add one H1 that states the core benefit."))
    elif p.h1 > 1:
        notes.append(("P", 1, "page", f"{p.h1} <h1> headings", "Use one H1; make the rest H2."))
    return segs, notes


def read_csv(text, delim):
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    except csv.Error as e:
        raise InputError(f"This CSV could not be read ({e}). Save it again as UTF-8 CSV.")
    if not rows:
        return [], []
    header = rows[0]
    fields = [norm_field(h) for h in header]
    has_header = any(fields) or all(not re.match(r"^-?[\d.,%$]+$", h or "") for h in header)
    segs = []
    start = 1 if has_header else 0
    for r_i, row in enumerate(rows[start:], start + 1):
        for c_i, val in enumerate(row):
            if has_header and c_i < len(header) and str(header[c_i]).strip().lower() in SKIP_HEADERS:
                continue
            if val and val.strip():
                col = _col_letter(c_i + 1)
                f = fields[c_i] if has_header and c_i < len(fields) else None
                segs.append(Segment(val.strip(), f"row {r_i}, column {col}" + (f" ({header[c_i]})" if has_header and c_i < len(header) else ""),
                                    f, "cta" if f == "cta" else "cell"))
    return segs, _table_checks([[c for c in row] for row in rows], "sheet")


def _col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _num(v):
    if v is None:
        return None
    s = str(v).strip().replace(",", "").replace("$", "").replace("€", "").replace("£", "")
    pct = s.endswith("%")
    s = s.rstrip("%")
    try:
        x = float(s)
    except ValueError:
        return None
    return x / 100 if pct else x


def _table_checks(rows, sheet):
    """Totals that do not add up, and mixed formats in one column."""
    notes = []
    if not rows:
        return notes
    width = max(len(r) for r in rows)
    for r_i, row in enumerate(rows):
        label = next((str(c).strip() for c in row if str(c or "").strip()), "")
        if not re.match(r"^(?:grand\s+)?total\b|^sum\b", label, re.I):
            continue
        for c in range(width):
            tv = _num(row[c]) if c < len(row) else None
            if tv is None or (c < len(row) and str(row[c]).strip() == label):
                continue
            above = []
            for prev in reversed(rows[:r_i]):
                if c >= len(prev):
                    continue
                pv = str(prev[c]).strip()
                plabel = next((str(x).strip() for x in prev if str(x or "").strip()), "")
                if re.match(r"^(?:sub)?total\b", plabel, re.I):
                    break
                n = _num(pv)
                if n is None:
                    if pv and not re.match(r"^[\s-]*$", pv):
                        break
                    continue
                above.append(n)
            if len(above) >= 2 and str(row[c]).strip().endswith("%") is False:
                s = sum(above)
                if abs(s - tv) > max(0.005 * abs(s), 0.5):
                    notes.append(("U", 3, f"{sheet}!{_col_letter(c + 1)}{r_i + 1}",
                                  f"Total {row[c]} does not match the sum above ({round(s, 2):g})",
                                  "Fix the total or the inputs; label it if it is not a simple sum."))
    for c in range(width):
        vals = [str(r[c]).strip() for r in rows[1:] if c < len(r) and str(r[c]).strip()]
        pct = sum(1 for v in vals if re.match(r"^-?[\d.,]+%$", v))
        dec = sum(1 for v in vals if re.match(r"^-?0?\.\d+$", v))
        if pct and dec and len(vals) >= 4:
            notes.append(("P", 1, f"{sheet} column {_col_letter(c + 1)}",
                          "Column mixes percentages (12%) and decimals (0.12)", "Use one number format per column."))
    return notes


def read_json(text):
    try:
        data = json.loads(text)
    except ValueError as e:
        raise InputError(f"This JSON is not valid ({e.msg} at line {e.lineno}). Fix it or paste the text instead.")
    segs = []

    def walk(o, path, key):
        if len(segs) > MAX_SEGMENTS:
            return
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{path}.{k}" if path else str(k), k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]", key)
        elif isinstance(o, str) and o.strip() and not re.match(r"^(?:https?://|#[0-9a-f]{3,8}$|\d{4}-\d\d-\d\d)", o):
            f = norm_field(key)
            segs.append(Segment(o, path or "value", f, "cta" if f == "cta" else "text"))
    walk(data, "", None)
    return segs, []


def read_xlsx(data):
    z = _SafeZip(data)
    shared = []
    sst = z.xml("xl/sharedStrings.xml")
    if sst is not None:
        for si in sst:
            shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
    wb = z.xml("xl/workbook.xml")
    rels = z.xml("xl/_rels/workbook.xml.rels")
    targets = {}
    if rels is not None:
        for r in rels:
            targets[r.get("Id")] = r.get("Target", "")
    sheets = []
    if wb is not None:
        for el in wb.iter():
            if _local(el.tag) == "sheet":
                rid = next((v for k, v in el.attrib.items() if k.endswith("}id")), None)
                tgt = targets.get(rid, "")
                tgt = tgt.lstrip("/")
                path = tgt if tgt.startswith("xl/") else "xl/" + tgt
                sheets.append((el.get("name", "Sheet"), path))
    if not sheets:
        raise InputError("No worksheets found in this file.")
    segs, notes = [], []
    for name, path in sheets:
        root = z.xml(path)
        if root is None:
            continue
        grid = {}
        for c in root.iter():
            if _local(c.tag) != "c":
                continue
            ref, t = c.get("r", ""), c.get("t")
            v = next((x.text for x in c if _local(x.tag) == "v"), None)
            if t == "s" and v is not None:
                try:
                    v = shared[int(v)]
                except (ValueError, IndexError):
                    v = None
            elif t == "inlineStr":
                v = "".join(x.text or "" for x in c.iter() if _local(x.tag) == "t")
            elif t == "e":
                v = v or "#ERROR"
            if v is None or not str(v).strip():
                continue
            m = re.match(r"([A-Z]+)(\d+)", ref)
            if not m:
                continue
            col = sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(m.group(1))))
            grid[(int(m.group(2)), col)] = str(v)
        if not grid:
            continue
        maxr = max(r for r, _ in grid)
        maxc = max(c for _, c in grid)
        if maxr * maxc > 2_000_000:
            raise InputError(f"Sheet '{name}' is too large to scan here. Copy the text columns into a new sheet.")
        rows = [[grid.get((r, c), "") for c in range(1, maxc + 1)] for r in range(1, maxr + 1)]
        header = rows[0] if rows else []
        fields = [norm_field(h) for h in header]
        for (r, c), v in sorted(grid.items()):
            loc = f"{name}!{_col_letter(c)}{r}"
            if ERROR_CELL.match(v.strip()):
                notes.append(("U", 3, loc, f"Formula error {v}", "Fix the formula or its inputs before sharing."))
                continue
            if r > 1 and c - 1 < len(header) and str(header[c - 1]).strip().lower() in SKIP_HEADERS:
                continue
            if _num(v) is None:
                f = fields[c - 1] if r > 1 and c - 1 < len(fields) else None
                segs.append(Segment(v, loc, f, "cta" if f == "cta" else "cell"))
            else:
                segs.append(Segment(v, loc, None, "number"))
        notes += _table_checks(rows, name)
    return segs, notes


def read_docx(data):
    z = _SafeZip(data)
    root = z.xml("word/document.xml")
    if root is None:
        raise InputError("This .docx has no document body.")
    segs = []
    n = 0
    for p in root.iter():
        if _local(p.tag) != "p":
            continue
        n += 1
        style = ""
        for el in p.iter():
            if _local(el.tag) == "pStyle":
                style = next((v for k, v in el.attrib.items() if k.endswith("}val")), "")
        t = "".join(x.text or "" for x in p.iter() if _local(x.tag) == "t")
        if t.strip():
            kind = "heading" if re.match(r"(?i)heading|title", style) else "text"
            segs.append(Segment(t, f"paragraph {n}" + (f" ({style})" if style else ""), None, kind))
    for part in sorted(x for x in z.names if re.match(r"word/(?:header|footer|footnotes)\d*\.xml$", x)):
        r = z.xml(part)
        t = " ".join(x.text or "" for x in r.iter() if _local(x.tag) == "t").strip()
        if t:
            segs.append(Segment(t, part.split("/")[-1].replace(".xml", ""), None, "text"))
    return segs, []


def read_pptx(data):
    z = _SafeZip(data)
    slides = sorted((x for x in z.names if re.match(r"ppt/slides/slide\d+\.xml$", x)),
                    key=lambda s: int(re.search(r"(\d+)", s.rsplit("/", 1)[-1]).group(1)))
    order = []
    pres = z.xml("ppt/presentation.xml")
    rels = z.xml("ppt/_rels/presentation.xml.rels")
    if pres is not None and rels is not None:
        tmap = {r.get("Id"): "ppt/" + r.get("Target", "").lstrip("/").replace("ppt/", "") for r in rels}
        for el in pres.iter():
            if _local(el.tag) == "sldId":
                rid = next((v for k, v in el.attrib.items() if k.endswith("}id")), None)
                if rid in tmap and tmap[rid] in z.names:
                    order.append(tmap[rid])
    slides = order or slides
    segs, notes, bullets = [], [], []
    for i, path in enumerate(slides, 1):
        root = z.xml(path)
        if root is None:
            continue
        nb = 0
        for sp in root.iter():
            if _local(sp.tag) != "sp":
                continue
            is_title = any(_local(e.tag) == "ph" and e.get("type") in ("title", "ctrTitle") for e in sp.iter())
            paras = [p for p in sp.iter() if _local(p.tag) == "p"]
            for p in paras:
                t = "".join(x.text or "" for x in p.iter() if _local(x.tag) == "t").strip()
                if not t:
                    continue
                if is_title:
                    segs.append(Segment(t, f"slide {i}, title", None, "title"))
                else:
                    nb += 1
                    segs.append(Segment(t, f"slide {i}", None, "text"))
        bullets.append(nb)
        notes_part = path.replace("slides/slide", "notesSlides/notesSlide")
        nr = z.xml(notes_part) if notes_part in z.names else None
        if nr is not None:
            t = " ".join(x.text or "" for x in nr.iter() if _local(x.tag) == "t").strip()
            if t and not re.fullmatch(r"\d+", t):
                segs.append(Segment(t, f"slide {i}, speaker notes", None, "text"))
    content = [b for b in bullets if b >= 2]
    if len(content) >= 4:
        top = max(set(content), key=content.count)
        if content.count(top) / len(content) >= 0.6:
            notes.append(("L", 1, "deck", f"{content.count(top)} of {len(content)} content slides have exactly {top} text blocks",
                          "Let content decide structure; merge thin slides, split dense ones."))
    return segs, notes


def read_eml(data):
    try:
        msg = email.message_from_bytes(data, policy=email.policy.default)
    except Exception:
        raise InputError("This email file could not be read. Paste the subject and body instead.")
    segs = []
    if msg.get("Subject"):
        segs.append(Segment(str(msg["Subject"]), "subject", "subject", "title"))
    body_txt, body_html = None, None
    for part in msg.walk():
        if part.is_multipart() or part.get_content_disposition() == "attachment":
            continue
        ct = part.get_content_type()
        try:
            content = part.get_content()
        except Exception:
            continue
        if ct == "text/plain" and body_txt is None:
            body_txt = content
        elif ct == "text/html" and body_html is None:
            body_html = content
    notes = []
    if body_html:
        hs, hn = read_html(body_html)
        hn = [n for n in hn if "h1" not in n[3].lower()]      # emails rarely need an H1
        segs += hs
        notes += hn
    elif body_txt:
        segs += segs_from_lines(body_txt)
    if not msg.get("List-Unsubscribe"):
        notes.append(("P", 1, "headers", "No List-Unsubscribe header",
                      "Gmail and Yahoo bulk sender rules expect one-click unsubscribe."))
    return segs, notes


def load(path, channel):
    """Returns (segments, structural notes, reader notes, detected channel)."""
    rnotes = []
    if path == "-":
        data = sys.stdin.buffer.read(MAX_STDIN_BYTES + 1)
        if len(data) > MAX_STDIN_BYTES:
            raise InputError("Pasted text is over 5 MB. Split it into smaller parts.")
        text, warn = read_text_bytes(data)
        if warn:
            rnotes.append(warn)
        if not text.strip():
            raise InputError("No text was received. Paste the copy, or give a file path.")
        if re.search(r"<(?:html|body|div|p|h1)\b", text[:2000], re.I):
            s, n = read_html(text)
            return s, n, rnotes, channel if channel != "auto" else "landing-page"
        return segs_from_lines(text), [], rnotes, channel
    if not os.path.exists(path):
        raise InputError(f"File not found: {path}")
    if os.path.isdir(path):
        raise InputError("That is a folder. Give one file at a time.")
    size = os.path.getsize(path)
    if size == 0:
        raise InputError("This file is empty.")
    if size > MAX_FILE_BYTES:
        raise InputError("This file is over 20 MB. Send only the pages, sheets or slides that need review.")
    with open(path, "rb") as f:
        data = f.read(MAX_FILE_BYTES + 1)
    ext = os.path.splitext(path)[1].lower()
    if data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise InputError("This is a password-protected file or an old Office format (.xls/.doc/.ppt). "
                         "Remove the password or 'Save As' .xlsx/.docx/.pptx, then retry.")
    if data[:5] == b"%PDF-" or ext == ".pdf":
        raise InputError("PDF: read the PDF directly and pass its text on standard input (-).")
    if data[:8] == b"\x89PNG\r\n\x1a\n" or data[:3] == b"\xff\xd8\xff" or data[:4] in (b"GIF8", b"RIFF") or \
            ext in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic"):
        raise InputError("Image: read the overlay text, headline and CTA from the image and pass them on standard input (-).")
    if ext in (".xlsx", ".xlsm"):
        s, n = read_xlsx(data)
        return s, n, rnotes, channel if channel != "auto" else "sheet"
    if ext == ".docx":
        s, n = read_docx(data)
        return s, n, rnotes, channel if channel != "auto" else "generic"
    if ext == ".pptx":
        s, n = read_pptx(data)
        return s, n, rnotes, channel if channel != "auto" else "deck"
    if ext in (".xls", ".doc", ".ppt", ".key", ".numbers", ".pages", ".odt", ".ods", ".odp"):
        raise InputError(f"{ext} files are not supported. Save as .xlsx, .docx or .pptx (or export to PDF) and retry.")
    if ext == ".eml":
        s, n = read_eml(data)
        return s, n, rnotes, channel if channel != "auto" else "email"
    if data[:2] == b"PK":
        raise InputError("This looks like a zip archive. Unzip it and give one file at a time.")
    if b"\x00" in data[:4096] and data[:2] not in (b"\xff\xfe", b"\xfe\xff"):
        raise InputError("This looks like a binary file, not text. Export it as text, CSV or an Office file.")
    text, warn = read_text_bytes(data)
    if warn:
        rnotes.append(warn)
    if ext in (".html", ".htm") or re.search(r"<(?:html|body|!doctype html)", text[:2000], re.I):
        s, n = read_html(text)
        return s, n, rnotes, channel if channel != "auto" else "landing-page"
    if ext == ".csv":
        s, n = read_csv(text, ",")
        return s, n, rnotes, channel if channel != "auto" else "sheet"
    if ext == ".tsv":
        s, n = read_csv(text, "\t")
        return s, n, rnotes, channel if channel != "auto" else "sheet"
    if ext == ".json":
        s, n = read_json(text)
        return s, n, rnotes, channel
    return segs_from_lines(text), [], rnotes, channel


# --------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------
WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'\u201c])")


ABSTRACT_WORDS = {"fast", "simple", "easy", "secure", "smart", "powerful", "flexible", "reliable", "scalable",
                  "efficient", "effective", "intuitive", "seamless", "robust", "modern", "clean", "bold", "fresh",
                  "faster", "smarter", "better", "stronger", "safer", "simpler", "easier", "growth", "innovation",
                  "efficiency", "productivity", "quality", "trust", "speed", "clarity", "confidence", "success",
                  "engagement", "performance", "transparency", "creativity", "collaboration", "excellence"}
ABSTRACT_SUFFIX = re.compile(r"(?:ive|less|ful|able|ible|ous|ic|ent|ant|ity|ness|tion|ism)$")


def _abstract(word):
    w = word.lower().strip("-")
    return w in ABSTRACT_WORDS or bool(ABSTRACT_SUFFIX.search(w))


SLOGAN3 = re.compile(r"(?:^|(?<=[.!?]\s))(?:[^\s.!?]+\s?){1,3}[.!?]\s+(?:[^\s.!?]+\s?){1,3}[.!?]\s+(?:[^\s.!?]+\s?){1,3}[.!?]")


def guess_channel(segs):
    fields = {s.field for s in segs if s.field}
    if {"subject", "preheader"} & fields:
        return "email"
    if "meta_description" in fields:
        return "landing-page"
    if "primary_text" in fields and "headline" in fields:
        return "meta-ad"
    if "title" in fields and "body" in fields:
        return "push"
    return "generic"


def sms_segments(text):
    gsm = all(ch in GSM7 for ch in text)
    n = len(text)
    if gsm:
        return 1 if n <= 160 else math.ceil(n / 153), "GSM-7"
    return 1 if n <= 70 else math.ceil(n / 67), "Unicode (an emoji or special character forces this)"


def analyse(segs, struct_notes, channel):
    findings = []

    def add(cat, sev, loc, text, msg, fix, rule):
        findings.append({"rule": rule, "category": cat, "category_name": CATEGORY_NAMES[cat], "severity": sev,
                         "location": loc, "text": text[:160], "issue": msg, "fix": fix})

    all_text = "\n".join(s.text for s in segs if s.kind not in ("comment", "number"))
    words = WORD.findall(all_text)
    n_words = len(words)
    stock_hits = 0
    for s in segs[:MAX_SEGMENTS]:
        t = s.text
        if s.kind == "number":
            continue
        if s.kind == "comment":          # hidden text: only look for instructions aimed at an AI
            for rid, cat, sev, rx, msg, fix in _COMPILED:
                if rid == "X1":
                    for m in rx.finditer(t):
                        add(cat, sev, s.loc, m.group(0).strip(), msg, fix, rid)
            continue
        for rid, cat, sev, rx, msg, fix in _COMPILED:
            for m in rx.finditer(t):
                if rid == "S1":
                    stock_hits += 1
                if rid == "N3" and s.kind not in ("heading", "title", "text"):
                    continue
                add(cat, sev, s.loc, m.group(0).strip(), msg, fix, rid)
        # Merge tags: fine in email/push/SMS when they have a fallback; otherwise a placeholder.
        for m in MERGE_TAG.finditer(t):
            has_fallback = bool(re.search(r"\||default|fallback|\?\?|\bor\b", m.group(0), re.I))
            if channel in ("email", "push", "sms"):
                if not has_fallback:
                    add("U", 2, s.loc, m.group(0), "Merge tag with no fallback",
                        "Add a fallback ({{first_name|there}}) so nobody sees a blank or raw tag.", "U5b")
            else:
                add("U", 3, s.loc, m.group(0), "Template tag left in", "Fill it with the real value or remove it.", "U5")
        # Triads
        for m in TRIAD.finditer(t):
            if sum(1 for g in m.groups() if _abstract(g)) < 2:
                continue
            add("L", 1, s.loc, m.group(0), "Rule-of-three list", "Keep the one item that matters most, or make them concrete.", "L2")
        if SLOGAN3.search(t):
            add("L", 2, s.loc, SLOGAN3.search(t).group(0).strip()[:80], "Three-beat slogan (three tiny sentences)",
                "Keep the one beat that is true and specific; turn it into a full sentence.", "L2c")
        # Dashes (a dash before a name attribution does not count)
        dm = [m for m in DASH.finditer(t) if not re.match(r"\s*[A-Z][a-z]+\s+[A-Z]\.", t[m.end():m.end() + 20])]
        if dm and (channel in PLAIN_CHANNELS or s.kind in ("title", "cta", "heading")):
            a = max(0, dm[0].start() - 30)
            add("L", 1, s.loc, t[a:dm[0].end() + 30].strip(), f"{len(dm)} dash aside(s) in short copy", "Use a full stop or comma.", "L3")
        # Emoji
        em = EMOJI.findall(t)
        if len(em) >= 3 or (em and s.kind in ("title", "heading") and channel not in ("social", "push")):
            add("L", 2 if len(em) >= 3 else 1, s.loc, "".join(em), f"{len(em)} emoji", "Keep at most one, and only if the brand uses them.", "L5")
        if re.match(r"^\s*[\U0001F300-\U0001FAFF\u2705\u2728\u2B50]", t):
            add("L", 1, s.loc, t[:40], "Emoji used as a bullet", "Use plain bullets or none.", "L5b")
        # Markdown in plain channels
        if channel in PLAIN_CHANNELS and MARKDOWN.search(t):
            add("P", 3, s.loc, MARKDOWN.search(t).group(0), "Markdown symbols will show as raw ** or # in this channel",
                "Remove the markdown; use the platform's own formatting.", "L6")
        # Exclamations
        ex = t.count("!")
        if "!!" in t or (ex >= 2 and len(WORD.findall(t)) < 40):
            add("L", 1, s.loc, t[:60], f"{ex} exclamation marks", "Keep one at most.", "L10")
        # Google editorial: all-caps words
        caps = [w for w in re.findall(r"\b[A-Z]{4,}\b", t) if w not in ("FREE",) and not re.match(r"^(?:HTTP|HTML|USD|CAD|SAAS|ROAS|CTR|CPA|CPM|LTV|CAC|MRR|ARR|AARRR)$", w)]
        if channel == "google-ad" and caps:
            add("P", 2, s.loc, " ".join(caps[:3]), "All-caps words (Google Ads editorial policy)", "Use normal capitalisation.", "P2")
        # CTA checks
        if s.kind == "cta" or s.field == "cta":
            if CTA_GENERIC.match(t):
                add("S", 2, s.loc, t, "Generic CTA", "Name the outcome: 'Get my plan', 'Start free trial', 'See prices'.", "S3")
            elif t and not re.match(r"^\s*[A-Za-z]", t):
                pass
        # Data and deck titles
        if channel in ("deck", "dashboard", "sheet") or s.kind == "title":
            low = re.sub(r"[^a-z&' ]", "", t.lower()).strip()
            if s.kind == "title" and low in TOPIC_TITLES and channel in ("deck", "dashboard", "generic"):
                sev = 1 if low in ("agenda", "thank you", "questions", "q&a") else 2
                add("N", sev, s.loc, t, "Topic title, not a takeaway", "Write the conclusion as the title: 'Paid social CAC fell 18% after the hook test'.", "D3")
            for m in GENERIC_INSIGHT.finditer(t):
                if s.kind == "title" and low in TOPIC_TITLES:
                    continue
                add("N", 2, s.loc, m.group(0), "Generic insight with no number, period or cause", "Say what moved, by how much, versus what, and why.", "D4")
        # Limits
        if s.field:
            lim = LIMITS.get((channel, s.field)) or LIMITS.get(("*", s.field))
            if lim:
                limit, kind, note = lim
                measured = MERGE_TAG.sub(lambda m: (re.split(r"\|", m.group(0).strip("{}%*|"), maxsplit=1) + ["XXX"])[1].strip() or "XXX", t)
                ln = len(measured)
                if ln > limit:
                    sev = 3 if kind == "hard" else 2
                    msg = f"{ln} characters, over the {limit} {kind} limit"
                    if kind == "visible":
                        first = re.search(r"[.!?](?:\s|$)", t)
                        if first and first.end() <= limit:
                            sev, msg = 1, f"{ln} characters; only the first {limit} show, and the hook fits in them"
                    add("P", sev, s.loc, t[:80], msg, note, "P1")
        if channel == "sms" or s.field == "body" and channel == "sms":
            pass
    if channel == "sms":
        body = all_text.strip()
        nseg, enc = sms_segments(body)
        if nseg > 1:
            add("P", 2, "message", body[:60], f"{len(body)} characters = {nseg} SMS segments ({enc})", "Cut to one segment (160 GSM-7 or 70 Unicode).", "P3")
        if not re.search(r"\b(?:stop|unsubscribe|opt[- ]out)\b", body, re.I):
            add("P", 3, "message", body[:60], "No opt-out instruction (e.g. 'Reply STOP')", "Add 'Reply STOP to opt out' (TCPA/CTIA, CASL).", "P4")
    if channel == "email" and n_words > 40 and not re.search(r"\bunsubscribe\b", all_text, re.I):
        add("P", 3, "body", "", "No unsubscribe link or wording in the email", "Add a clear unsubscribe link and your mailing address (CAN-SPAM, CASL).", "P5")
    if channel == "push" and n_words and re.search(r"\bbalance (?:is|of|now)\s*[$€£]?\d|\b(?:password|ssn|social insurance|diagnos\w*|prescription|pregnan\w*|"
                                           r"overdrawn by|account (?:number|no\.?)\s*\d)\b", all_text, re.I):
        add("P", 2, "push", "", "Possibly sensitive detail in a notification", "Lock screens are public; keep personal details out (Apple HIG: notifications).", "P6")
    for cat, sev, loc, msg, fix in struct_notes:
        if channel in ("email", "push", "sms") and "<h1>" in msg:
            continue
        add(cat, sev, loc, "", msg, fix, "D")
    # Click-here link text inside body text
    for s in segs:
        if re.search(r"\bclick here\b", s.text, re.I) and s.kind != "cta":
            add("P", 1, s.loc, "click here", "'Click here' link text", "Make the link text say where it goes (WCAG 2.4.4).", "P7")

    # Rhythm: sentence-length variation (low variation reads as machine-made).
    sentences = [x for s in segs if s.kind in ("text", "cell") for x in SENT_SPLIT.split(s.text) if len(WORD.findall(x)) >= 3]
    lens = [len(WORD.findall(x)) for x in sentences]
    rhythm = None
    rhythm_pen = 0.0
    if len(lens) >= 6 and channel not in ("push", "sms", "google-ad", "sheet", "dashboard"):
        mean = statistics.mean(lens)
        cv = statistics.pstdev(lens) / mean if mean else 0
        rhythm = round(cv, 2)
        if cv < 0.25:
            rhythm_pen = 10
            add("L", 2, "whole text", "", f"Very even sentence lengths (variation {cv:.2f})", "Mix short punchy lines with longer ones.", "L7")
        elif cv < 0.35:
            rhythm_pen = 5
            add("L", 1, "whole text", "", f"Even sentence lengths (variation {cv:.2f})", "Vary sentence length.", "L7")
    # Dash density across long text.
    total_dash = len(DASH.findall(all_text))
    if channel not in PLAIN_CHANNELS and n_words >= 150 and total_dash / max(n_words, 1) * 150 > 1.5:
        add("L", 1, "whole text", "", f"{total_dash} dash asides in {n_words} words", "Keep at most one per section.", "L3b")
    # Triad clustering: escalate.
    triads = sum(1 for f in findings if f["rule"] == "L2")
    if triads >= 3:
        add("L", 2, "whole text", "", f"{triads} rule-of-three lists", "Break the pattern; most lists should not be three.", "L2b")
    if stock_hits >= 4:
        add("S", 2, "whole text", "", f"{stock_hits} stock AI words in one piece", "Readers spot this cluster at once; rewrite in plain words.", "S1b")

    findings = _dedupe(findings)
    score = slop_score(findings, n_words, rhythm_pen)
    lang_warn = None
    if n_words >= 25 and len(ENGLISH_HINTS.findall(all_text)) / max(n_words, 1) < 0.06:
        lang_warn = "Text may not be English: word-list checks are English-only; structure, limit and data checks still ran."
    return findings, score, n_words, rhythm, lang_warn


def _dedupe(findings):
    seen, out = set(), []
    for f in findings:
        k = (f["rule"], f["location"], f["text"].lower())
        if k in seen:
            continue
        seen.add(k)
        out.append(f)
    out.sort(key=lambda f: (-f["severity"], f["category"]))
    return out


def slop_score(findings, n_words, rhythm_pen):
    """0-100 Slop Score (see references/methodology.md > Scoring).

    W = sum of severity weights (1 / 2.5 / 5) of language findings (platform
    findings are reported but not scored). D = W per 100 words, with at least
    40 words in the denominator so short copy is not over-punished.
    score = 100 * (1 - e^(-D/12)) + rhythm penalty (0, 5 or 10), capped at 100.
    """
    w = sum(SEV_WEIGHT[f["severity"]] for f in findings if f["category"] != "P" and f["rule"] not in ("L7",))
    density = w / max(n_words, 40) * 100           # weighted findings per 100 words
    score = 100 * (1 - math.exp(-density / 12)) + rhythm_pen
    return int(min(100, round(score)))


def band(score):
    if score <= 15:
        return "Clean"
    if score <= 35:
        return "Light slop"
    if score <= 60:
        return "Noticeable slop"
    return "Heavy slop"


NUM = re.compile(r"(?<![\w.])[$€£]?\d[\d,]*(?:\.\d+)?\s?(?:%|x\b|k\b|m\b|bn\b)?", re.I)


def numbers_in(text):
    out = set()
    for m in NUM.finditer(text):
        v = m.group(0).strip().lower().replace(",", "").lstrip("$€£").strip()
        if re.fullmatch(r"\d", v):
            continue
        out.add(v)
    return out


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def to_markdown(path, channel, findings, score, n_words, rhythm, notes):
    risk = sum(1 for f in findings if f["severity"] == 3)
    lines = [f"## Slop scan: {os.path.basename(path) if path != '-' else 'pasted text'}",
             "",
             f"**Slop Score {score}/100 ({band(score)})** · {len(findings)} findings · {risk} risk flags · "
             f"{n_words} words · channel: {channel}" + (f" · rhythm variation {rhythm}" if rhythm is not None else ""),
             ""]
    for n in notes:
        lines.append(f"> Note: {n}")
    if notes:
        lines.append("")
    counts = {}
    for f in findings:
        counts[f["category"]] = counts.get(f["category"], 0) + 1
    lines.append("| UNSLOP | Findings |")
    lines.append("|---|---|")
    for c in "UNSLOP":
        lines.append(f"| {c} · {CATEGORY_NAMES[c]} | {counts.get(c, 0)} |")
    lines.append("")
    if not findings:
        lines.append("No surface patterns found. Still review voice, proof and fit by hand.")
        return "\n".join(lines)
    lines.append("| # | Sev | Cat | Where | Text | Issue | Fix |")
    lines.append("|---|---|---|---|---|---|---|")
    for i, f in enumerate(findings, 1):
        cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {i} | {f['severity']} | {f['category']} | {cell(f['location'])} | {cell(f['text'])} | "
                     f"{cell(f['issue'])} | {cell(f['fix'])} |")
    lines.append("")
    lines.append("Severity: 1 polish · 2 noticeable · 3 credibility or compliance risk. "
                 "The score measures AI-style patterns, not authorship.")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline AI-slop scanner for marketing assets (Unslop: Growth Marketing).")
    ap.add_argument("input", help="file path, or - to read text from standard input")
    ap.add_argument("--channel", default="auto", choices=CHANNELS)
    ap.add_argument("--format", default="md", choices=("md", "json"))
    ap.add_argument("--compare", metavar="FIXED", help="compare with a fixed version: score change and new numbers")
    ap.add_argument("--facts", metavar="FILE", action="append", default=[],
                    help="source-of-truth file (fact sheet, brand guide); its numbers count as allowed in --compare")
    ap.add_argument("--version", action="version", version=f"slop_scan {VERSION}")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        return 3 if e.code else 0
    try:
        segs, notes, rnotes, channel = load(args.input, args.channel)
        if channel == "auto":
            channel = guess_channel(segs)
        if not segs and not notes:
            raise InputError("No readable text was found in this file.")
        findings, score, n_words, rhythm, lw = analyse(segs, notes, channel)
        if lw:
            rnotes.append(lw)
        result = {"tool": "slop_scan", "version": VERSION, "input": args.input, "channel": channel,
                  "score": score, "band": band(score), "words": n_words, "rhythm_variation": rhythm,
                  "risk_flags": sum(1 for f in findings if f["severity"] == 3),
                  "findings": findings, "notes": rnotes}
        if args.compare:
            segs2, notes2, _, _ = load(args.compare, channel)
            f2, s2, w2, r2, _ = analyse(segs2, notes2, channel)
            before = numbers_in("\n".join(s.text for s in segs))
            for fpath in args.facts:
                fsegs, _, _, _ = load(fpath, "generic")
                before |= numbers_in("\n".join(s.text for s in fsegs))
            after = numbers_in("\n".join(s.text for s in segs2))
            result["compare"] = {"fixed_score": s2, "fixed_band": band(s2), "fixed_findings": len(f2),
                                 "fixed_risk_flags": sum(1 for f in f2 if f["severity"] == 3),
                                 "new_numbers": sorted(after - before),
                                 "remaining": f2[:25]}
        if args.format == "json":
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            out = to_markdown(args.input, channel, findings, score, n_words, rhythm, rnotes)
            if args.compare:
                c = result["compare"]
                out += (f"\n\n## Before vs after\n\nSlop Score {score} → **{c['fixed_score']}** ({c['fixed_band']}) · "
                        f"risk flags {result['risk_flags']} → {c['fixed_risk_flags']}\n")
                if c["new_numbers"]:
                    out += ("\n**Numbers in the fix that are not in the original (check each one is real):** "
                            + ", ".join(c["new_numbers"]) + "\n")
                else:
                    out += "\nNo new numbers were introduced.\n"
                if c["remaining"]:
                    out += "\nRemaining findings in the fix:\n" + "\n".join(
                        f"- [{f['severity']}] {f['location']}: {f['issue']} ({f['text']})" for f in c["remaining"])
            print(out)
        return 0
    except InputError as e:
        msg = {"tool": "slop_scan", "error": str(e)}
        print(json.dumps(msg) if args.format == "json" else f"Could not scan: {e}", file=sys.stderr if args.format != "json" else sys.stdout)
        return 2
    except RecursionError:
        print("Could not scan: the file is nested too deeply.", file=sys.stderr)
        return 2
    except MemoryError:
        print("Could not scan: the file is too large for this device.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
