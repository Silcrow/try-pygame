# try-pygame

A small 2D Pygame demo game playable on **Desktop (macOS/Windows/Linux)** and **Web & Mobile Browsers (Pygbag / WebAssembly)**.

## Controls
- **Desktop**: Arrow keys / `WASD`, or click-and-hold Left Mouse Button to move toward the cursor.
- **Mobile / Touch**: Touch and drag anywhere on the screen.
- **Game Over**: Press `R`, `Space`, `Enter`, or tap/click to restart.

---

## What Was Fixed

1. **`main.py` event loop & Pygbag (WebAssembly) compatibility**:
   - Fixed the indentation bug where `FINGERDOWN` and `MOUSEBUTTONDOWN` were outside `for event in pygame.event.get():` (which caused `NameError: name 'event' is not defined` on empty event frames and stuck/dropped pointer input).
   - Converted the game loop to `async def main()` with `await asyncio.sleep(0)` and `asyncio.run(main())` — required by **Pygbag** (without this, Pygbag refuses to run synchronous Pygame loops).
   - Moved `warnings.filterwarnings(...)` **before** `import pygame` so the `pkg_resources` deprecation warning is actually suppressed.
   - Switched `pygame.font.SysFont(None, ...)` to `pygame.font.Font(None, ...)` so the bundled default font works reliably in WebAssembly and mobile environments.
   - Added smooth touch/mouse drag movement (ignoring synthetic touch-mouse events to prevent double-speed movement) and a restartable Game Over state.
2. **`game_objects.py` & `settings.py`**:
   - Clamped `player.health` at `0` so health never goes negative.
   - Kept pellets from spawning directly under the top HUD bar, added a `max_attempts` guard in `Pellet.spawn()`, and removed noisy console `print()` calls.
3. **Clean Pygbag bundling (`pygbag.ini` & `requirements.txt`)**:
   - Added `pygbag.ini` so `pygbag` only bundles the game files (`main.py`, `game_objects.py`, `settings.py`) instead of packing `.venv/` or other repo files into the web archive.
   - Cleaned up `requirements.txt` to just `pygame` and `pygbag` (removing incompatible Buildozer/Cython pins) and removed the old 4.8 MB `log.txt` and broken `Dockerfile`.

> **Note on Buildozer (Android APK)**: In the original `log.txt`, Buildozer failed because `python-for-android`'s built-in `pygame` recipe is pinned to Pygame 2.1.0, which fails on Python 3.11+ (`fatal error: 'longintrepr.h' file not found`), and Homebrew removed `openssl@1.1` on newer macOS. For Pygame projects, deploying to the web with **Pygbag** is the fastest cross-platform path — it runs directly in Android, iOS, and desktop browsers with touch support and can be added to a phone's home screen.

---

## 1. Run Locally (Desktop)

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## 2. Run & Deploy on the Web with Pygbag

```bash
# Live local preview at http://localhost:8000
pygbag .

# Build static web files only (output in build/web/)
pygbag --build .
```

### Troubleshooting Tips
- **macOS SSL error (`SSL: CERTIFICATE_VERIFY_FAILED`)**: If `pygbag` gets stuck retrying template downloads on macOS (common with python.org installers), run your Python folder's `Install Certificates.command`, or run with `certifi`:
  ```bash
  pip install certifi
  SSL_CERT_FILE="$(python -m certifi)" pygbag --build .
  ```
- **Previewing `build/web/` with `python -m http.server`**: Use a port that does **not** start with `8` (for example `python -m http.server 9000 --directory build/web`). Pygbag rewrites `http://localhost:8*` to its own local proxy at `localhost:8000/cdn/`.
- **Publishing**:
  - **GitHub Pages (automatic)**: This repository includes `.github/workflows/deploy-pages.yml`. In your GitHub repo settings, go to **Settings → Pages → Source** and select **GitHub Actions**. Every push to `main` will run the test suite, build `build/web/` with Pygbag, and publish the playable web game automatically.
  - **itch.io**: Zip the contents of `build/web/` (with `index.html` at the root of the zip) and upload it as an HTML5 game.

---

## 3. Run Tests

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m unittest discover -s tests -v
```
