"""Tries iv in a web page, in a real browser.

    tools/build_web.sh
    python3 tests/web/try_in_browser.py chrome target/web

The browser is `chrome`, `firefox`, `safari`, or `webkit` for the one of WebKitGTK on Linux, which has the engine of Safari. Each of them needs the
program that lets us press its keys: chromedriver, geckodriver, safaridriver or WebKitWebDriver. All of them speak WebDriver:
https://www.w3.org/TR/webdriver2/
"""

import base64
import functools
import http.server
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

PORT = 9517
CHROME = ["--headless=new", "--no-sandbox", "--window-size=1200,900"]
DRIVERS = {
    "chrome": ([os.environ.get("CHROMEDRIVER", "chromedriver"), f"--port={PORT}"],
               {"browserName": "chrome", "goog:chromeOptions": {"args": CHROME, **({"binary": os.environ["CHROME"]} if "CHROME" in os.environ else {})}}),
    "firefox": (["geckodriver", f"--port={PORT}"], {"browserName": "firefox", "moz:firefoxOptions": {"args": ["-headless"]}}),
    "safari": (["safaridriver", "-p", str(PORT)], {"browserName": "safari"}),
    "webkit": (["WebKitWebDriver", f"--port={PORT}"], {"webkitgtk:browserOptions": {
        "binary": "/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser", "args": ["--automation"]}}),
}
# What WebDriver calls keys that are no letters.
ESCAPE, ENTER, CONTROL, ALT = "\ue00c", "\ue007", "\ue009", "\ue00a"
SECONDS = 20


class Browser:
    def __init__(self, name):
        program, wanted = DRIVERS[name]
        self.driver = subprocess.Popen(program, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.session = ""
        for attempt in range(50):
            try:
                self.session = "/session/" + self.ask("POST", "/session", {"capabilities": {"alwaysMatch": wanted}})["sessionId"]
                return
            except (ConnectionError, urllib.error.URLError) as problem:
                # The driver needs a moment before it listens. If it has answered, waiting doesn't help.
                if isinstance(problem, urllib.error.HTTPError) or attempt == 49:
                    self.driver.kill()
                    raise
                time.sleep(0.2)

    def ask(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{PORT}{self.session}{path}", data, {"Content-Type": "application/json"}, method=method)
        try:
            return json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=60))["value"]
        except urllib.error.HTTPError as problem:
            print(problem.read().decode()[:2000], file=sys.stderr)
            raise

    def run(self, script):
        return self.ask("POST", "/execute/sync", {"script": script, "args": []})

    def press(self, *keys):
        """Presses keys after each other. A pair such as (CONTROL, "p") is held together."""
        actions = []
        for key in keys:
            together = key if isinstance(key, tuple) else (key,)
            actions += [{"type": "keyDown", "value": part} for part in together]
            actions += [{"type": "keyUp", "value": part} for part in reversed(together)]
        self.ask("POST", "/actions", {"actions": [{"type": "key", "id": "keyboard", "actions": actions}]})

    def mouse(self, *actions):
        """Each action is ("move", x, y), ("down",) or ("up",)."""
        steps = []
        for kind, *place in actions:
            if kind == "move":
                steps.append({"type": "pointerMove", "x": round(place[0]), "y": round(place[1]), "duration": 20})
            else:
                steps.append({"type": "pointerDown" if kind == "down" else "pointerUp", "button": 0})
        self.ask("POST", "/actions", {"actions": [{"type": "pointer", "id": "mouse", "parameters": {"pointerType": "mouse"}, "actions": steps}]})

    def wait_for(self, what, script):
        end = time.time() + SECONDS
        while time.time() < end:
            if self.run(script):
                return
            time.sleep(0.05)
        state, problem, button = self.run("const { state, problem } = document.body.dataset; return [state, problem, document.querySelector('#try').textContent]")
        raise AssertionError(f"Waited {SECONDS} s for {what}. The page is {state!r}, its last error is {problem!r}, and its button says {button!r}.\n"
                             f"{self.times()}\niv shows:\n{self.text()}")

    def times(self):
        """When the page has done what, in milliseconds since it was opened."""
        return self.run("return [...performance.getEntriesByType('mark'), { name: 'now', startTime: performance.now() }]"
                        ".map(mark => `${Math.round(mark.startTime)} ${mark.name}`).join('\\n')")

    def wait_for_text(self, text):
        self.wait_for(repr(text), f"return window.iv?.text?.()?.includes({json.dumps(text)})")

    def text(self):
        return self.run("return window.iv?.text?.()")

    def close(self):
        try:
            self.ask("DELETE", "")
        finally:
            self.driver.terminate()


def try_everything(browser, address):
    browser.ask("POST", "/url", {"url": address})
    assert not browser.run("return performance.getEntriesByType('resource').some(file => file.name.includes('.wasm'))"), "iv is loaded too early"
    browser.wait_for("the button", "return document.body.dataset.state === 'ready'")
    browser.run("document.querySelector('#try').click()")
    browser.wait_for("iv", "return document.body.dataset.state !== 'ready'")
    browser.wait_for_text("createServer")
    step("It opens when somebody presses the button, and not before.")
    print(browser.times(), flush=True)

    browser.press(*"ggOlet a = {b: @1}", ESCAPE)
    browser.wait_for_text("let a = {b: @1}")
    step("Typing works.")

    place = browser.run("const p = document.querySelector('canvas').getBoundingClientRect(); return [p.left, p.top, p.width, p.height]")
    cell = lambda column, row: ("move", place[0] + (column + 0.5) * place[2] / 84, place[1] + (row + 0.5) * place[3] / 25)
    browser.mouse(cell(8, 0), ("down",), cell(12, 0), ("up",))
    browser.wait_for_text("VISUAL")
    browser.press("d")
    browser.wait_for_text("let b: @1}")
    step("The mouse selects.")

    browser.press((CONTROL, "p"), *"blood")
    browser.wait_for_text("1 of 7")
    browser.press(ENTER)
    browser.wait_for_text("namespace hello")
    step("Ctrl-P finds a file.")

    # On a Mac, Cmd-W closes the tab, so Ctrl-W is free.
    is_mac = browser.run("return navigator.platform.startsWith('Mac')")
    browser.press(*":vsplit", ENTER, (CONTROL if is_mac else ALT, "w"), "q")
    browser.wait_for("one window", "return !window.iv.text().split('\\n')[5].includes('│')")
    step("Ctrl-W closes a window of iv, and Alt-W does where Ctrl-W would close the tab.")

    browser.run("window.iv.setTheme('no-such-theme')")
    browser.wait_for_text("The option theme has to be")
    browser.run("window.iv.setTheme('nord')")
    step("The page can set the theme.")

    browser.press(*"ggPixx", ESCAPE)
    for round in range(20):
        browser.press(*"ohello", ESCAPE, "u")
    browser.press(*":qa!", ENTER)
    browser.wait_for("the end", "return document.body.dataset.state === 'closed'")
    assert browser.run("return document.querySelector('#iv').textContent") == "iv is not loaded yet.", "The picture isn't back"
    step("After :q, the page is as before.")


def step(text):
    print("ok  ", text, flush=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def main():
    name, folder = sys.argv[1:]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = Browser(name)
    try:
        about = browser.run("return navigator.userAgent")
        print(about, flush=True)
        try_everything(browser, f"http://127.0.0.1:{server.server_port}/")
    finally:
        picture = os.environ.get("PICTURE")
        if picture:
            with open(picture, "wb") as file:
                file.write(base64.b64decode(browser.ask("GET", "/screenshot")))
        browser.close()


if __name__ == "__main__":
    main()
