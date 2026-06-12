# 44th Seed Bot

A small Windows helper for 44th Royal Anglian Squad server seeding.

The bot checks the exact SquadBrowser pages for servers #1 through #4, picks the highest-population server below the target player count, opens it in the user's default browser, and clicks the green **Connect** button.

## What it does

- Checks 44th Royal Anglian servers #1 to #4.
- Reads player count and map time from SquadBrowser.
- Selects the highest player count below the target.
- Opens the selected server in your default browser.
- Clicks the green **Connect** button using screen detection.
- Rechecks every 60 seconds.
- Moves to the next best server below the target.
- Closes Squad when all four servers are at or above the target.

## Requirements

- Windows
- Python 3
- Brave, Chrome, or Edge installed
- Squad installed through Steam

## Quick start

1. Download or clone this repository.
2. Double-click:

```bat
run_seed.bat
```

The batch file installs the Python requirements automatically.

## Configuration

Open `seed_44th_best.py` and edit:

```python
PLAYER_LIMIT = 44
CHECK_INTERVAL_SECONDS = 60
CLOSE_SQUAD_WHEN_DONE = True
AUTO_CLICK_CONNECT = True
```

## Server links

The script currently uses these SquadBrowser pages:

```python
https://squadbrowser.app/servers/LICENSED-1009242  # Server 1
https://squadbrowser.app/servers/LICENSED-1008895  # Server 2
https://squadbrowser.app/servers/LICENSED-1009244  # Server 3
https://squadbrowser.app/servers/LICENSED-1009245  # Server 4
```

## Notes

The bot uses Selenium only to read the SquadBrowser pages.

For joining, it opens the selected page in the default browser and clicks the green Connect button using screen detection. This avoids the verification issue caused by Selenium clicking the button directly.

The first time your browser opens Steam, you may need to approve the browser/Steam popup.
