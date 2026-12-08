#!/usr/bin/env python3
# vendored from syncytium2/armory @ e4d5e694a072de3e0728fc29452e303d92121bf7 — tools/spelling/american_on_write.py
# instrument: retrieval
# enforces: 2026-11-19-d7b0-american-english-in-everything-the-estate-writes.md
# vendor: applies-to
# wire: PreToolUse Write|Edit|MultiEdit|NotebookEdit|Bash
"""american_on_write — refuse a write that adds British spelling, and name the American form.

    PreToolUse (Write|Edit|MultiEdit|NotebookEdit|Bash):  python3 tools/spelling/american_on_write.py
    python3 tools/spelling/american_on_write.py --selftest
    python3 tools/spelling/american_on_write.py --check FILE ...   report, read-only

WHY A HOOK. Tony, 2026-10-16: his writing is American English from now on, and existing British
spellings stay where they are. A CLAUDE.md rule is "worthless for this purpose". Several site
sessions passed the rule along by hand that day, and lookedright.tonydefazio.com needed 41 words
changed across six pages. A rule a session must remember at the moment of writing is not a
control; one that fires on the write is.

IT BLOCKS BEFORE THE WRITE, AND REWRITES NOTHING. PreToolUse sees the text a call is about to
write. On a finding it exits 2, and Claude Code hands the message back to the session, which
makes the fix itself. A clean call prints nothing.

ONLY WHAT THE CALL ADDS. The file as it is and the file as it would be are both read, and a
British word is reported only if the call raises its count. Old records, handoffs and quotes
keep their spelling, and an edit that reflows a paragraph containing "colour" is not blamed
for it.

WHAT COUNTS AS A WORD HERE.
  - prose files (.md .txt .html .tex .rst and no extension): the text, minus code spans and
    fences, block quotes, HTML tags and URLs.
  - code: comments, and string literals with a space in them. A one-word string is usually a
    key, and renaming a data key can wipe saved state (the course site's readers), so it is
    left alone. Identifiers never match: GEN_COLOURS, drawColour and colour_map are not words.
  - data (.json .jsonl .csv .tsv): never checked. Keys must not change, and values are often
    verbatim quotes from papers.
  - ALL-CAPS tokens are never checked.

HOW A SESSION MAKES AN EXCEPTION, without help from anyone:
  - quote it. Text inside "double", “curly” or ‘single curly’ quotes is someone else's words:
    Oxford's "AI Competency Centre" passes.
  - a name passes by its capital: a capitalized word that is not the first of a sentence is
    read as a name ("the Centre for Neuroscience"), and so is a sentence's first word when the
    next word is capitalized too.
  - list it in `.spelling-allow` at the repository root, one word or phrase per line. The file
    is committed, so an exception is visible and reviewable. Lines starting `#` are comments.
  - a whole file that must spell British forms, such as this tool's own word list, is exempted
    by a `path: <glob>` line in the same file, matched from the repository root.
There is no environment variable to turn it off: a hook runs in Claude Code's environment, not
the session's, so a session could not set one.

WHAT IT DOES NOT SEE. Bash is checked only for heredocs written to a file
(`cat > f <<EOF`, `tee f <<EOF`). Text a script writes (`python -c`, `sed -i`, a program's
output) is not seen. Neither is a file a person saves by hand.

THE WORD LIST is the one the short-course site pass used on 2026-10-16, widened by the medical
spellings this estate writes about (oestrous, oestradiol, haemo-). -ise words that are -ise in
American English too (promise, exercise, advise, revise ...) are excluded by name.
"""
import json
import os
import re
import sys
from collections import Counter

PROSE_EXT = {".md", ".markdown", ".txt", ".html", ".htm", ".tex", ".rst", ""}
DATA_EXT = {".json", ".jsonl", ".csv", ".tsv", ".lock", ".svg", ".xml"}
HASH_COMMENT = {".py", ".sh", ".bash", ".zsh", ".r", ".yaml", ".yml", ".toml", ".ps1", ".rb", ".pl"}
SLASH_COMMENT = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".c", ".h", ".cpp", ".java", ".css", ".go", ".rs", ".swift"}
PCT_COMMENT = {".m"}
ALLOW_FILE = ".spelling-allow"

# Variants American usage accepts as well (Tony, 2026-11-19: "common variants are ok i like grey in some
# situations"): grey, catalogue and ageing are not flagged, so they are absent from the list below.

# -ise words that are -ise in American English too. Matched on the stem, so inflections follow.
ISE_OK = set("""advertise advise apprise arise chastise circumcise clockwise comprise compromise
concise demise despise devise disguise enterprise excise exercise expertise franchise guise
improvise incise likewise merchandise mortise otherwise paradise precise premise promise reprise
revise rise streetwise sunrise supervise surmise surprise televise treatise vise wise anise
valise elise noise poise raise praise cruise bruise turquoise tortoise porpoise expertise
franchise cerise denise louise chemise""".split())

# A prefixed form of one of those passes too (unsupervised), but only for the longer words: a
# suffix match on "arise" or "rise" would let summarise and prioritise through.
ISE_OK_LONG = tuple(w for w in ISE_OK if len(w) >= 7)
# The plural of an -ysis noun is spelled the same in both: analyses, paralyses.
NOT_BRITISH = {"analyses", "paralyses", "dialyses", "hydrolyses", "catalyses"}

OUR = """behaviour colour favour flavour honour humour labour neighbour rumour savour harbour vapour
vigour valour candour armour odour endeavour parlour splendour tumour clamour saviour rigour
fervour ardour""".split()
OUR_SUFFIX = r"(?:s|ed|ing|ful|fully|less|able|ably|ite|ites|ism|er|ers|al|ally|hood|y)?"

SINGLE = {
    "labelled": "labeled", "labelling": "labeling", "travelled": "traveled", "travelling": "traveling",
    "traveller": "traveler", "travellers": "travelers", "modelled": "modeled", "modelling": "modeling",
    "modeller": "modeler", "cancelled": "canceled", "cancelling": "canceling", "signalled": "signaled",
    "signalling": "signaling", "levelled": "leveled", "levelling": "leveling", "fuelled": "fueled",
    "fuelling": "fueling", "channelled": "channeled", "tunnelled": "tunneled", "totalled": "totaled",
    "counselled": "counseled", "counsellor": "counselor", "quarrelled": "quarreled",
    "jewellery": "jewelry", "woollen": "woolen", "enrolment": "enrollment", "fulfil": "fulfill",
    "fulfils": "fulfills", "fulfilment": "fulfillment", "skilful": "skillful", "wilful": "willful",
    "licence": "license", "licences": "licenses", "centre": "center", "centres": "centers",
    "centred": "centered", "centring": "centering", "theatre": "theater", "fibre": "fiber",
    "fibres": "fibers", "litre": "liter", "litres": "liters", "calibre": "caliber", "sombre": "somber",
    "spectre": "specter", "lustre": "luster", "metre": "meter", "metres": "meters",
    
    
    "judgement": "judgment", "judgements": "judgments", "defence": "defense", "offence": "offense",
    "pretence": "pretense", "sceptic": "skeptic", "sceptics": "skeptics", "sceptical": "skeptical",
    "scepticism": "skepticism", "programme": "program", "programmes": "programs",
    "aluminium": "aluminum", "plough": "plow", "tyre": "tire", "tyres": "tires", "cheque": "check",
    "manoeuvre": "maneuver", "manoeuvres": "maneuvers", "aeroplane": "airplane",
    "artefact": "artifact", "artefacts": "artifacts", "whilst": "while",
    "practise": "practice", "practised": "practiced", "practises": "practices",
    "practising": "practicing",
    "oestrous": "estrous", "oestrus": "estrus", "oestrogen": "estrogen", "oestradiol": "estradiol",
    "oestrogens": "estrogens", "foetus": "fetus", "foetal": "fetal", "oedema": "edema",
    "paediatric": "pediatric", "orthopaedic": "orthopedic", "diarrhoea": "diarrhea",
    "anaemia": "anemia", "anaesthesia": "anesthesia", "anaesthetic": "anesthetic",
    "anaesthetised": "anesthetized", "haemoglobin": "hemoglobin", "haematology": "hematology",
    "haemorrhage": "hemorrhage", "leukaemia": "leukemia", "ischaemia": "ischemia",
    "ischaemic": "ischemic", "oesophagus": "esophagus", "caesarean": "cesarean",
}

ISE_RX = re.compile(r"^([a-z]{3,}?)(is|ys)(e|es|ed|ing|er|ers|ation|ations|able|ability)$")
OUR_RX = re.compile(r"^(" + "|".join(OUR) + r")" + OUR_SUFFIX + r"$")
WORD_RX = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]+(?:'[a-z]+)?(?![A-Za-z0-9_])")


def american(word):
    """The American form of a British spelling, or None if the word is not one."""
    w = word.lower()
    if w in NOT_BRITISH:
        return None
    if w in SINGLE:
        return SINGLE[w]
    m = OUR_RX.match(w)
    if m:
        stem = m.group(1)
        return stem[:-3] + "or" + w[len(stem):]
    m = ISE_RX.match(w)
    if m:
        stem, core, tail = m.groups()
        base = stem + core + "e"
        if base in ISE_OK or w in ISE_OK or base.endswith("wise") or base.endswith(ISE_OK_LONG):
            return None
        if stem[-1] in "aeiou" or stem.endswith("c") or len(stem) < 3:
            return None                      # raise, noise, precise, rise: not the -ise family
        if core == "is" and tail in ("e", "es", "ed", "ing") and stem.endswith(("ver", "pr", "ad")):
            return None
        return stem + ("iz" if core == "is" else "yz") + tail
    return None


def _strip_quotes(line):
    return re.sub(r'"[^"\n]*"|“[^”\n]*”|‘[^’\n]*’', " ", line)


def _prose_segments(text):
    """The parts of a prose file a person reads as the author's own words."""
    out, fence = [], False
    text = re.sub(r"(?s)<!--.*?-->", " ", text)
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            continue
        if fence or re.match(r"^\s{0,3}>", line):
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"<[^>]*>", " ", line)
        line = re.sub(r"\]\([^)]*\)|https?://\S+", " ", line)
        out.append(_strip_quotes(line))
    return out


def _code_segments(text, ext):
    out = []
    marker = "#" if ext in HASH_COMMENT else "//" if ext in SLASH_COMMENT else "%" if ext in PCT_COMMENT else None
    if ext in SLASH_COMMENT:
        for m in re.finditer(r"(?s)/\*.*?\*/", text):
            out.append(m.group(0))
        text = re.sub(r"(?s)/\*.*?\*/", " ", text)
    if ext == ".py":
        for m in re.finditer(r'(?s)("""|\'\'\')(.*?)\1', text):
            out.append(_strip_quotes(m.group(2)))
        text = re.sub(r'(?s)("""|\'\'\').*?\1', " ", text)
    for line in text.splitlines():
        for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'|`([^`\n]*)`', line):
            s = next(g for g in m.groups() if g is not None)
            if " " in s.strip():
                out.append(s)
        bare = re.sub(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'', " ", line)
        if marker and marker in bare:
            out.append(_strip_quotes(bare.split(marker, 1)[1]))
    return out


def segments(text, path):
    ext = os.path.splitext(path)[1].lower()
    if ext in DATA_EXT:
        return []
    if ext in PROSE_EXT:
        return _prose_segments(text)
    return _code_segments(text, ext)


def british_words(text, path, allow=()):
    """Counter of British words in the checkable text, keyed by the lowercase word."""
    found = Counter()
    for seg in segments(text, path):
        for phrase in allow:
            seg = re.sub(re.escape(phrase), " ", seg, flags=re.I)
        tokens = list(WORD_RX.finditer(seg))
        for i, m in enumerate(tokens):
            tok = m.group(0)
            if len(tok) > 1 and tok.isupper():
                continue
            if tok[0].isupper():
                before = seg[:m.start()].rstrip()
                starts = not before or before[-1] in ".!?:#*-|(" or before.endswith("\n")
                nxt = tokens[i + 1].group(0) if i + 1 < len(tokens) else ""
                if not starts or (nxt[:1].isupper()):
                    continue                      # a name, or the start of one
            if american(tok):
                found[tok.lower()] += 1
    return found


def load_allow(start):
    """(phrases, path globs, the directory the allow file is in) for the nearest allow file
    between `start` and the repository root."""
    d = os.path.abspath(start)
    while True:
        f = os.path.join(d, ALLOW_FILE)
        if os.path.isfile(f):
            try:
                with open(f, encoding="utf-8") as fh:
                    lines = [l.strip() for l in fh if l.strip() and not l.lstrip().startswith("#")]
            except OSError:
                return [], [], d
            globs = [l[5:].strip() for l in lines if l.startswith("path:")]
            return [l for l in lines if not l.startswith("path:")], globs, d
        if os.path.isdir(os.path.join(d, ".git")) or os.path.dirname(d) == d:
            return [], [], d
        d = os.path.dirname(d)


def exempt(path, globs, root):
    import fnmatch
    rel = os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")
    return any(fnmatch.fnmatch(rel, g) for g in globs)


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        return ""


def proposed(payload):
    """[(path, before, after)] for each file the call would write."""
    tool, ti = payload.get("tool_name"), payload.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if tool == "Write":
        return [(path, _read(path), ti.get("content") or "")]
    if tool in ("Edit", "MultiEdit"):
        before = after = _read(path)
        edits = ti.get("edits") or [ti]
        for e in edits:
            old, new = e.get("old_string") or "", e.get("new_string") or ""
            if old and old in after:
                after = after.replace(old, new) if e.get("replace_all") else after.replace(old, new, 1)
            else:                                  # cannot place it: judge the new text alone
                before, after = before + "\n" + old, after + "\n" + new
        return [(path, before, after)]
    if tool == "NotebookEdit":
        old = ""
        try:
            nb = json.loads(_read(path) or "{}")
            for c in nb.get("cells", []):
                if c.get("id") == ti.get("cell_id"):
                    old = "".join(c.get("source", []))
        except ValueError:
            pass
        kind = ".md" if ti.get("cell_type") == "markdown" else ".py"
        return [(path + kind, old, ti.get("new_source") or "")]
    if tool == "Bash":
        out = []
        cmd = ti.get("command") or ""
        cwd = payload.get("cwd") or os.getcwd()
        for m in re.finditer(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\s*\1\s*(?:\n|$)", cmd, re.S):
            line = cmd[:m.start()].split("\n")[-1] + cmd[m.start():m.start() + len(m.group(0).split("\n")[0])]
            t = re.search(r"(>>|>|\btee\s+-a\s+|\btee\s+)\s*['\"]?([^\s'\"<>|;&]+)", line)
            if t:
                # Resolve a relative target where the command will write it: the session's cwd, then any
                # `cd DIR` earlier in the command. Resolving against the hook's own cwd read an empty file,
                # so every British word already in the real one was blamed on this call.
                here = cwd
                for c in re.finditer(r"(?:^|[;&|]\s*|\n)\s*cd\s+['\"]?([^\s'\";&|]+)", cmd[:m.start()]):
                    here = os.path.join(here, os.path.expanduser(c.group(1)))
                target = os.path.normpath(os.path.join(here, os.path.expanduser(t.group(2))))
                before = _read(target)
                # `>` and plain `tee` replace the file; `>>` and `tee -a` append to it. Treating every
                # heredoc as an append counted the old text twice and blocked a rewrite that added nothing.
                append = t.group(1).strip() in (">>", "tee -a") or t.group(1).startswith("tee -a")
                out.append((target, before, (before + "\n" + m.group(2)) if append else m.group(2)))
        return out
    return []


def check(payload):
    """(exit code, message)."""
    found = []
    for path, before, after in proposed(payload):
        if not path:
            continue
        allow, globs, root = load_allow(os.path.dirname(os.path.abspath(path)) or ".")
        if exempt(path, globs, root):
            continue
        b, a = british_words(before, path, allow), british_words(after, path, allow)
        added = {w: a[w] - b[w] for w in a if a[w] > b[w]}
        if added:
            found.append((path, added))
    if not found:
        return 0, ""
    lines = ["BLOCKED: this write adds British spelling. Write American English (Tony, 2026-10-16).", ""]
    for path, added in found:
        lines.append(f"  {path}")
        for w, n in sorted(added.items()):
            lines.append(f"    {w} -> {american(w)}" + (f"   ({n} new)" if n > 1 else ""))
    lines += ["",
              "Only text this call adds is checked; existing British spelling is left alone.",
              'A quotation or a name can stay: put it in quotes ("AI Competency Centre"), or add the',
              f"word or phrase to {ALLOW_FILE} at the repository root, one per line, and commit it."]
    return 2, "\n".join(lines)


def selftest():
    import tempfile
    ok = True

    def t(cond, what):
        nonlocal ok
        ok = ok and bool(cond)
        print("  %-4s %s" % ("ok" if cond else "FAIL", what))

    for brit, am in (("colour", "color"), ("behaviours", "behaviors"), ("organise", "organize"),
                     ("organisation", "organization"), ("recognisable", "recognizable"),
                     ("analysed", "analyzed"), ("organiser", "organizer"), ("labelled", "labeled"),
                     ("centre", "center"), ("programmes", "programs"),
                     ("oestrous", "estrous"), ("favourite", "favorite"), ("summarise", "summarize"),
                     ("prioritised", "prioritized"), ("practise", "practice"), ("ovariectomised", "ovariectomized")):
        t(american(brit) == am, f"{brit} -> {am}")
    for word in ("promise", "exercise", "advise", "revise", "raise", "noise", "precise", "rise",
                 "otherwise", "surprised", "advertising", "supervisor", "color", "program",
                 "glamour", "wise", "cruise", "exercising", "compromised", "paradise",
                 "pairwise", "bitwise", "unsupervised", "analyses", "practice",
                 "grey", "greyed", "catalogue", "ageing", "chemise"):
        t(american(word) is None, f"{word} is not British")

    d = tempfile.mkdtemp(prefix="spell_")
    os.makedirs(os.path.join(d, ".git"))
    md = os.path.join(d, "notes.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write("The old behaviour stays.\n\nWe pick a colour here.\n")

    def write(path, content):
        return {"tool_name": "Write", "tool_input": {"file_path": path, "content": content}}

    def edit(path, old, new):
        return {"tool_name": "Edit", "tool_input": {"file_path": path, "old_string": old, "new_string": new}}

    code, msg = check(write(os.path.join(d, "new.md"), "Colour the bars and organise the panels.\n"))
    t(code == 2 and "colour -> color" in msg and "organise -> organize" in msg,
      "a new file with British spelling is blocked, each word named with its American form")
    t(check(write(os.path.join(d, "new.md"), "Color the bars.\n")) == (0, ""), "a clean write prints nothing")
    t(check(edit(md, "We pick a colour here.", "We pick a colour there.")) == (0, ""),
      "an edit that keeps an existing British word is not blamed for it")
    code, msg = check(edit(md, "We pick a colour here.", "We pick a colour and organise it."))
    t(code == 2 and "organise" in msg and "colour" not in msg and "behaviour" not in msg,
      "only the word the edit adds is reported")
    t(check(write(md, open(md, encoding="utf-8").read() + "Then we stop.\n")) == (0, ""),
      "rewriting a whole file that already said behaviour and colour adds nothing")
    t(check(write(os.path.join(d, "q.md"), 'Oxford calls it the "AI Competency Centre".\n')) == (0, ""),
      "a quoted name passes")
    t(check(write(os.path.join(d, "n.md"), "She works at the Centre for Neuroscience.\n")) == (0, ""),
      "a capitalized name mid-sentence passes")
    t(check(write(os.path.join(d, "s.md"), "Centre the title.\n"))[0] == 2,
      "the same word starting a sentence is checked")
    t(check(write(os.path.join(d, "b.md"), "> the colour of the night\n\n```\ncolour = 1\n```\n")) == (0, ""),
      "block quotes and code fences pass")
    py = "GEN_COLOURS = ['red']\ndrawColour = 1\nkey = d['colour']\n"
    t(check(write(os.path.join(d, "a.py"), py)) == (0, ""), "identifiers and a one-word key pass")
    t(check(write(os.path.join(d, "a.py"), py + "# pick a colour per group\n"))[0] == 2,
      "a comment in code is checked")
    t(check(write(os.path.join(d, "a.py"), py + 'title = "Colour by group"\n'))[0] == 2,
      "a sentence in a string is checked")
    t(check(write(os.path.join(d, "a.json"), '{"colour": "the colour of it"}')) == (0, ""),
      "data files are never checked")
    with open(os.path.join(d, ALLOW_FILE), "w", encoding="utf-8") as f:
        f.write("# names we keep\nprogramme\npath: lists/*.md\n")
    t(check(write(os.path.join(d, "p.md"), "The programme ran.\n")) == (0, ""), "the allow file lets a word pass")
    t(check(write(os.path.join(d, "p.md"), "The colour ran.\n"))[0] == 2, "and only that word")
    os.makedirs(os.path.join(d, "lists"))
    t(check(write(os.path.join(d, "lists", "british.md"), "colour, behaviour\n")) == (0, ""),
      "a file matched by a path line is exempt")
    t(check(write(os.path.join(d, "lists.md"), "colour\n"))[0] == 2, "and a file it does not match is not")
    target = os.path.join(d, "h.md")
    cmd = "cat > " + target + " <<'EOF'\nwe organise it\nEOF\n"
    t(check({"tool_name": "Bash", "tool_input": {"command": cmd}})[0] == 2, "a heredoc written to a file is checked")
    with open(target, "w", encoding="utf-8") as f:
        f.write("The colour stays.\n")
    same = "cat > " + target + " <<'EOF'\nThe colour stays.\nEOF\n"
    t(check({"tool_name": "Bash", "tool_input": {"command": same}}) == (0, ""),
      "a heredoc that overwrites a file with its own British text adds nothing (> replaces, not appends)")
    more = "cat >> " + target + " <<'EOF'\nWe organise it.\nEOF\n"
    t(check({"tool_name": "Bash", "tool_input": {"command": more}})[0] == 2, "an appending heredoc is still checked")
    rel = "cd " + d + " && cat > h.md <<'EOF'\nThe colour stays.\nNew line.\nEOF\n"
    t(check({"tool_name": "Bash", "tool_input": {"command": rel}, "cwd": "/"}) == (0, ""),
      "a relative target after cd is read where the command writes it, so its existing words are not new")
    rel2 = "cat > h.md <<'EOF'\nThe colour stays.\nWe organise it.\nEOF\n"
    code, msg = check({"tool_name": "Bash", "tool_input": {"command": rel2}, "cwd": d})
    t(code == 2 and "organise" in msg and "colour" not in msg,
      "a relative target is resolved against the session cwd, and only the added word is named")
    t(check({"tool_name": "Bash", "tool_input": {"command": "grep -rn colour docs"}}) == (0, ""),
      "a command that only reads is not")
    t(check({"tool_name": "Read", "tool_input": {"file_path": md}}) == (0, ""), "other tools are never checked")
    t(not british_words("ANALYSE THIS\n", "x.md"),
      "all-caps words pass")

    import subprocess
    r = subprocess.run([sys.executable, __file__], input=json.dumps(write(os.path.join(d, "z.md"), "a colour\n")),
                       capture_output=True, text=True)
    t(r.returncode == 2 and "colour -> color" in r.stderr, "run as a hook, a block is exit 2 with the reason on stderr")
    r = subprocess.run([sys.executable, __file__], input=json.dumps(write(os.path.join(d, "z.md"), "a color\n")),
                       capture_output=True, text=True)
    t(r.returncode == 0 and r.stdout == "" and r.stderr == "", "and a clean call is silent")

    print("selftest: " + ("PASS" if ok else "RED"))
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv[:1]:
        return selftest()
    if "--check" in argv[:1]:
        rc = 0
        for p in argv[1:]:
            allow, globs, root = load_allow(os.path.dirname(os.path.abspath(p)))
            if exempt(p, globs, root):
                continue
            words = british_words(_read(p), p, allow)
            for w, n in sorted(words.items()):
                print(f"{p}: {w} -> {american(w)} ({n})")
                rc = 1
        return rc
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return 0
    try:
        code, msg = check(payload)
    except Exception:                         # a bug here must never stop a write
        return 0
    if msg:
        sys.stderr.write(msg + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
