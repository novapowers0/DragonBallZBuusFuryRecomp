"""Fails when a string of the in-game menu has no Spanish.

The menu looks its English text up in two tables: the shared one in recomp-ui
and this game's own. A label edited in one place only would silently show in
English, so this compares the sources. No build and no ROM needed.
"""
from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[1]
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')


def strings(code):
    """C++ literals of `code`, comments dropped and adjacent literals joined."""
    code = re.sub(r"^\s*//.*$|\s//[^\"\n]*$", "", code, flags=re.M)
    code = re.sub(r'"\s*\n?\s*"', "", code)
    return [m.group(1) for m in STRING.finditer(code)]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def between(text, start, end):
    begin = text.index(start)
    return text[begin:text.index(end, begin)]


def keys(table):
    """First literal of every {"english", "localized"} pair."""
    found = strings(table)
    assert len(found) % 2 == 0, "translation table has an entry without a pair"
    assert all(found), "translation table has an empty string"
    names = found[::2]
    repeated = {name for name in names if names.count(name) > 1}
    assert not repeated, f"translated twice: {sorted(repeated)}"
    return set(names)


def test_every_menu_string_has_spanish():
    shared = keys(between(read("recomp-ui/src/common/launcher_i18n.cpp"),
                          "kSpanish[] = {", "\n};").split("{", 1)[1])
    own = keys(between(read("src/ui_text_es.h"), "kUiTextEs[] = {", "\n};").split("{", 1)[1])
    known = shared | own

    main = read("src/main.cpp")
    game = strings(between(main, "const gbarecomp::CheatPreset kCheats[]", "void configure_game"))
    game = [s for s in game if not re.match(r"[0-9A-F]{8} [0-9A-F]{4}", s)]
    game += strings(between(main, "kMenuSections[] = {", "};"))
    runtime = read("gbarecomp/src/runtime/runtime.cpp")
    rows = between(runtime, "RecompRuntimeUiItem colors_item", "runtime_ui_config.extra_items ")
    shared_rows = re.findall(r"\.(?:label|description|section)\s*=\s*((?:\"(?:[^\"\\]|\\.)*\"\s*)+);", rows)
    game += [text for row in shared_rows for text in strings(row)]
    notices = re.findall(r'ui_(?:tr|en)\(("(?:[^"\\]|\\.)*")', runtime)
    game += [text for notice in notices for text in strings(notice)]
    for choices in re.findall(r"const char\* const k\w*Choices\[\] = \{(.*?)\};", runtime, re.S):
        game += strings(choices)

    aids = read("src/gameplay_aids.cpp")
    helps = strings(between(aids, "kHealthChoices[] = {", "kOutfitKeys[] = {"))
    helps += strings(between(aids, "kItems[] = {", "\n};"))
    helps += strings(" ; ".join(re.findall(r'\btr\(("[^"]*")\)', aids)))
    game += [s for s in helps if not re.match(r"(game|info)\.", s)]

    for manifest in sorted(ROOT.glob("mods/preloaded/packages/*/*/manifest.toml")):
        data = tomllib.loads(manifest.read_text(encoding="utf-8"))
        game.append(data["name"])
        game += [f[k] for f in data["feature"] for k in ("name", "description", "group")]

    missing = sorted({part for text in game
                      for part in (text.split("/") if text.startswith(("Cheats/", "Adventure/")) else [text])
                      if part not in known})
    assert len(game) > 60 and len(shared_rows) > 15 and len(notices) > 15 and len(helps) > 40, "the sources moved; update this check"
    assert not missing, "no Spanish for:\n  " + "\n  ".join(missing)
    used = {part for text in game for part in text.split("/")} | set(game)
    unused = sorted(own - used)
    assert not unused, "translated but no longer in the menu:\n  " + "\n  ".join(unused)


if __name__ == "__main__":
    test_every_menu_string_has_spanish()
    print("menu text OK")
