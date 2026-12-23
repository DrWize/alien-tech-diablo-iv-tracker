"""Back up and restore only the installed Alien Tech widget's settings and artwork."""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
CUE = Path(os.environ['APPDATA']) / 'Corsair/CUE5'
WIDGET = 'com.alientech.diablo4tracker'
ARTWORK = ('alien-tech.png', 'helltide.jpg', 'expansion.jpg', 'world-boss.jpg', 'legion.jpg')
UUID = r'[0-9a-fA-F-]{36}'
MEDIA_NAME = re.compile(r'html_storage/assets/media/(\{' + UUID + r'\}\.(?:png|jpe?g|webp))', re.I)


def require_closed():
    result = subprocess.run(['tasklist.exe', '/FI', 'IMAGENAME eq iCUE.exe', '/FO', 'CSV', '/NH'], capture_output=True, text=True, check=True)
    if 'icue.exe' in result.stdout.lower():
        raise RuntimeError('Close iCUE before backing up or restoring widget settings.')


def widget_settings(raw):
    parsed = ET.fromstring(raw)
    matches = [node for node in parsed.iter('data') if node.findtext('base/typeId') == WIDGET and node.find('data') is not None]
    if len(matches) != 1:
        raise ValueError('Expected exactly one installed Alien Tech widget instance.')
    instance_id = matches[0].findtext('base/id').strip('{}')
    if not re.fullmatch(UUID, instance_id):
        raise ValueError('Invalid widget instance ID.')
    pattern = r'(<typeId>' + re.escape(WIDGET) + r'</typeId>.*?<data size="dynamic">)(.*?)(</data>)'
    entries = list(re.finditer(pattern, raw, re.S))
    if len(entries) != 1:
        raise ValueError('Could not uniquely locate native widget settings.')
    return instance_id, entries[0]


def imported_media(settings):
    names = set()
    values = ET.fromstring('<data>' + settings + '</data>')
    for entry in values:
        if not (entry.findtext('key') or '').endswith('Image'):
            continue
        encoded = entry.findtext('value') or ''
        data = base64.b64decode(encoded + '=' * (-len(encoded) % 4))
        # iCUE stores the media object's path as a Qt UTF-16BE string. Check both byte alignments.
        for offset in range(2):
            text = unquote(data[offset:].decode('utf-16-be', errors='ignore'))
            names.update(MEDIA_NAME.findall(text.replace('\\', '/')))
    return sorted(names)


def safe_child(parent, name):
    path = (parent / name).resolve()
    if path.parent != parent.resolve():
        raise ValueError(f'Unsafe backup path: {name}')
    return path


def save_backup(cue, artwork, destination):
    storage = cue / 'dashlcd/storage'
    raw = storage.read_text(encoding='utf-8-sig')
    instance, match = widget_settings(raw)
    destination.mkdir(parents=True, exist_ok=False)
    media = imported_media(match.group(2))
    browser_root = cue / 'html_widgets_browser_storage'
    browser_names = sorted(path.name for path in browser_root.iterdir() if path.is_dir() and path.name.lower().startswith(instance.lower() + '_')) if browser_root.exists() else []
    for name in browser_names:
        shutil.copytree(safe_child(browser_root, name), destination / 'browser' / name)
    for name in media:
        source = safe_child(cue / 'html_storage/assets/media', name)
        if not source.is_file():
            raise FileNotFoundError(f'Imported media missing: {name}')
        (destination / 'media').mkdir(exist_ok=True)
        shutil.copy2(source, destination / 'media' / name)
        preview = source.with_name(source.stem + '_preview')
        if preview.is_file():
            shutil.copy2(preview, destination / 'media' / preview.name)
    (destination / 'artwork').mkdir()
    for name in ARTWORK:
        shutil.copy2(artwork / name, destination / 'artwork' / name)
    (destination / 'manifest.json').write_text(json.dumps({'format': 1, 'widget': WIDGET, 'instance': instance, 'native_settings': match.group(2), 'browser': browser_names, 'media': media}, indent=2), encoding='utf-8')
    print(f'Backup saved: {destination}')


def restore_backup(cue, artwork, source, rollback):
    storage = cue / 'dashlcd/storage'
    raw = storage.read_text(encoding='utf-8-sig')
    instance, match = widget_settings(raw)
    metadata = json.loads((source / 'manifest.json').read_text(encoding='utf-8'))
    if metadata.get('format') != 1 or metadata.get('widget') != WIDGET or metadata.get('instance') != instance:
        raise ValueError('Backup is not for this installed widget instance.')
    updated = raw[:match.start(2)] + metadata['native_settings'] + raw[match.end(2):]
    if widget_settings(updated)[0] != instance:
        raise ValueError('Invalid restored widget settings.')
    if sorted(metadata['media']) != imported_media(metadata['native_settings']):
        raise ValueError('Backup media manifest does not match native settings.')
    for name in metadata['browser']:
        if not name.lower().startswith(instance.lower() + '_') or not safe_child(source / 'browser', name).is_dir():
            raise ValueError('Invalid browser storage backup.')
    for name in metadata['media']:
        if not safe_child(source / 'media', name).is_file():
            raise FileNotFoundError(name)
    for name in ARTWORK:
        if not (source / 'artwork' / name).is_file():
            raise FileNotFoundError(name)
    # Save the current instance before restoring. Move complete browser data out of iCUE's
    # active directory so stale LevelDB files cannot mix with the restored preferences.
    save_backup(cue, artwork, rollback)
    browser_root = cue / 'html_widgets_browser_storage'
    browser_root.mkdir(exist_ok=True)
    retired = cue / ('alientech-restore-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    retired.mkdir()
    for path in browser_root.iterdir():
        if path.is_dir() and path.name.lower().startswith(instance.lower() + '_'):
            path.rename(retired / path.name)
    for name in metadata['browser']:
        shutil.copytree(safe_child(source / 'browser', name), safe_child(browser_root, name))
    media_root = cue / 'html_storage/assets/media'
    media_root.mkdir(parents=True, exist_ok=True)
    for name in metadata['media']:
        asset = safe_child(source / 'media', name)
        shutil.copy2(asset, safe_child(media_root, name))
        preview = asset.with_name(asset.stem + '_preview')
        if preview.is_file():
            shutil.copy2(preview, safe_child(media_root, preview.name))
    installed = cue / 'html_widgets/com/alientech/diablo4tracker/resources'
    for name in ARTWORK:
        shutil.copy2(source / 'artwork' / name, artwork / name)
        if installed.is_dir():
            shutil.copy2(source / 'artwork' / name, installed / name)
    temp = storage.with_name('storage.alientech-restore-tmp')
    temp.write_text(updated, encoding='utf-8')
    os.replace(temp, storage)
    print(f'Restored: {source}; previous settings: {rollback}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['backup', 'restore'])
    parser.add_argument('folder', type=Path, nargs='?')
    args = parser.parse_args()
    require_closed()
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    if args.action == 'backup':
        save_backup(CUE, ROOT / 'artwork', args.folder or ROOT / 'settings-backups' / timestamp)
    else:
        if args.folder is None:
            parser.error('restore requires a backup folder')
        restore_backup(CUE, ROOT / 'artwork', args.folder, ROOT / 'settings-backups' / ('before-restore-' + timestamp))
