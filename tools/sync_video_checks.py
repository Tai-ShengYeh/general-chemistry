"""Refresh the offline video controls, preserving each deck's inline practice questions."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / 'tools/video_checks.html').read_text('utf-8').strip()
BLOCK = re.compile(r'<!-- VIDEO-CHECKS:BEGIN -->.*?<!-- VIDEO-CHECKS:END -->', re.S)
MARKER = '/* VIDEO-DATA */'


def update(path):
    page = path.read_text('utf-8')
    block, = BLOCK.findall(page)
    text = block.split(MARKER, 1)[1]
    bank, end = json.JSONDecoder().raw_decode(text)
    clips = set(re.findall(r'animations/[^/"]+/([^/"]+\.mp4)', page))
    if set(bank) != clips:
        raise ValueError(f'{path.name}: check video filenames and prompts')
    for clip, items in bank.items():
        if len(items) != 2 or items[0]['at'] >= items[1]['at']:
            raise ValueError(f'{clip}: expected two ordered checkpoints')
        for q in items:
            if not (0 <= q['from'] < q['at'] and 0 <= q['answer'] < len(q['options']) == 3):
                raise ValueError(f'{clip}: check replay time and choices')
    rendered = TEMPLATE.replace(MARKER + '{}', MARKER + text[:end])
    if block != rendered:
        path.write_text(page.replace(block, rendered), encoding='utf-8', newline='\n')
    return len(bank)


if __name__ == '__main__':
    decks = sorted((ROOT / 'docs').glob('新W??_*.html'))
    count = sum(update(deck) for deck in decks)
    print(f'{len(decks)} decks, {count} videos, {2*count} checks')
