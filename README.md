# 44th Seed Bot
BETA VERSION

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
- **Does not close Squad for now** when all selected servers are above the switch count.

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

When the bot starts, it asks which servers you want to seed and what player count it should switch at.

Example:

```text
============================================
          44th Seed Bot
============================================

Which servers do you want to seed?
Examples:
  1,2,3,4
  2,3,4
  3

Servers to seed [1,2,3,4]: 1,2,3,4

Which player count should it switch at? [44]: 60
```

Press Enter to use the default values.

Default values:

```text
Servers to seed: 1,2,3,4
Switch count: 44
```

## Main screen example

After startup, the bot checks the selected servers and shows the current target.

Example:

```text
============================================
          44th Seed Bot
============================================
Servers: 1,2,3,4
Switch:  60 players
Check:   every 60 seconds

Server status
--------------------------------------------
Server 1: 100/98 | time 00h13
Server 2: 0/98   | time 00h00
Server 3: 27/98  | time 01h57
Server 4: 3/98   | time 01h41
--------------------------------------------

Current target: Server 3 | 27/98 | time 01h57
Switch when:    Server 3 reaches 60 players
Next target:    Server 4 | 3/98 | time 01h41

Action: still seeding current target

Next check in 60 seconds...
```

## How server switching works

The bot always picks the **highest player count below the switch count**.

Example with switch count `60`:

```text
Server 1: 100/98
Server 2: 0/98
Server 3: 27/98
Server 4: 3/98
```

The bot selects **Server 3**, because `27` is the highest player count below `60`.

When Server 3 reaches `60`, the bot checks again and moves to the next highest server still below `60`.

## Connect / TAB troubleshooting

The bot opens the SquadBrowser server page in your default browser and then uses **TAB + ENTER** to activate the Connect button.

If it opens the page but fails to connect, the TAB count may be wrong for your browser layout.

Open `seed_44th_best.py` and find:

```python
TAB_PRESSES = 11
```

Try changing it a few numbers up or down until it lands on the green **Connect** button correctly.

Good values to test:

```python
TAB_PRESSES = 8
TAB_PRESSES = 9
TAB_PRESSES = 10
TAB_PRESSES = 11
TAB_PRESSES = 12
```

Once it works once, keep that number.

## Configuration

Open `seed_44th_best.py` and edit:

```python
DEFAULT_PLAYER_LIMIT = 44
CHECK_INTERVAL_SECONDS = 60

CLOSE_SQUAD_WHEN_DONE = False

CONNECT_METHOD = "tab"
TAB_PRESSES = 11
PAGE_LOAD_SECONDS = 7
```

If the page is loading slowly, increase, also can decrease if page loads fast but not recommended:

```python
PAGE_LOAD_SECONDS = 10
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

For joining, it opens the selected page in the default browser and uses TAB + ENTER. This avoids the SquadBrowser verification issue caused by Selenium clicking the button directly.

The first time your browser opens Steam, you may need to approve the browser/Steam popup.

Feel free to improve it 
