# ladybird-webdriver-tools

CLI and library for automating and testing websites on the [Ladybird](https://ladybird.org) browser via its built-in WebDriver.

## Install

```bash
pip install ladybird-webdriver-tools
# or from source
pip install -e .
```

Requires Ladybird's `ladybird-driver` binary. Set `LADYBIRD_DRIVER` env var or install Ladybird.app (macOS) / ladybird package (Linux).

## Commands

```bash
# Driver status
ladybird-wd info

# Open a URL
ladybird-wd open https://example.com --wait 2

# Screenshot
ladybird-wd screenshot https://example.com -o shot.png

# Site compatibility check
ladybird-wd check urls.txt --json report.json --csv report.csv
```

`urls.txt` — one URL per line, `#` comments allowed.

## Python API

```python
from ladybird_wd import LadybirdWebDriver

d = LadybirdWebDriver(binary="/Applications/Ladybird.app/Contents/MacOS/ladybird-driver")
d.start()
d.new_session()
d.navigate("https://example.com")
print(d.title())
d.screenshot("shot.png")
d.stop()
```

## GitHub Action

```yaml
- uses: ladybird-browser/ladybird-webdriver-tools@v0
  with:
    urls-file: urls.txt
    wait: "3"
    json-output: report.json
```

## Why

Ladybird is an independent browser engine; testing your site on it catches Chromium/Firefox-specific assumptions. WebDriver is officially supported by Ladybird.

## License

BSD-2-Clause.
