import base64
from pathlib import Path
import tempfile

import settings_backup as backup


def test_round_trip():
    instance = '9300a63f-e237-4419-9636-e347a7aa692e'
    image = '{bea74dbb-fa72-40c9-b4d2-2585ac3015a5}.jpg'
    encoded = base64.b64encode(('file:///C:/test/html_storage/assets/media/' + image).encode('utf-16-be')).decode('ascii')
    original = f'''<root><data><base><id>{{{instance}}}</id><typeId>{backup.WIDGET}</typeId></base><data size="dynamic"><value0><key>helltideImage</key><value>{encoded}</value></value0><value1><key>textSize</key><value>ORIGINAL</value></value1></data></data><other>UNRELATED</other></root>'''
    with tempfile.TemporaryDirectory(dir=backup.ROOT / 'build') as temp:
        root = Path(temp)
        cue = root / 'cue'
        artwork = root / 'artwork'
        browser = cue / 'html_widgets_browser_storage' / (instance + '_test')
        other_browser = browser.parent / 'unrelated'
        media = cue / 'html_storage/assets/media'
        storage = cue / 'dashlcd/storage'
        for directory in (browser, other_browser, media, storage.parent, artwork):
            directory.mkdir(parents=True, exist_ok=True)
        storage.write_text(original, encoding='utf-8')
        (browser / 'prefs').write_text('original')
        (other_browser / 'prefs').write_text('unrelated')
        (media / image).write_bytes(b'original imported image')
        for name in backup.ARTWORK:
            (artwork / name).write_bytes(b'original artwork')
        saved = root / 'saved'
        backup.save_backup(cue, artwork, saved)
        storage.write_text(original.replace('ORIGINAL', 'CHANGED'), encoding='utf-8')
        (browser / 'prefs').write_text('changed')
        (browser / 'stale').write_text('must disappear')
        (media / image).write_bytes(b'changed imported image')
        (artwork / 'helltide.jpg').write_bytes(b'changed artwork')
        backup.restore_backup(cue, artwork, saved, root / 'rollback')
        assert storage.read_text() == original
        assert (browser / 'prefs').read_text() == 'original'
        assert not (browser / 'stale').exists()
        assert (other_browser / 'prefs').read_text() == 'unrelated'
        assert (media / image).read_bytes() == b'original imported image'
        assert (artwork / 'helltide.jpg').read_bytes() == b'original artwork'


if __name__ == '__main__':
    test_round_trip()
    print('Scoped backup and restore checks passed')
