# Marcianitos Space Shooter — Official website

A bilingual, responsive arcade-style website for the Android game. Static HTML and CSS; no external runtime dependencies.

- `index.html`: English landing page
- `es.html`: Spanish landing page
- `privacy.html`: bilingual privacy policy
- `support.html`: bilingual support
- `assets/`: original game artwork
- `css/site.css`: shared theme

GitHub Pages: deploy from `main`, root folder. Privacy URL: https://miguele.github.io/marcianitos-web/privacy.html

Local preview: `python3 -m http.server 8000`, then open http://localhost:8000.

Design and maintenance guidance: see [AGENTS.md](AGENTS.md) and project-local skills. No tracking scripts or paid resources. Review public claims and privacy before each release.

## Browser regression tests (Playwright)

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
```

The suite serves the checked-out website locally and checks all 9 language variants, language retention in privacy/support, mobile and desktop alignment at four widths, loading of real assets and gallery interactions. Optional: set `PW_CHROMIUM_EXECUTABLE` to an existing Chromium binary. GitHub Actions uses a standard Ubuntu runner in this public repository; no cloud credentials or paid services are required.

To verify the deployed website, set `PW_BASE_URL=https://miguele.github.io/marcianitos-web/` and optionally `PW_SCREENSHOT_DIR=browser-evidence`. The public CI checks the deployed version separately and saves full-page browser screenshots at desktop/mobile widths. The browser's automatic translation is disabled for these explicitly localized pages.

## Localized promotional captures

The private game's isolated branch [web-localized-captures](https://github.com/miguele/marcianitos/tree/web-localized-captures) contains a generation workflow. Its first run [52722172528](https://github.com/miguele/marcianitos/actions/runs/52722172528) failed before any runner steps started; no logs were available. Do not retry until private Actions availability is confirmed. No new captures were produced by that run.

Alternatively, from the website checkout, run `python tools/refresh-screenshots.py ../marcianitos` with a clean game checkout and JDK 17. This uses the existing in-engine ScreenshotTour, validates dimensions and rejects duplicate menu images across locales, generates a source/hash manifest, and activates the localized templates only after all requested captures finish. Review each image visually and then commit the website changes. No private source is transferred. On Linux, xvfb-run is used; Windows and macOS use the graphical session.
