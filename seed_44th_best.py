import os
import re
import time
import subprocess
import webbrowser
from datetime import datetime

# ============================================================
# 44th Seed Bot
# Checks exact SquadBrowser pages, selects the best server below
# the target player count, opens it in the default browser, and
# clicks the green Connect button using screen detection.
# ============================================================

PLAYER_LIMIT = 44
CHECK_INTERVAL_SECONDS = 60

CLOSE_SQUAD_WHEN_DONE = True
AUTO_CLICK_CONNECT = True
HEADLESS_FOR_CHECKS = True

SERVERS = [
    {"number": 1, "name": "44th Royal Anglian #1", "url": "https://squadbrowser.app/servers/LICENSED-1009242"},
    {"number": 2, "name": "44th Royal Anglian #2", "url": "https://squadbrowser.app/servers/LICENSED-1008895"},
    {"number": 3, "name": "44th Royal Anglian #3", "url": "https://squadbrowser.app/servers/LICENSED-1009244"},
    {"number": 4, "name": "44th Royal Anglian #4", "url": "https://squadbrowser.app/servers/LICENSED-1009245"},
]

SQUAD_PROCESS_NAMES = ["SquadGame.exe", "SquadGame_BE.exe", "Squad.exe"]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def find_existing_path(paths):
    for path in paths:
        expanded = os.path.expandvars(path)
        if expanded and os.path.exists(expanded):
            return expanded
    return None


def find_browser():
    """Auto-detect Brave, Chrome, or Edge for the hidden Selenium checker."""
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
    """Build a Selenium driver using Brave, Chrome, or Edge depending on what is installed."""
    from selenium import webdriver

    browser_type, browser_path = find_browser()
    if not browser_type:
        raise RuntimeError("No supported browser found. Install Brave, Chrome, or Edge.")

    if browser_type in ("brave", "chrome"):
        from selenium.webdriver.chrome.options import Options as ChromeOptions
        from selenium.webdriver.chrome.service import Service as ChromeService
        from webdriver_manager.chrome import ChromeDriverManager

        options = ChromeOptions()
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

        # Supports 34/98 and 99(+9) / 98
        if re.search(r"\b\d{1,3}(?:\s*\(\+\d{1,3}\))?\s*/\s*\d{1,3}\b", text):
            return text

        time.sleep(0.5)

    return last_text


def parse_player_count(text):
    matches = []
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
    match = re.search(r"\bTIME\s*\|\s*([0-9]{1,2}h[0-9]{2})\b", text, flags=re.IGNORECASE)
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


def get_all_servers(driver):
    results = []
    for server in SERVERS:
        try:
            results.append(fetch_server_count(driver, server))
        except Exception as error:
            results.append({
                "number": server["number"],
                "name": server["name"],
                "url": server["url"],
                "players": None,
                "max_players": None,
                "map_time": None,
                "error": str(error),
            })
    return results


def choose_best_below_limit(servers):
    candidates = [
        server for server in servers
        if server["players"] is not None and server["players"] < PLAYER_LIMIT
    ]

    if not candidates:
        return None

    # Highest player count below target wins. Tie breaker: lower server number.
    candidates.sort(key=lambda server: (server["players"], -server["number"]), reverse=True)
    return candidates[0]


def print_header():
    clear_screen()
    print("=" * 42)
    print("        44th Seed Bot")
    print("=" * 42)
    print(f"Target: {PLAYER_LIMIT} players")
    print(f"Check: every {CHECK_INTERVAL_SECONDS} seconds")
    print()


def print_status(servers):
    print("Server status")
    print("-" * 42)
    for server in servers:
        if server["players"] is None:
            print(f"Server {server['number']}: --/-- | time --")
        else:
            time_text = server.get("map_time") or "--"
            print(f"Server {server['number']}: {server['players']}/{server['max_players']} | time {time_text}")
    print("-" * 42)


def print_selected(server):
    time_text = server.get("map_time") or "--"
    print()
    print(f"Selected: Server {server['number']} | {server['players']}/{server['max_players']} | time {time_text}")
    print("Action: open default browser and click Connect")
    print()


def click_connect_button():
    """Find the green SquadBrowser Connect button on screen and click it."""
    import pyautogui

    screenshot = pyautogui.screenshot()
    width, height = screenshot.size

    search_left = int(width * 0.40)
    search_top = int(height * 0.20)
    search_right = int(width * 0.98)
    search_bottom = int(height * 0.80)

    green_pixels = []
    step = 4

    for y in range(search_top, search_bottom, step):
        for x in range(search_left, search_right, step):
            r, g, b = screenshot.getpixel((x, y))[:3]
            if g > 135 and r < 90 and b < 130 and g > r * 1.7 and g > b * 1.3:
                green_pixels.append((x, y))

    if not green_pixels:
        raise RuntimeError("Could not find the green Connect button on screen.")

    xs = [pixel[0] for pixel in green_pixels]
    ys = [pixel[1] for pixel in green_pixels]

    click_x = int((min(xs) + max(xs)) / 2)
    click_y = int((min(ys) + max(ys)) / 2)

    pyautogui.moveTo(click_x, click_y, duration=0.25)
    pyautogui.click()


def join_server(server):
    print_selected(server)
    copy_to_clipboard(server["url"])
    webbrowser.open(server["url"])

    if not AUTO_CLICK_CONNECT:
        print("Click Connect manually.")
        print()
        return

    try:
        print("Waiting for page...")
        time.sleep(7)
        print("Clicking Connect...")
        click_connect_button()
        print("Connect click sent.")
        print("Approve the Steam popup if your browser asks.")
        print()
    except Exception as error:
        print(f"Connect click failed: {error}")
        print("Click Connect manually this time.")
        print()


def main():
    current_server_number = None
    driver = build_driver(headless=HEADLESS_FOR_CHECKS)

    try:
        while True:
            print_header()
            servers = get_all_servers(driver)
            print_status(servers)

            best_server = choose_best_below_limit(servers)
            if best_server is None:
                print()
                print(f"All 4 servers are at or above {PLAYER_LIMIT}.")
                print("Closing Squad...")
                close_squad()
                return

            if current_server_number != best_server["number"]:
                join_server(best_server)
                current_server_number = best_server["number"]
            else:
                time_text = best_server.get("map_time") or "--"
                print()
                print(f"Still seeding: Server {best_server['number']} | {best_server['players']}/{best_server['max_players']} | time {time_text}")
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
        print("3. If the Connect click misses, send a screenshot and your resolution.")
        input("Press Enter to close...")
