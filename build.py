import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path(os.environ['APPDATA']) / 'Corsair/CUE5/html_widgets/com/streamspell/diablo4tracker'
TARGET = ROOT / 'build/com/alientech/diablo4tracker'
URL = 'https://github.com/DrWize/alien-tech-diablo-iv-tracker'
VERSION = '1.1.2'
MEDIA_VIEWER = Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'Corsair/Corsair iCUE5 Software/widgets/com/corsair/common/tools/media_viewer'
BACKGROUNDS = {
    'helltide': ('helltideImage', 'Helltide'),
    'expansionHelltide': ('expansionHelltideImage', 'Expansion Helltide'),
    'worldBoss': ('worldBossImage', 'World Boss'),
    'legion': ('legionImage', 'Legion'),
}
CARD_SETTINGS = [('Zoom', 'Zoom', 100, 50, 300, 5), ('OffsetX', 'Horizontal position', 0, -100, 100, 1), ('OffsetY', 'Vertical position', 0, -100, 100, 1)]


def replace(text, old, new):
    if old not in text:
        raise ValueError(f'Original widget differs: {old[:80]}')
    return text.replace(old, new, 1)


def build():
    manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['version'] != '1.0.2':
        raise ValueError('Expected StreamSpell widget version 1.0.2')
    shutil.copytree(SOURCE, TARGET, dirs_exist_ok=True)
    manifest.update(id='com.alientech.diablo4tracker', name='Alien Tech Diablo IV Tracker', author='Alien Tech (based on StreamSpell)', version=VERSION, preview_icon='resources/alien-tech.png')
    (TARGET / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    shutil.copytree(ROOT / 'artwork', TARGET / 'resources', dirs_exist_ok=True)
    shutil.copytree(MEDIA_VIEWER, TARGET / 'common/tools/media_viewer', dirs_exist_ok=True)
    html = TARGET / 'index.html'
    text = html.read_text(encoding='utf-8')
    text = text.replace("tr('Diablo 4 Tracker')", 'Diablo 4 Tracker').replace('resources/streamspell-logo.png', 'resources/alien-tech.png').replace('alt="StreamSpell"', 'alt="Alien Tech"').replace('Open StreamSpell on Elgato Marketplace', 'Open Alien Tech on GitHub').replace('resources/icon.svg', 'resources/alien-tech.png').replace('type="image/svg+xml"', 'type="image/png"')
    github_label = f'Alien Tech - GitHub - v{VERSION} ↗'
    start = text.index('<button id="browse-widgets"')
    end = text.index('</button>', text.index('id="get-help"')) + len('</button>')
    text = text[:start] + f"""<button class="support-action" id="support-streamspell" type="button" role="menuitem">{github_label}</button>
            <small class="widget-credit" role="none">Based on <button id="browse-widgets" type="button" role="menuitem">StreamSpell ↗</button></small>""" + text[end:]
    text = replace(text, '<button class="support-action"', '<button id="toggle-date" type="button" role="menuitemcheckbox" aria-checked="true">Show event date and time</button>\n            <button id="toggle-seconds" type="button" role="menuitemcheckbox" aria-checked="true">Show seconds</button>\n            <button id="toggle-caption" type="button" role="menuitemcheckbox" aria-checked="true">Show countdown captions</button>\n            <button class="support-action"')
    text = replace(text, '<button id="toggle-date"', '''<div class="shadow-setting" role="none">
              <label for="countdown-shadow">Countdown shadow size <output id="countdown-shadow-value" for="countdown-shadow">5 px</output></label>
              <input id="countdown-shadow" type="range" min="1" max="25" step="1" value="5" />
            </div>
            <button id="toggle-date"''')
    text = text.replace('class="event-card" data-event=', 'class="event-card" role="button" tabindex="0" aria-pressed="false" data-event=')
    text = replace(text, "img-src 'self' data:;", "img-src 'self' data: file:;")
    properties = []
    groups = []
    native_names = ['countdownFontSize', 'upcomingAlerts']
    properties.append('  <meta name="x-icue-property" content="countdownFontSize" data-label="\'Countdown font size\'" data-type="slider" data-default="48" data-min="20" data-max="80" data-step="1" data-unit-label="\'px\'" />')
    properties.append('  <meta name="x-icue-property" content="upcomingAlerts" data-label="\'Five-minute event alerts\'" data-type="switch" data-default="true" />')
    groups.append({'title': "'Countdown and alerts'", 'properties': native_names.copy()})
    for event, (name, label) in BACKGROUNDS.items():
        names = [name, event + 'Visible']
        properties.append(f'  <meta name="x-icue-property" content="{name}" data-label="\'Background image\'" data-type="media-selector" data-filters="[\'*.png\', \'*.jpg\', \'*.jpeg\', \'*.webp\']" />')
        properties.append(f'  <meta name="x-icue-property" content="{event}Visible" data-label="\'Show {label}\'" data-type="switch" data-default="true" />')
        for suffix, title, default, minimum, maximum, step in CARD_SETTINGS:
            key = event + suffix
            names.append(key)
            properties.append(f'  <meta name="x-icue-property" content="{key}" data-label="\'{title}\'" data-type="slider" data-default="{default}" data-min="{minimum}" data-max="{maximum}" data-step="{step}" data-unit-label="\'%\'" />')
        native_names.extend(names[1:])
        groups.append({'title': f"'{label}'", 'properties': names})
    properties = '\n'.join(properties)
    text = replace(text, '  <script id="x-icue-groups"', properties + '\n  <script id="x-icue-groups"')
    text = replace(text, '"textSize"] }]</script>', '"textSize"] }, ' + ', '.join(json.dumps(group) for group in groups) + ']</script>')
    text = replace(text, '  <link rel="stylesheet" href="styles/diablo-4-tracker.css" />', '  <link rel="stylesheet" href="common/tools/media_viewer/MediaViewer.css" />\n  <script src="common/tools/media_viewer/MediaViewer.js"></script>\n  <link rel="stylesheet" href="styles/diablo-4-tracker.css" />')
    for event in BACKGROUNDS:
        text = replace(text, f'data-event="{event}" data-state="loading">', f'data-event="{event}" data-state="loading">\n        <div class="event-art" aria-hidden="true"><div class="event-media"></div></div>')
    html.write_text(text, encoding='utf-8')
    js = TARGET / 'scripts/diablo-4-tracker.js'
    text = js.read_text(encoding='utf-8')
    getters = '\n'.join(f'    {name}: () => (typeof {name} !== "undefined" ? {name} : undefined),' for name in native_names)
    text = replace(text, '  const BARE = {', '  const BARE = {\n' + getters)
    text = re.sub(r'  function formatDuration\(milliseconds\) \{.*?\n  \}', '''  function formatDuration(milliseconds) {
    if (secondsVisible()) {
      const seconds = Math.max(0, Math.ceil(milliseconds / 1000));
      const hours = Math.floor(seconds / 3600);
      const minutes = Math.floor(seconds / 60) % 60;
      const prefix = hours ? hours + "h:" + String(minutes).padStart(2, "0") : String(minutes);
      return prefix + "m:" + String(seconds % 60).padStart(2, "0") + "s";
    }
    const total = Math.max(0, Math.ceil(milliseconds / MINUTE));
    const hours = Math.floor(total / 60);
    const minutes = total % 60;
    return hours ? `${hours}h:${String(minutes).padStart(2, "0")}m` : `${minutes}m`;
  }''', text, count=1, flags=re.S)
    text = replace(text, '  const SUPPORT_URL = ', f'  const REPOSITORY_URL = "{URL}";\n  const SUPPORT_URL = ')
    for old, new in [('t("Browse Widgets")','"StreamSpell ↗"'),('t("Support StreamSpell")',f'"{github_label}"'),('t("Open StreamSpell on Elgato Marketplace")','"Open Alien Tech on GitHub"'),('t("Open StreamSpell menu")','"Open settings"'),('t("StreamSpell menu")','"Settings"')]:
        text = text.replace(old,new)
    text = replace(text, 'const url = new URL(raw);', 'const url = new URL(raw);\n      if (url.href === REPOSITORY_URL) return url.href;')
    text = re.sub(r'  function renderCard\(key, view, nowMs\) \{.*?\n  \}', '''  function setText(element, value) {
    if (element.textContent !== value) element.textContent = value;
  }
  function renderCard(key, view, nowMs) {
    const card = cards[key];
    if (card.root.dataset.state !== view.state) card.root.dataset.state = view.state;
    const alert = String(isUpcomingAlert(key, view.target - nowMs));
    if (card.root.dataset.alert !== alert) card.root.dataset.alert = alert;
    setText(card.stateLabel, view.label);
    setText(card.caption, view.caption);
    setText(card.timer, formatDuration(view.target - nowMs));
    if (card.lastTarget !== view.target || card.lastLocale !== timeLocale()) {
      card.lastTarget = view.target;
      card.lastLocale = timeLocale();
      setText(card.time, formatEventTime(view.target));
      const timestamp = new Date(view.target).toISOString();
      if (card.time.dateTime !== timestamp) card.time.dateTime = timestamp;
    }
  }''', text, count=1, flags=re.S)
    # Keep wrapping and row fitting, with static ellipses if a title is too long.
    text = re.sub(r'    document.querySelectorAll\("\.card-top\.one-line h2"\)\.forEach\(\(h2\) => \{.*?\n    \}\);', '', text, count=1, flags=re.S)
    text = replace(text, '    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;\n', '')
    text = replace(text, '  function initialize() {', (ROOT / 'backgrounds.js').read_text(encoding='utf-8') + '\n  function initialize() {')
    text = replace(text, '  function initialize() {', (ROOT / 'card-settings.js').read_text(encoding='utf-8') + '\n  function initialize() {')
    text = replace(text, '  function initialize() {', '''  const secondsKey = "alientech.show-seconds.v1";
  let secondsOverride;
  function secondsVisible() {
    return secondsOverride ?? true;
  }
  function setupSeconds() {
    const button = document.getElementById("toggle-seconds");
    try {
      const saved = localStorage.getItem(secondsKey);
      if (saved === "true" || saved === "false") secondsOverride = saved === "true";
    } catch (_) {}
    function sync() {
      const visible = secondsVisible();
      button.setAttribute("aria-checked", String(visible));
      button.textContent = "Show seconds";
    }
    button.addEventListener("click", () => {
      secondsOverride = !secondsVisible();
      try { localStorage.setItem(secondsKey, String(secondsOverride)); } catch (_) {}
      sync();
      render();
      alignCardTops();
    });
    sync();
  }
  function setupVisibilityPreference(id, key, hiddenClass, label) {
    const button = document.getElementById(id);
    let visible = true;
    try { visible = localStorage.getItem(key) !== "false"; } catch (_) {}
    function apply() {
      document.documentElement.classList.toggle(hiddenClass, !visible);
      button.setAttribute("aria-checked", String(visible));
      button.textContent = label;
    }
    button.addEventListener("click", () => {
      visible = !visible;
      try { localStorage.setItem(key, String(visible)); } catch (_) {}
      apply();
      alignCardTops();
    });
    apply();
  }
  function setupCountdownShadow() {
    const key = "alientech.countdown-shadow.v1";
    const slider = document.getElementById("countdown-shadow");
    const output = document.getElementById("countdown-shadow-value");
    function normalize(value) {
      const size = Number(value);
      return value !== null && value !== "" && Number.isFinite(size) ? Math.min(25, Math.max(1, Math.round(size))) : 5;
    }
    function apply(value) {
      const size = normalize(value);
      slider.value = String(size);
      output.textContent = `${size} px`;
      document.documentElement.style.setProperty("--countdown-shadow", `${size}px`);
      return size;
    }
    let saved = null;
    try { saved = localStorage.getItem(key); } catch (_) {}
    apply(saved);
    slider.addEventListener("input", () => {
      const size = apply(slider.value);
      try { localStorage.setItem(key, String(size)); } catch (_) {}
    });
  }
  let settingsIdleTimer;
  function wakeSettingsIcon() {
    el.settingsButton.classList.remove("idle-hidden");
    clearTimeout(settingsIdleTimer);
    settingsIdleTimer = setTimeout(() => {
      if (el.settingsMenu.hidden) el.settingsButton.classList.add("idle-hidden");
    }, 10000);
  }
  function initialize() {
    setupCountdownShadow();
    setupVisibilityPreference("toggle-date", "alientech.show-event-date.v1", "hide-event-date", "Show event date and time");
    setupSeconds();
    setupVisibilityPreference("toggle-caption", "alientech.show-caption.v1", "hide-event-caption", "Show countdown captions");
    for (const event of ["pointerdown", "pointermove", "touchstart", "keydown", "focusin"]) {
      document.addEventListener(event, wakeSettingsIcon, { passive: true, capture: true });
    }
    wakeSettingsIcon();''')
    text = replace(text, '    el.settingsButton.setAttribute("aria-expanded", String(open));', '    el.settingsButton.setAttribute("aria-expanded", String(open));\n    wakeSettingsIcon();')
    text = replace(text, 'applyTheme(); render(); alignCardTops();', 'refreshAppearance(); applyEventBackgrounds();')
    text = replace(text, '    if (document.fonts && document.fonts.ready) document.fonts.ready.then(alignCardTops);', '    applyEventBackgrounds();\n    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { alignCardTops(); applyEventBackgrounds(); });')
    text = replace(text, '    applyTheme();\n    updateLanguage();\n    render();\n    alignCardTops();', '    refreshAppearance();\n    updateSelection(selection);')
    text = replace(text, 'const cards = [...document.querySelectorAll(".event-card")];', 'const cards = [...document.querySelectorAll(".event-card:not([hidden])")];')
    text = text.replace('size > 43', 'size > 20').replace('Math.max(43, size - 3)', 'Math.max(20, size - 3)')
    text = replace(text, '  function settingsChanged() {\n    applyTheme();\n    updateLanguage();\n    render();\n    alignCardTops();\n  }', '''  let appearanceSignature;
  function refreshAppearance() {
    const signature = JSON.stringify([window.innerWidth, window.innerHeight, icueLanguage() || navigator.language,
      ...["textColor", "accentColor", "backgroundColor", "transparency", "textSize", "countdownFontSize", "upcomingAlerts", ...Object.keys(cards).map(key => key + "Visible")].map(name => property(name, null))]);
    if (signature === appearanceSignature) return;
    appearanceSignature = signature;
    applyTheme();
    applyCardSettings();
    updateLanguage();
    render();
    alignCardTops();
  }
  function settingsChanged() {
    refreshAppearance();
    applyEventBackgrounds();
  }''')
    text = replace(text, '  function render(nowMs = Date.now()) {', '''  const selectionKey = "alientech.event-selection.v1";
  let selection = null;
  try { selection = JSON.parse(localStorage.getItem(selectionKey)); } catch (_) {}
  function updateSelection(next) {
    selection = next;
    try {
      if (next) localStorage.setItem(selectionKey, JSON.stringify(next));
      else localStorage.removeItem(selectionKey);
    } catch (_) {}
    for (const [key, card] of Object.entries(cards)) {
      card.root.classList.toggle("selected", !!next && next.key === key);
      card.root.classList.toggle("dimmed", !!next && next.key !== key);
      card.root.setAttribute("aria-pressed", String(!!next && next.key === key));
    }
  }
  for (const [key, card] of Object.entries(cards)) {
    const toggle = () => {
      const target = Date.parse(card.time.dateTime);
      updateSelection(selection && selection.key === key ? null :
        Number.isFinite(target) && target > Date.now() ? { key, target } : null);
    };
    card.root.addEventListener("click", toggle);
    card.root.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); toggle(); }
    });
  }
  function render(nowMs = Date.now()) {
    if (selection && (!Object.hasOwn(cards, selection.key) || !Number.isFinite(selection.target) || selection.target <= nowMs)) updateSelection(null);''')
    text = replace(text,'el.brandLink.addEventListener("click", () => openExternal(WIDGETS_URL));','el.brandLink.addEventListener("click", () => openExternal(REPOSITORY_URL));')
    text = replace(text,'openExternal(SUPPORT_URL);','openExternal(REPOSITORY_URL);')
    text = re.sub(r'    getHelp: [^\n]+\n|    el.getHelp.textContent = [^\n]+\n|  el.getHelp.addEventListener\("click", .*?\n  }\);', '', text, flags=re.S)
    if 'el.getHelp' in text:
        raise ValueError('Unexpected help menu reference')
    js.write_text(text, encoding='utf-8')
    css = TARGET / 'styles/diablo-4-tracker.css'
    with css.open('a', encoding='utf-8') as out:
        out.write('\n' + (ROOT / 'theme.css').read_text(encoding='utf-8'))
    print(TARGET)


if __name__ == '__main__':
    build()
