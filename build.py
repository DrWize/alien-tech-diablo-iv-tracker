import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path(os.environ['APPDATA']) / 'Corsair/CUE5/html_widgets/com/streamspell/diablo4tracker'
TARGET = ROOT / 'build/com/alientech/diablo4tracker'
URL = 'https://github.com/DrWize/alien-tech-diablo-iv-tracker'
VERSION = '1.0.3'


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
    html = TARGET / 'index.html'
    text = html.read_text(encoding='utf-8')
    text = text.replace("tr('Diablo 4 Tracker')", 'Diablo 4 Tracker').replace('resources/streamspell-logo.png', 'resources/alien-tech.png').replace('alt="StreamSpell"', 'alt="Alien Tech"').replace('Open StreamSpell on Elgato Marketplace', 'Open Alien Tech on GitHub').replace('resources/icon.svg', 'resources/alien-tech.png').replace('type="image/svg+xml"', 'type="image/png"')
    text = text.replace('Browse Widgets</button>', 'Original widget · StreamSpell</button>').replace('Support StreamSpell</button>', 'Alien Tech · GitHub</button>').replace('Get Help</button>', f'About · v{VERSION}</button>')
    text = replace(text, '<button id="get-help"', '<button id="toggle-date" type="button" role="menuitemcheckbox" aria-checked="true">Show event date and time: On</button>\n            <button id="toggle-caption" type="button" role="menuitemcheckbox" aria-checked="true">Show countdown captions: On</button>\n            <button id="get-help"')
    text = replace(text, '<button id="toggle-date"', '''<div class="shadow-setting" role="none">
              <label for="countdown-shadow">Countdown shadow size <output id="countdown-shadow-value" for="countdown-shadow">5 px</output></label>
              <input id="countdown-shadow" type="range" min="1" max="25" step="1" value="5" />
            </div>
            <button id="toggle-date"''')
    text = text.replace('class="event-card" data-event=', 'class="event-card" role="button" tabindex="0" aria-pressed="false" data-event=')
    html.write_text(text, encoding='utf-8')
    js = TARGET / 'scripts/diablo-4-tracker.js'
    text = js.read_text(encoding='utf-8')
    text = re.sub(r'  function formatDuration\(milliseconds\) \{.*?\n  \}', '''  function formatDuration(milliseconds) {
    const total = Math.max(0, Math.ceil(milliseconds / MINUTE));
    const hours = Math.floor(total / 60);
    const minutes = total % 60;
    return hours ? `${hours}h:${String(minutes).padStart(2, "0")}m` : `${minutes}m`;
  }''', text, count=1, flags=re.S)
    text = replace(text, '  const SUPPORT_URL = ', f'  const REPOSITORY_URL = "{URL}";\n  const SUPPORT_URL = ')
    for old, new in [('t("Browse Widgets")','"Original widget · StreamSpell"'),('t("Support StreamSpell")','"Alien Tech · GitHub"'),('t("Get Help")',f'"About · v{VERSION}"'),('t("Open StreamSpell on Elgato Marketplace")','"Open Alien Tech on GitHub"'),('t("Open StreamSpell menu")','"Open settings"'),('t("StreamSpell menu")','"Settings"')]:
        text = text.replace(old,new)
    text = replace(text, 'const url = new URL(raw);', 'const url = new URL(raw);\n      if (url.href === REPOSITORY_URL) return url.href;')
    text = replace(text, 'card.caption.textContent = short ? view.caption + "\\u00a0\\u00b7 " + shortTime(view.target) : view.caption;', 'card.caption.textContent = view.caption;')
    text = replace(text, '  function initialize() {', '''  function setupVisibilityPreference(id, key, hiddenClass, label) {
    const button = document.getElementById(id);
    let visible = true;
    try { visible = localStorage.getItem(key) !== "false"; } catch (_) {}
    function apply() {
      document.documentElement.classList.toggle(hiddenClass, !visible);
      button.setAttribute("aria-checked", String(visible));
      button.textContent = `${label}: ${visible ? "On" : "Off"}`;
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
    setupVisibilityPreference("toggle-caption", "alientech.show-caption.v1", "hide-event-caption", "Show countdown captions");
    for (const event of ["pointerdown", "pointermove", "touchstart", "keydown", "focusin"]) {
      document.addEventListener(event, wakeSettingsIcon, { passive: true, capture: true });
    }
    wakeSettingsIcon();''')
    text = replace(text, '    el.settingsButton.setAttribute("aria-expanded", String(open));', '    el.settingsButton.setAttribute("aria-expanded", String(open));\n    wakeSettingsIcon();')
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
    text = replace(text, '    render();\n    alignCardTops();', '    render();\n    updateSelection(selection);\n    alignCardTops();')
    text = replace(text,'el.brandLink.addEventListener("click", () => openExternal(WIDGETS_URL));','el.brandLink.addEventListener("click", () => openExternal(REPOSITORY_URL));')
    text = replace(text,'openExternal(SUPPORT_URL);','openExternal(REPOSITORY_URL);')
    text = replace(text,'    openExternal(HELP_URL);',f'    el.settingsMenu.hidden = false;\n    el.settingsButton.setAttribute("aria-expanded", "true");\n    el.getHelp.textContent = "Alien Tech v{VERSION} · Based on StreamSpell v1.0.2";')
    js.write_text(text, encoding='utf-8')
    css = TARGET / 'styles/diablo-4-tracker.css'
    with css.open('a', encoding='utf-8') as out:
        out.write('\n' + (ROOT / 'theme.css').read_text(encoding='utf-8'))
    print(TARGET)


if __name__ == '__main__':
    build()
