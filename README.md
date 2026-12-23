# Alien Tech Diablo IV Tracker

Local customization for StreamSpell Diablo 4 Tracker 1.0.2. The original widget is required. Run `python build.py` to generate a separate iCUE widget, then copy `build/com/alientech/diablo4tracker` to `%APPDATA%/Corsair/CUE5/html_widgets/com/alientech/diablo4tracker`. Restart iCUE and add Alien Tech Diablo IV Tracker to the XENEON EDGE.

## Features

- Compact bottom-right countdowns (`1h:40m`, `20m`), rounded up to the next minute, with a thin outline and adjustable 1–25 px text shadow (default 5 px).
- Show or hide the event date and time via the widget gear menu. The choice is saved locally.
- Show or hide countdown captions independently. The gear fades after 10 seconds of inactivity and reappears on touch, pointer movement or keyboard interaction. It stays visible while the menu is open.
- Countdown and event status text are updated only when the displayed values change. Event deadlines are still checked once per second; active borders and titles are static.
- In iCUE widget settings, use **Event backgrounds** to choose a PNG, JPEG or WebP for any card and adjust its position, zoom or rotation. Clear the image selection to restore the default artwork. The iCUE media editor stores the selections; the widget keeps a local static background if an imported image cannot load.
- Tap to select, switch or clear. The choice is stored with its exact event deadline and expires automatically.
- Local artwork and settings links.

## Attribution

Original widget by [StreamSpell](https://marketplace.elgato.com/@streamspell?extension=widgets). The installed widget contains no license file. The repository stores customization code; generated widget files and artwork are excluded from Git.

Local artwork sources:
- Helltide: https://d4guides.gg/assets/img/guide-uploads/39/h-llenblut-ber-der-verfluchten-karte-6af103c0.webp
- World Boss: https://d4guides.gg/assets/img/general/wb_ashava.jpg
- Legion (Azmodan, Lord of Sin): https://d4guides.gg/assets/img/bosses/azmodan.jpg
- Expansion: https://blizzard.gamespress.com/en/Diablo-IV-Lord-of-Hatred (Cinematic Mephisto Emerge)
- Alien Tech logo: user-provided artwork, saved locally as AlienTech3.png.
