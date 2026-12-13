"""Build localized scripts without touching the working tree or network identifiers."""
import hashlib
import json
from pathlib import Path
import re
import sys

LITERAL = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
CYRILLIC = re.compile('[А-Яа-яЁё]')
FORMATS = re.compile(r'%[dsf]|\\n')


def generate(language, output):
    if language not in ('RU', 'EN'):
        raise ValueError(language)
    translations = json.loads(Path('en.json').read_text('utf8'))
    used = set()

    def render(match):
        key = match[1]
        if not CYRILLIC.search(key) and key not in translations:
            return match[0]
        translated = translations[key]
        if FORMATS.findall(key) != FORMATS.findall(translated) or '"' in translated:
            raise ValueError(key)
        used.add(key)
        return '"' + translated + '"'

    output.mkdir()
    hashes = []
    for path in [Path('setup.cs'), *sorted(Path('OceanDuo').glob('*.gd'))]:
        ru = path.read_text('utf8')
        en = LITERAL.sub(render, ru)
        if path.name == 'panel.gd':
            en = en.replace('I18n.STR.get("ru",', 'I18n.STR.get("en",')
        if CYRILLIC.search(en):
            raise ValueError(f'Untranslated text in {path}')
        current, other = (ru, en) if language == 'RU' else (en, ru)
        (output / path.name).write_bytes(current.encode())
        if path.suffix == '.gd' and current != other:
            digest = hashlib.sha256(other.encode()).hexdigest().upper()
            hashes.append('        { "' + path.stem + '", "' + digest + '" },')
    if used != translations.keys():
        raise ValueError(translations.keys() - used)
    source = """using System.Collections.Generic;
static class OtherLanguage {
    public static readonly Dictionary<string,string> Files = new Dictionary<string,string> {
""" + '\n'.join(hashes) + '\n    };\n}\n'
    (output / 'OtherLanguage.cs').write_bytes(source.encode())


if __name__ == '__main__':
    generate(sys.argv[1], Path(sys.argv[2]))
