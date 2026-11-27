"""Build native language files from reviewed translations; no network required."""
from collections import Counter
import configparser
import json
from pathlib import Path
import re
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream"
TRANSLATIONS = ROOT / "translations"
OUTPUT = ROOT / "dist" / "addons" / "arcdps"
ARC_FILENAME = "arcdps_lang.ini"
KILLPROOF_FILENAME = "arcdps_killproof_lang_zh-cn.ini"


def read_ini(path):
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    parser.read_string(path.read_text(encoding="utf-8-sig"))
    return {section: dict(parser[section]) for section in parser.sections()}


def check_tokens(source, translated, context):
    non_ascii_punctuation = {char for char in translated if ord(char) > 127 and unicodedata.category(char).startswith("P")}
    if non_ascii_punctuation:
        raise ValueError(f"{context}: punctuation must be ASCII: {non_ascii_punctuation}")
    source_words = re.findall(r"[A-Za-z]+", source)
    for word in re.findall(r"[A-Za-z]+", translated):
        original_forms = {item for item in source_words if item.lower() == word.lower()}
        if original_forms and word not in original_forms:
            raise ValueError(f"{context}: retained English casing changed: {word} / {original_forms}")
    patterns = (r"@\d+", r"\{[^{}]*\}", r"%(?:\d+\$)?[-+#0]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:ll|l|z|I64)?[diuoxXfFeEgGaAcsp]", r"###?[^\s]*")
    for pattern in patterns:
        if Counter(re.findall(pattern, source)) != Counter(re.findall(pattern, translated)):
            raise ValueError(f"{context}: format tokens differ")
    if "\ufffd" in translated:
        raise ValueError(f"{context}: invalid text encoding")


def build_arc():
    enum_text = (UPSTREAM / "arcdps-enum.c").read_text(encoding="utf-8")
    ids = {}
    value = -1
    for match in re.finditer(r"^\s*(LANG_\w+)\s*(?:=\s*(\d+))?\s*,?\s*(?://.*)?$", enum_text, re.M):
        value = int(match[2]) if match[2] else value + 1
        ids[match[1]] = value
    defaults = (UPSTREAM / "arcdps-default.c").read_text(encoding="utf-8")
    source = {}
    for match in re.finditer(r'lang\[(LANG_\w+)\]\s*=\s*"((?:\\.|[^"\\])*)";', defaults):
        source[ids[match[1]]] = json.loads('"' + match[2] + '"')
    # A new source expression needs explicit handling instead of silently losing it.
    assignments = re.findall(r"^\s*lang\[", defaults, re.M)
    if len(assignments) != len(source) + 1 or "lang[LANG_NULLSTR] = 0;" not in defaults:
        raise ValueError("arcdps: unsupported source assignment")
    translated = {}
    for line in (TRANSLATIONS / "arcdps.zh-CN.txt").read_text(encoding="utf-8").splitlines():
        key, text = line.split("=", 1)
        key = int(key)
        if key in translated:
            raise ValueError(f"arcdps: duplicate ID {key}")
        translated[key] = text
    if translated.keys() != source.keys():
        raise ValueError(f"arcdps: missing={source.keys() - translated.keys()}, obsolete={translated.keys() - source.keys()}")
    for key, text in source.items():
        if text and not translated[key]:
            raise ValueError(f"arcdps: empty translation {key}")
        check_tokens(text, translated[key], f"arcdps {key}")
    text = (
        "[lang]\n"
        "url=https://raw.githubusercontent.com/ezgame-cc/ezgame-cc-gw2-addons-chinese-translation/refs/heads/master/dist/addons/arcdps/arcdps_lang.ini\n"
        "; EzGame 简体中文,官方模板获取日期:2026-09-30\n"
    )
    text += "\n".join(f"{key}={translated[key]}" for key in sorted(source)) + "\n"
    # Arc explicitly requires UTF-16 with BOM, unlike the extension INI files.
    (OUTPUT / ARC_FILENAME).write_bytes(b"\xff\xfe" + text.replace("\n", "\r\n").encode("utf-16-le"))
    return len(source)


def build_extension(name, parts):
    source = read_ini(UPSTREAM / f"{name}-en.ini")
    translated = {}
    for part in parts:
        for section, values in read_ini(TRANSLATIONS / f"{part}.zh-CN.ini").items():
            if section in translated:
                raise ValueError(f"{name}: duplicate section {section}")
            translated[section] = values
    if source.keys() != translated.keys():
        raise ValueError(f"{name}: section mismatch")
    lines = ['; EzGame 简体中文;请选择"简体中文(EzGame)"', ""]
    count = 0
    for section, values in source.items():
        zh = translated[section]
        if values.keys() != zh.keys():
            raise ValueError(f"{name}/{section}: missing={values.keys() - zh.keys()}, obsolete={zh.keys() - values.keys()}")
        lines.append(f"[{section}]")
        for key, value in values.items():
            if not zh[key]:
                raise ValueError(f"{name}: empty {key}")
            check_tokens(value, zh[key], f"{name} {key}")
            lines.append(f"{key} = {zh[key]}")
            count += 1
        lines.append("")
    return "\n".join(lines), count


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    _, boon_count = build_extension("boon-table", ["boon-table", "extension"])
    killproof, killproof_count = build_extension("killproof", ["extension", "killproof", "keybindings"])
    counts = {
        "arcdps": build_arc(),
        "killproof": killproof_count,
        "boon-table-draft": boon_count,
    }
    (OUTPUT / KILLPROOF_FILENAME).write_text(killproof, encoding="utf-8")
    readme = ROOT / "使用说明.txt"
    archive = ROOT / "dist" / "ezgame-arcdps-zh-CN.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as output:
        for filename in (ARC_FILENAME, KILLPROOF_FILENAME):
            file = OUTPUT / filename
            output.write(file, file.relative_to(archive.parent).as_posix())
        output.write(ROOT / "licenses" / "Killproof-MIT.txt", "licenses/Killproof-MIT.txt")
        output.write(readme, readme.name)
    print(json.dumps(counts, ensure_ascii=False))
    print(archive)


if __name__ == "__main__":
    main()
