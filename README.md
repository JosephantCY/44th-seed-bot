# 44th Seed Bot

A small Windows helper for 44th Royal Anglian Squad server seeding.

The bot checks exact SquadBrowser pages, lets you choose which servers to seed, lets you choose the player count to switch at, opens the selected server in your default browser, and uses **TAB + ENTER** to activate the SquadBrowser **Connect** button.

## What it does

- Asks which 44th servers you want to seed.
- Asks what player count it should switch at.
- Reads player count and map time from SquadBrowser.
- Selects the highest player count below the switch count.
- Shows the current target and next target.
- Opens the selected server in your default browser.
- Uses TAB + ENTER to trigger Connect.
- Rechecks every 60 seconds.
- Moves to the next best server below the switch count.
- Closes Squad when the selected servers are all at or above the switch count.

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

## Startup questions

When the bot starts, it asks:

```text
Servers to seed [1,2,3,4]:
Which player count should it switch at? [44]:
```

Examples:

```text
Servers to seed [1,2,3,4]: 2,3,4
Which player count should it switch at? [44]: 44
```

Press Enter to use the default values.

## Configuration

Open `seed_44th_best.py` and edit:

```python
DEFAULT_PLAYER_LIMIT = 44
CHECK_INTERVAL_SECONDS = 60

CONNECT_METHOD = "tab"
TAB_PRESSES = 11
PAGE_LOAD_SECONDS = 7
```

If TAB + ENTER does not land on Connect, change:

```python
TAB_PRESSES = 11
```

Try 7, 8, 9, 10, 11, or 12 depending on browser and page layout.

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

For joining, it opens the selected page in the default browser and uses TAB + ENTER. This avoids the SquadBrowser verification issue caused by Selenium clicking the button directly.

The first time your browser opens Steam, you may need to approve the browser/Steam popup.
