# Alien Tech Diablo IV Tracker

**Current release: v1.1.2**

Local customization for StreamSpell Diablo 4 Tracker 1.0.2. The original widget is required. Run `python build.py` to generate a separate iCUE widget, then copy `build/com/alientech/diablo4tracker` to `%APPDATA%/Corsair/CUE5/html_widgets/com/alientech/diablo4tracker`. Restart iCUE and add Alien Tech Diablo IV Tracker to the XENEON EDGE.

## Release notes

### v1.1.2

- Toggle event date and time, seconds and countdown captions with pill switches.
- Adjust countdown shadow size from 1 to 25 px.
- Use a wider settings panel that scrolls in short windows.
- Find the GitHub link and version on one row, with a compact StreamSpell credit below.

### v1.1.1

- Updated Helltide, World Boss, Legion and Expansion event artwork.
- Removed the divider below the header for a cleaner display.

### v1.1.0

- Added individual card visibility, image selection and crop controls in iCUE.
- Added adjustable countdown font size and optional five-minute World Boss and Legion alerts.
- Added tracker-specific settings backup and restore.

## Features

- Compact bottom-right countdowns (`1h:40m`, `20m`), rounded up to the next minute, with a thin outline and adjustable 1–25 px text shadow (default 5 px).
- Show or hide the event date and time via the widget gear menu. The choice is saved locally.
- Show or hide countdown captions independently. The gear fades after 10 seconds of inactivity and reappears on touch, pointer movement or keyboard interaction. It stays visible while the menu is open.
- Countdown and event status text are updated only when the displayed values change. Event deadlines are still checked once per second; active borders and titles are static.
- In iCUE widget settings, each event has its own section with an image selector, visibility switch, zoom (50–300%), horizontal and vertical positioning (-100–100% of the card). These sliders also work with the bundled artwork and compensate for the native rectangular media preview. Reset the sliders to 100%, 0%, 0% to restore the base crop; clear an imported image to restore the bundled artwork.
- **Countdown and alerts** contains the countdown font size (20–80 px, default 48 px) and optional static amber five-minute alerts for World Boss and Legion. Visible cards automatically fill the available layout.
- Tap to select, switch or clear. The choice is stored with its exact event deadline and expires automatically.
- Local artwork and settings links.

## Backup and restore

Close iCUE and run `python settings_backup.py backup` to export the current widget instance's native settings, imported images, browser preferences and bundled artwork into a timestamped `settings-backups/` folder. Restore with `python settings_backup.py restore "path/to/backup-folder"`. Restore checks the widget instance ID, saves the current settings first and replaces only the tracker-specific settings and browser data. Reopen iCUE afterward. Backup files and artwork remain local.

## Attribution

Original widget by [StreamSpell](https://marketplace.elgato.com/@streamspell?extension=widgets). The installed widget contains no license file. The repository stores customization code; generated widget files and artwork are excluded from Git.

Local artwork sources:
- Helltide (2560 × 1440, source 3840 × 2160): https://blizzard.gamespress.com/en/Diablo-IV-Season-4-Loot-Reborn (DIA DIV S04 Blood Maiden 01)
- World Boss (1600 × 900): https://blog.playstation.com/2023/03/15/how-blizzard-crafts-diablo-ivs-menacing-world-bosses-beta-details/ (Blizzard Ashava battle screenshot, W2)
- Legion (1920 × 1080): https://blizzard.gamespress.com/Diablo-IV-Season-of-the-Infernal-Hordes-Press-Kit (DIV S5 KeyArt 02, L8)
- Expansion (2560 × 1067, source 3840 × 1600): https://blizzard.gamespress.com/en/Diablo-IV-Lord-of-Hatred (Cinematic Mephisto Emerge)
- Alien Tech logo: user-provided artwork, saved locally as AlienTech3.png.
