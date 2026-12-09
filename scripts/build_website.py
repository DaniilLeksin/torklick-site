#!/usr/bin/env python3
"""Build TorKlick's static Pages site; release builds require public author details."""
import argparse
import html
import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'website'
OUTPUT = ROOT / '_site'


def build(preview=False):
    author = json.loads((SOURCE / 'author.json').read_text())
    name = author.get('name', '').strip()
    address = author.get('address', [])
    if not isinstance(address, list) or not all(isinstance(line, str) for line in address):
        raise ValueError('author.json address must be an array of public postal address lines')
    address = [line.strip() for line in address if line.strip()]
    complete = bool(name and len(address) >= 2)
    if not complete and not preview:
        raise ValueError('Publication blocked: confirm the public author name and postal address in website/author.json. Use --preview for an unpublished local preview.')
    identity = ('<address>' + '<br>'.join(html.escape(line) for line in [name, *address]) + '</address>') if complete else '<p class="draft-identity">Lokaler Entwurf: Name und Kontaktanschrift werden vor der Veröffentlichung ergänzt.</p>'
    notice = '<p class="preview-notice">Lokale Vorschau · Noch nicht veröffentlicht</p>' if preview else ''
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    shutil.copytree(SOURCE / 'assets', OUTPUT / 'assets')
    (OUTPUT / '.nojekyll').touch()
    for path in SOURCE.glob('*.html'):
        content = path.read_text().replace('{{AUTHOR_BLOCK}}', identity).replace('{{PREVIEW_NOTICE}}', notice)
        if '{{' in content:
            raise ValueError(f'Unresolved template in {path.name}')
        if preview:
            content = content.replace('<head>', '<head><meta name="robots" content="noindex, nofollow">', 1)
        (OUTPUT / path.name).write_text(content)
    validate()
    print(('PREVIEW' if preview else 'PUBLICATION') + f' build ready: {OUTPUT}')


def validate():
    class Document(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.ids, self.references, self.titles, self.mains = set(), [], 0, 0
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if 'id' in attrs:
                if attrs['id'] in self.ids:
                    raise ValueError('Duplicate ID: ' + attrs['id'])
                self.ids.add(attrs['id'])
            self.references.extend(attrs[key] for key in ('href', 'src') if key in attrs)
            self.titles += tag == 'title'
            self.mains += tag == 'main'
            if tag == 'script':
                raise ValueError('Unexpected JavaScript in the static site')
    docs = {}
    for path in OUTPUT.glob('*.html'):
        doc = Document()
        doc.feed(path.read_text())
        if doc.titles != 1 or (path.name != '404.html' and doc.mains != 1):
            raise ValueError('Missing title or main landmark: ' + path.name)
        docs[path] = doc
    for path, doc in docs.items():
        for ref in doc.references:
            url = urlsplit(ref)
            if url.scheme or url.netloc or url.path.startswith('/'):
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_file():
                raise ValueError(f'Broken local reference in {path.name}: {ref}')
            if url.fragment and target in docs and url.fragment not in docs[target].ids:
                raise ValueError(f'Broken fragment in {path.name}: {ref}')
    print(f'Validated {len(docs)} HTML pages, local links, assets, and section anchors')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    try:
        build(args.preview)
    except (ValueError, KeyError) as error:
        parser.exit(1, str(error) + '\n')
