import os
import re
import time
import subprocess
import webbrowser

# ============================================================
# 44th Seed Bot
# Checks exact SquadBrowser pages, selects the best server below
# the target player count, opens it in the default browser, and
# uses TAB + ENTER to activate Connect.
# ============================================================

DEFAULT_PLAYER_LIMIT = 44
CHECK_INTERVAL_SECONDS = 60

CLOSE_SQUAD_WHEN_DONE = True
AUTO_CONNECT = True

# Join method:
# "tab" = opens default browser, presses TAB several times, then ENTER.
# This avoids SquadBrowser verification issues.
CONNECT_METHOD = "tab"

# Number of Tab presses before Enter.
# If it does not land on Connect for someone, change this number.
TAB_PRESSES = 11

# Seconds to wait after opening the server page before pressing Tab/Enter.
PAGE_LOAD_SECONDS = 7

# Hidden browser used only to read SquadBrowser player counts.
# The bot auto-detects Brave, Chrome, then Edge.
HEADLESS_FOR_CHECKS = True

ALL_SERVERS = [
    {
        "number": 1,
        "name": "44th Royal Anglian #1",
        "url": "https://squadbrowser.app/servers/LICENSED-1009242",
    },
    {
        "number": 2,
        "name": "44th Royal Anglian #2",
        "url": "https://squadbrowser.app/servers/LICENSED-1008895",
    },
    {
        "number": 3,
        "name": "44th Royal Anglian #3",
        "url": "https://squadbrowser.app/servers/LICENSED-1009244",
    },
    {
        "number": 4,
        "name": "44th Royal Anglian #4",
        "url": "https://squadbrowser.app/servers/LICENSED-1009245",
    },
]

SQUAD_PROCESS_NAMES = [
    "SquadGame.exe",
    "SquadGame_BE.exe",
    "Squad.exe",
]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def ask_settings():
    clear_screen()
    print("=" * 44)
    print("          44th Seed Bot")
    print("=" * 44)
    print()

    print("Which servers do you want to seed?")
    print("Examples:")
    print("  1,2,3,4")
    print("  2,3,4")
    print("  3")
    print()

    raw_servers = input("Servers to seed [1,2,3,4]: ").strip()

    if not raw_servers:
        selected_numbers = [1, 2, 3, 4]
    else:
        selected_numbers = []

        for part in raw_servers.replace(" ", "").split(","):
            if not part:
                continue

            try:
                number = int(part)
            except ValueError:
                continue

            if number in [1, 2, 3, 4] and number not in selected_numbers:
                selected_numbers.append(number)

        if not selected_numbers:
            print()
            print("No valid servers entered. Using 1,2,3,4.")
            selected_numbers = [1, 2, 3, 4]

    print()
    raw_limit = input(f"Which player count should it switch at? [{DEFAULT_PLAYER_LIMIT}]: ").strip()

    if not raw_limit:
        player_limit = DEFAULT_PLAYER_LIMIT
    else:
        try:
            player_limit = int(raw_limit)
        except ValueError:
            print()
            print(f"Invalid number. Using {DEFAULT_PLAYER_LIMIT}.")
            player_limit = DEFAULT_PLAYER_LIMIT

    selected_servers = [
        server for server in ALL_SERVERS
        if server["number"] in selected_numbers
    ]

    return selected_servers, player_limit


def find_existing_path(paths):
    for path in paths:
        expanded = os.path.expandvars(path)
        if expanded and os.path.exists(expanded):
            return expanded
    return None


def find_browser():
    """
    Returns:
    (browser_type, executable_path)

    browser_type can be:
    brave, chrome, edge
    """
    brave_paths = [
        r"%PROGRAMFILES%\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"%PROGRAMFILES(X86)%\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe",
    ]

    chrome_paths = [
        r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe",
        r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe",
        r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe",
    ]

    edge_paths = [
        r"%PROGRAMFILES(X86)%\Microsoft\Edge\Application\msedge.exe",
        r"%PROGRAMFILES%\Microsoft\Edge\Application\msedge.exe",
        r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe",
    ]

    brave = find_existing_path(brave_paths)
    if brave:
        return "brave", brave

    chrome = find_existing_path(chrome_paths)
    if chrome:
        return "chrome", chrome

    edge = find_existing_path(edge_paths)
    if edge:
        return "edge", edge

    return None, None


def copy_to_clipboard(text):
    try:
        subprocess.run("clip", input=text, text=True, shell=True, check=False)
    except Exception:
        pass


def close_squad():
    if not CLOSE_SQUAD_WHEN_DONE:
        print("Close Squad is disabled.")
        return

    for process_name in SQUAD_PROCESS_NAMES:
        subprocess.run(
            ["taskkill", "/IM", process_name, "/T", "/F"],
            capture_output=True,
            text=True,
            check=False,
        )

    print("Squad close command sent.")


def build_driver(headless=True):
    """
    Builds a Selenium driver using Brave, Chrome, or Edge depending on
    what is installed on the user's PC.
    """
    from selenium import webdriver

    browser_type, browser_path = find_browser()

    if not browser_type:
        raise RuntimeError("No supported browser found. Install Brave, Chrome, or Edge.")

    if browser_type in ("brave", "chrome"):
        from selenium.webdriver.chrome.options import Options as ChromeOptions
        from selenium.webdriver.chrome.service import Service as ChromeService
        from webdriver_manager.chrome import ChromeDriverManager

        options = ChromeOptions()

        if browser_path:
            options.binary_location = browser_path

        if headless:
            options.add_argument("--headless=new")

        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1400,1000")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-notifications")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--disable-popup-blocking")
        options.add_experimental_option("excludeSwitches", ["enable-logging"])

        service = ChromeService(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    if browser_type == "edge":
        from selenium.webdriver.edge.options import Options as EdgeOptions
        from selenium.webdriver.edge.service import Service as EdgeService
        from webdriver_manager.microsoft import EdgeChromiumDriverManager

        options = EdgeOptions()

        if browser_path:
            options.binary_location = browser_path

        if headless:
            options.add_argument("--headless=new")

        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1400,1000")
        options.add_argument("--log-level=3")
        options.add_argument("--disable-notifications")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--disable-popup-blocking")

        service = EdgeService(EdgeChromiumDriverManager().install())
        return webdriver.Edge(service=service, options=options)

    raise RuntimeError("Unsupported browser type.")


def get_body_text(driver):
    try:
        return driver.find_element("tag name", "body").text
    except Exception:
        return ""


def wait_for_rendered_text(driver, timeout=25):
    end = time.time() + timeout
    last_text = ""

    while time.time() < end:
        text = get_body_text(driver)

        if text:
            last_text = text

        # Supports:
        # 34/98
        # 99(+9) / 98
        if re.search(r"\b\d{1,3}(?:\s*\(\+\d{1,3}\))?\s*/\s*\d{1,3}\b", text):
            return text

        time.sleep(0.5)

    return last_text


def parse_player_count(text):
    matches = []

    # Supports:
    # 35/98
    # 35 / 98
    # 99(+9) / 98
    pattern = r"\b(\d{1,3})(?:\s*\(\+\d{1,3}\))?\s*/\s*(\d{1,3})\b"

    for match in re.finditer(pattern, text):
        players = int(match.group(1))
        max_players = int(match.group(2))

        if 0 <= players <= 150 and 50 <= max_players <= 150:
            matches.append((players, max_players, match.start()))

    if not matches:
        return None, None

    preferred = [item for item in matches if 80 <= item[1] <= 120]

    if preferred:
        players, max_players, _ = preferred[0]
        return players, max_players

    players, max_players, _ = matches[0]
    return players, max_players


def parse_map_time(text):
    match = re.search(
        r"\bTIME\s*\|\s*([0-9]{1,2}h[0-9]{2})\b",
        text,
        flags=re.IGNORECASE,
    )

    if match:
        return match.group(1)

    match = re.search(r"\b([0-9]{1,2}h[0-9]{2})\b", text)

    if match:
        return match.group(1)

    return None


def fetch_server_count(driver, server):
    driver.get(server["url"])

    text = wait_for_rendered_text(driver, timeout=25)
    players, max_players = parse_player_count(text)
    map_time = parse_map_time(text)

    return {
        "number": server["number"],
        "name": server["name"],
        "url": server["url"],
        "players": players,
        "max_players": max_players,
        "map_time": map_time,
    }


def get_all_servers(driver, selected_servers):
    results = []

    for server in selected_servers:
        try:
            results.append(fetch_server_count(driver, server))
        except Exception as error:
            results.append(
                {
                    "number": server["number"],
                    "name": server["name"],
                    "url": server["url"],
                    "players": None,
                    "max_players": None,
                    "map_time": None,
                    "error": str(error),
                }
            )

    return results


def get_candidates_below_limit(servers, player_limit):
    candidates = [
        server
        for server in servers
        if server["players"] is not None and server["players"] < player_limit
    ]

    candidates.sort(key=lambda server: (server["players"], -server["number"]), reverse=True)
    return candidates


def choose_best_below_limit(servers, player_limit):
    candidates = get_candidates_below_limit(servers, player_limit)
    if not candidates:
        return None
    return candidates[0]


def choose_next_after_current(servers, current_number, player_limit):
    candidates = [
        server
        for server in get_candidates_below_limit(servers, player_limit)
        if server["number"] != current_number
    ]

    if not candidates:
        return None

    return candidates[0]


def print_header(selected_servers, player_limit):
    clear_screen()
    server_numbers = ",".join(str(server["number"]) for server in selected_servers)

    print("=" * 44)
    print("          44th Seed Bot")
    print("=" * 44)
    print(f"Servers: {server_numbers}")
    print(f"Switch:  {player_limit} players")
    print(f"Check:   every {CHECK_INTERVAL_SECONDS} seconds")
    print()


def format_server_line(server):
    if server["players"] is None:
        return f"Server {server['number']}: --/-- | time --"

    time_text = server.get("map_time") or "--"
    return f"Server {server['number']}: {server['players']}/{server['max_players']} | time {time_text}"


def print_status(servers):
    print("Server status")
    print("-" * 44)

    for server in servers:
        print(format_server_line(server))

    print("-" * 44)


def print_target_info(current_target, next_target, player_limit):
    if current_target is None:
        return

    time_text = current_target.get("map_time") or "--"

    print()
    print(
        f"Current target: Server {current_target['number']} | "
        f"{current_target['players']}/{current_target['max_players']} | time {time_text}"
    )
    print(f"Switch when:    Server {current_target['number']} reaches {player_limit} players")

    if next_target:
        next_time = next_target.get("map_time") or "--"
        print(
            f"Next target:    Server {next_target['number']} | "
            f"{next_target['players']}/{next_target['max_players']} | time {next_time}"
        )
    else:
        print("Next target:    none below switch count right now")

    print()


def open_default_browser(url):
    webbrowser.open(url)


def tab_to_connect():
    import pyautogui

    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.2)
    pyautogui.press("esc")
    time.sleep(0.5)

    for _ in range(TAB_PRESSES):
        pyautogui.press("tab")
        time.sleep(0.12)

    pyautogui.press("enter")


def join_server(server, next_target, player_limit):
    print_target_info(server, next_target, player_limit)
    print("Action: opening server page")

    copy_to_clipboard(server["url"])
    open_default_browser(server["url"])

    if not AUTO_CONNECT:
        print("Click Connect manually.")
        print()
        return

    try:
        print("Waiting for page...")
        time.sleep(PAGE_LOAD_SECONDS)

        if CONNECT_METHOD == "tab":
            tab_to_connect()
            print("Connect command sent.")
            print("Approve the Steam popup if your browser asks.")
        else:
            print(f"Unknown CONNECT_METHOD: {CONNECT_METHOD}")
            print("Click Connect manually.")

        print()

    except Exception as error:
        print(f"Auto-connect failed: {error}")
        print("Click Connect manually this time.")
        print()


def main():
    selected_servers, player_limit = ask_settings()
    current_server_number = None

    driver = build_driver(headless=HEADLESS_FOR_CHECKS)

    try:
        while True:
            print_header(selected_servers, player_limit)

            servers = get_all_servers(driver, selected_servers)
            print_status(servers)

            best_server = choose_best_below_limit(servers, player_limit)

            if best_server is None:
                print()
                print(f"Selected servers are all at or above {player_limit}.")
                print("Closing Squad...")
                close_squad()
                return

            next_target = choose_next_after_current(servers, best_server["number"], player_limit)

            if current_server_number != best_server["number"]:
                join_server(best_server, next_target, player_limit)
                current_server_number = best_server["number"]
            else:
                print_target_info(best_server, next_target, player_limit)
                print("Action: still seeding current target")
                print()

            print(f"Next check in {CHECK_INTERVAL_SECONDS} seconds...")
            print()
            time.sleep(CHECK_INTERVAL_SECONDS)

    finally:
        try:
            driver.quit()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print("Stopped by user.")
    except Exception as error:
        print(f"ERROR: {error}")
        print()
        print("Fixes:")
        print("1. Install Brave, Chrome, or Edge.")
        print("2. Run run_seed.bat again so it installs the required packages.")
        print("3. If TAB + ENTER misses Connect, change TAB_PRESSES near the top.")
        input("Press Enter to close...")
