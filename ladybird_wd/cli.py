"""CLI for ladybird-webdriver-tools."""
import argparse
import json
import os
import sys
import time

from .client import LadybirdWebDriver, WebDriverError

DEFAULT_DRIVER = "/Applications/Ladybird.app/Contents/MacOS/ladybird-driver"


def _driver_path():
    env = os.environ.get("LADYBIRD_DRIVER")
    if env and os.path.exists(env):
        return env
    if os.path.exists(DEFAULT_DRIVER):
        return DEFAULT_DRIVER
    # PATH lookup
    for p in os.environ.get("PATH", "").split(os.pathsep):
        cand = os.path.join(p, "ladybird-driver")
        if os.path.exists(cand):
            return cand
    return "ladybird-driver"


def cmd_info(args):
    drv = LadybirdWebDriver(binary=_driver_path())
    drv.start()
    try:
        print(json.dumps(drv.status(), indent=2))
    finally:
        drv.stop()


def cmd_open(args):
    drv = LadybirdWebDriver(binary=_driver_path())
    drv.start()
    try:
        drv.new_session()
        drv.navigate(args.url)
        time.sleep(args.wait)
        print(f"Title: {drv.title()}")
        print(f"URL:   {drv.current_url()}")
    finally:
        drv.stop()


def cmd_screenshot(args):
    drv = LadybirdWebDriver(binary=_driver_path())
    drv.start()
    try:
        drv.new_session()
        drv.navigate(args.url)
        time.sleep(args.wait)
        drv.screenshot(args.output)
        print(f"Saved screenshot to {args.output}")
    finally:
        drv.stop()


def cmd_check(args):
    urls = []
    with open(args.file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                urls.append(line)
    drv = LadybirdWebDriver(binary=_driver_path())
    drv.start()
    results = []
    try:
        for url in urls:
            r = {"url": url, "ok": False, "title": "", "error": ""}
            try:
                drv.new_session()
                t0 = time.time()
                drv.navigate(url)
                time.sleep(args.wait)
                r["title"] = drv.title()
                r["elapsed"] = round(time.time() - t0, 2)
                r["ok"] = True
            except Exception as e:
                r["error"] = str(e)
            finally:
                try:
                    drv.stop_session() if hasattr(drv, "stop_session") else None
                except Exception:
                    pass
            # reset session
            drv.session_id = None
            results.append(r)
            print(f"{'OK ' if r['ok'] else 'ERR'} {url} :: {r.get('title') or r.get('error')}")
    finally:
        drv.stop()

    if args.json:
        with open(args.json, "w") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Wrote {args.json}")
    if args.csv:
        import csv
        with open(args.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["url", "ok", "title", "elapsed", "error"])
            w.writeheader()
            for r in results:
                w.writerow({k: r.get(k, "") for k in ["url", "ok", "title", "elapsed", "error"]})
        print(f"Wrote {args.csv}")

    failed = sum(1 for r in results if not r["ok"])
    print(f"\n{len(results) - failed}/{len(results)} succeeded")
    sys.exit(1 if failed else 0)


# add session close helper
def _close_session(self):
    if self.session_id:
        try:
            self._request("DELETE", f"/session/{self.session_id}")
        except Exception:
            pass
        self.session_id = None


LadybirdWebDriver.stop_session = _close_session


def main():
    p = argparse.ArgumentParser(prog="ladybird-wd", description="Automate Ladybird via WebDriver")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("info", help="Show driver status").set_defaults(func=cmd_info)

    po = sub.add_parser("open", help="Open a URL and print title")
    po.add_argument("url")
    po.add_argument("--wait", type=float, default=2.0)
    po.set_defaults(func=cmd_open)

    ps = sub.add_parser("screenshot", help="Screenshot a URL")
    ps.add_argument("url")
    ps.add_argument("-o", "--output", default="screenshot.png")
    ps.add_argument("--wait", type=float, default=2.0)
    ps.set_defaults(func=cmd_screenshot)

    pc = sub.add_parser("check", help="Check a list of URLs (site compatibility)")
    pc.add_argument("file", help="File with one URL per line")
    pc.add_argument("--wait", type=float, default=3.0)
    pc.add_argument("--json", help="Write JSON report")
    pc.add_argument("--csv", help="Write CSV report")
    pc.set_defaults(func=cmd_check)

    args = p.parse_args()
    try:
        args.func(args)
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
