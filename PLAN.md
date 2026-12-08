# Plan: ladybird-webdriver-tools

## Phase 1 (done)
- [x] Pure-Python W3C WebDriver client (no deps).
- [x] CLI: info, open, screenshot, check.
- [x] Site compatibility runner (JSON/CSV reports).
- [x] GitHub Action (composite).
- [x] Tests (2/2).
- [x] README.

## Phase 2
- [ ] Headless mode support (when Ladybird adds it).
- [ ] Parallel URL checking (thread pool).
- [ ] Console log capture, network timing.
- [ ] Playwright-adapter shim.

## Phase 3
- [ ] PyPI publish.
- [ ] Docker image with Ladybird + driver for CI.
- [ ] Performance benchmarks (Speedometer via WebDriver).

## Success metrics
- Used in 10+ CI pipelines; 300+ stars.