#!/usr/bin/env python3
"""Fabrique une version réduite de Font Awesome Free avec seulement les icônes de liste.txt,
et une version réduite de Material Symbols Outlined avec les icônes de material.txt.

Usage : python3 icons/build.py   (depuis la racine du dépôt)
Dépendances : pip install fonttools brotli
Écrit icons/dist/ : fa-cc.css + une police .woff2 par style utilisé + material-cc.woff2.
"""
import hashlib, io, os, re, sys, urllib.request
from fontTools.ttLib import TTFont
from fontTools import subset

FA_VERSION = "6.7.2"
SRC = f"https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@{FA_VERSION}"
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
CACHE = os.path.join(HERE, ".cache", FA_VERSION)
FONTS = {  # nom de fichier FA -> famille CSS
    "fa-solid-900": "Font Awesome 6 Free",
    "fa-regular-400": "Font Awesome 6 Free",
    "fa-brands-400": "Font Awesome 6 Brands",
}


def fetch(path):
    local = os.path.join(CACHE, path)
    if not os.path.exists(local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        with urllib.request.urlopen(f"{SRC}/{path}", timeout=60) as r, open(local, "wb") as f:
            f.write(r.read())
    with open(local, "rb") as f:
        return f.read()


def read_list(fichier="liste.txt", prefixe="fa-"):
    names = []
    with open(os.path.join(HERE, fichier), encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            for word in line.split():
                word = word.lower()
                if prefixe and not word.startswith(prefixe):
                    word = prefixe + word
                names.append((word, n))
    return names


def split_rules(css):
    """Découpe une CSS minifiée en règles de premier niveau (gère les @keyframes imbriqués)."""
    rules, depth, start = [], 0, 0
    for i, c in enumerate(css):
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                rules.append(css[start:i + 1])
                start = i + 1
    return rules


ICON_RULE = re.compile(r'^([^{]+)\{--fa:"\\?([^"]+)"\}$')


def main():
    css = fetch("css/all.min.css").decode("utf-8")
    header = css[: css.index("*/") + 2]
    body = css[len(header):]
    wanted = read_list()
    if not wanted:
        sys.exit("liste.txt est vide")

    # nom d'icône (ou alias) -> code
    codes, brands, section = {}, set(), "free"
    for rule in split_rules(body):
        if rule.startswith("@font-face"):
            section = "brands" if "Brands" in rule else "free"
        m = ICON_RULE.match(rule)
        if m:
            v = m.group(2)
            cp = int(v, 16) if len(v) > 1 else ord(v)
            for sel in m.group(1).split(","):
                codes[sel.strip()[1:]] = cp
                if section == "brands":
                    brands.add(sel.strip()[1:])

    unknown = [(w, n) for w, n in wanted if w not in codes and not is_modifier(w)]
    if unknown:
        msg = "\n".join(f"  ligne {n} : {w}" for w, n in unknown)
        sys.exit("Icônes inconnues dans Font Awesome Free " + FA_VERSION + " (faute de frappe, ou icône Pro payante) :\n" + msg
                 + "\nCherche le bon nom sur https://fontawesome.com/search?ic=free")
    keep = {w for w, _ in wanted if w in codes}

    # sous-ensemble de chaque police
    os.makedirs(DIST, exist_ok=True)
    for f in os.listdir(DIST):
        os.remove(os.path.join(DIST, f))
    fontfiles = {}
    for name in FONTS:
        font = TTFont(io.BytesIO(fetch(f"webfonts/{name}.woff2")), recalcTimestamp=False)
        cmap = font.getBestCmap()
        mine = {w for w in keep if (w in brands) == (name == "fa-brands-400")}
        cps = sorted({codes[w] for w in mine if codes[w] in cmap})
        if not cps:
            continue
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = []
        opts.hinting = False
        opts.name_IDs = ["*"]  # garde la licence OFL dans le fichier
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=cps)
        sub.subset(font)
        out = io.BytesIO()
        font.flavor = "woff2"
        font.save(out)
        data = out.getvalue()
        h = hashlib.sha1(data).hexdigest()[:8]
        fname = f"{name}.woff2"
        with open(os.path.join(DIST, fname), "wb") as f:
            f.write(data)
        fontfiles[name] = f"{fname}?v={h}"
        print(f"{fname}: {len(cps)} icônes, {len(data)} octets")

    # CSS : on garde tout sauf les icônes non listées et les polices inutiles
    out = [header.replace("*/", " * Version réduite Cloud City 2177 : icônes de liste.txt uniquement.\n */")]
    for rule in split_rules(body):
        m = ICON_RULE.match(rule)
        if m:
            sels = [s for s in m.group(1).split(",") if s.strip()[1:] in keep]
            if sels:
                out.append(",".join(sels) + rule[len(m.group(1)):])
            continue
        if rule.startswith("@font-face"):
            fm = re.search(r"url\(\.\./webfonts/([a-z0-9-]+)\.woff2\)", rule)
            if not fm or fm.group(1) not in fontfiles:
                continue
            rule = re.sub(r"src:[^;}]+", f'src:url({fontfiles[fm.group(1)]}) format("woff2")', rule)
        out.append(rule)
    text = "".join(out)
    with open(os.path.join(DIST, "fa-cc.css"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"fa-cc.css: {len(keep)} icônes, {len(text.encode())} octets")
    material()


# Material Symbols Outlined (version mobile de Forumactif) : Google Fonts fabrique lui-même la
# police réduite à partir des noms (paramètre icon_names), ligatures et codes compris.
MATERIAL_CSS = ("https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:"
                "opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200&display=block&icon_names=")
NAVIGATEUR = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def material():
    wanted = sorted({w for w, _ in read_list("material.txt", prefixe="")})
    bad = [w for w in wanted if not re.fullmatch(r"[a-z0-9_]+", w)]
    if bad:
        sys.exit("Noms invalides dans material.txt (minuscules, chiffres et _ seulement) : " + " ".join(bad))
    if not wanted:
        return
    req = urllib.request.Request(MATERIAL_CSS + ",".join(wanted), headers={"User-Agent": NAVIGATEUR})
    with urllib.request.urlopen(req, timeout=60) as r:
        css = r.read().decode("utf-8")
    m = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\) format\('woff2'\)", css)
    if not m:
        sys.exit("Google Fonts n'a pas renvoyé de police woff2 :\n" + css[:500])
    with urllib.request.urlopen(m.group(1), timeout=60) as r:
        data = r.read()
    with open(os.path.join(DIST, "material-cc.woff2"), "wb") as f:
        f.write(data)
    print(f"material-cc.woff2: {len(wanted)} icônes, {len(data)} octets")


MODIFIERS = re.compile(r"^fa-(solid|regular|brands|classic|fw|lg|sm|xs|xl|2xs|2xl|\d+x|spin|spin-pulse|spin-reverse|pulse|beat|beat-fade|fade|bounce|flip|shake|border|pull-left|pull-right|pull-start|pull-end|li|ul|stack|stack-1x|stack-2x|inverse|rotate-\d+|rotate-by|flip-horizontal|flip-vertical|flip-both|width-auto)$")


def is_modifier(w):
    return bool(MODIFIERS.match(w))


if __name__ == "__main__":
    main()
