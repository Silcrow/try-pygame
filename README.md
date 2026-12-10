# try-pygame

A small 2D Pygame demo game playable on **Desktop (macOS/Windows/Linux)** and **Web & Mobile Browsers (Pygbag / WebAssembly)**.

## Controls
- **Desktop**: Arrow keys / `WASD`, or click-and-hold Left Mouse Button to move toward the cursor.
- **Mobile / Touch**: Touch and drag anywhere on the screen.
- **Game Over**: Press `R`, `Space`, `Enter`, or tap/click to restart.

---

## How to Run

### Prerequisites
- **Python 3.10 – 3.12** (Python 3.12 is recommended for best compatibility with `pygame` and `pygbag`).

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/Silcrow/try-pygame.git
cd try-pygame

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows (Command Prompt / PowerShell)

# Install pygame and pygbag
pip install -r requirements.txt
```

### 2. Run on Desktop

```bash
python main.py
```

### 3. Run in a Web Browser (Pygbag / WebAssembly)

**Option A — Live local dev server (fastest):**
```bash
pygbag .
```
Then open `http://localhost:8000` in your browser and click the canvas to start.

**Option B — Build static web files and preview locally:**
```bash
pygbag --build .
python -m http.server 9000 --directory build/web
```
Then open `http://localhost:9000` in your browser.

> **Why port `9000` instead of `8080`?** Pygbag rewrites any `http://localhost:8*` URL to look for its own dev proxy at `http://localhost:8000/cdn/`. When serving `build/web/` with a plain static HTTP server, use any port that does **not** start with `8`.

> **macOS SSL troubleshooting (`SSL: CERTIFICATE_VERIFY_FAILED`):** If `pygbag` gets stuck retrying template downloads on macOS (common with python.org installers), run your Python folder's `Install Certificates.command`, or pass `certifi`:
> ```bash
> pip install certifi
> SSL_CERT_FILE="$(python -m certifi)" pygbag --build .
> ```

### 4. Deploy to the Web (Playable on Android, iOS & Desktop)

- **GitHub Pages (automatic):** This repo includes `.github/workflows/deploy-pages.yml`. Go to **Settings → Pages → Source** and select **GitHub Actions**. Every push to `main` automatically runs tests, builds `build/web/` with Pygbag, and publishes the playable game to GitHub Pages.
- **itch.io:** Run `pygbag --build .`, zip the contents of `build/web/` (with `index.html` at the root of the zip), and upload it as an HTML5 game.

### 5. Run Tests

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m unittest discover -s tests -v
```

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
