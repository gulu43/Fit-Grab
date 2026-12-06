## Want to improve this small project
Any help is appreciate so you think, can make some noteworthy changes reach out to me, i myself took source form some random yt channel.

# FitGrab

A small Windows GUI tool that automates grabbing the `.rar` part links from a FitGirl repack page (FuckingFast links) and sends each one to your downloader. It drives a real Chrome window with Selenium, clicks the DOWNLOAD button for every part you select, closes ad popups, and skips parts you already have.

- Lists every `.rar` part with a checkbox, so you pick exactly what to download
- Skips parts that already exist in your download folder (scans subfolders too)
- Works with **Free Download Manager (FDM)** via its browser extension, or with plain Chrome downloads
- Resizable window, runs fetching and downloading in background threads so the UI doesn't freeze

> **Windows only.** The paths and Chrome launch method are Windows-specific.

---

## Requirements

| Requirement | Notes |
|---|---|
| Windows 10 / 11 | |
| Python 3.10+ | Tick **Add Python to PATH** when installing |
| Google Chrome | Default path: `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| Python packages | `customtkinter`, `selenium` |
| ChromeDriver | **Optional.** Selenium downloads a matching one automatically if you're online |
| Free Download Manager | **Optional.** Only needed if you want downloads handled by FDM |

---

## Installation

1. Download `FitGrab.py` (and `requirements.txt`) into a folder, for example `C:\Tools\FitGrab`.
2. Open a terminal in that folder (click the address bar in File Explorer, type `cmd`, press Enter).
3. Install the packages:

```
pip install -r requirements.txt
```

If `pip` isn't recognized, use `python -m pip install -r requirements.txt`.

---

## ChromeDriver

You normally don't need to do anything.

- The script first looks for `chromedriver.exe` **next to `FitGrab.py`**.
- If it's missing, or its version doesn't match your Chrome, it falls back to Selenium's built-in manager, which downloads the right driver automatically (needs internet the first time; cached afterwards in `C:\Users\<you>\.cache\selenium`).

**Manual option (offline use):** check your Chrome version at `chrome://version`, download the matching ChromeDriver from the official Chrome for Testing page, and place `chromedriver.exe` next to `FitGrab.py`. The major version number must match Chrome's.

---

## Setup with FDM (recommended)

FDM catches downloads through its browser extension. FitGrab launches Chrome with its **own separate profile** (`C:\chrome_debug`), so that profile needs the extension installed once.

1. Install and run the **Free Download Manager** desktop app. In its settings, choose your download folder and enable direct download (so it doesn't ask each time).
2. Run FitGrab:
   ```
   python FitGrab.py
   ```
3. Paste any URL and click **Fetch Links**. A Chrome window opens. **This is the window that needs the extension.**
4. In that Chrome window, open the Chrome Web Store, search for **Free Download Manager** (or use the link in FDM's Settings → Browser integration), and click **Add to Chrome**.
5. Click the puzzle-piece icon and make sure the extension is enabled.
6. Test by downloading any small file in that window. It should open in FDM instead of Chrome's download bar.

The extension is saved in `C:\chrome_debug`, so this is a **one-time** step. You only repeat it if you delete that folder or change `USER_DATA_DIR`.

**Why a separate profile?** Chrome blocks remote debugging on your default profile, so Selenium needs a dedicated one.

## Setup without FDM

Skip the extension steps. Downloads go to Chrome's normal download folder for the FitGrab profile. To change where they land, open `chrome://settings/downloads` **in the FitGrab Chrome window** and set the location (and turn off "Ask where to save each file" to avoid prompts).

In the FitGrab window, point the **download folder** field at that same folder so skip-existing works.

---

## Usage

1. Close any other Chrome windows before the first fetch (avoids debug-port conflicts).
2. Run `python FitGrab.py`.
3. Paste the FitGirl page link, click **Fetch Links**.
4. Set the **download folder** (Browse). Parts already there are marked `[already have]` and left unticked.
5. Adjust checkboxes if you like: **Select All**, **Deselect All**, **Only Missing**.
6. Click **Start Download**. FitGrab opens each part page, clicks DOWNLOAD, closes ad popups, and clicks again if needed.
7. **Stop & Reset** cancels and clears the list.

The status line says "sent to downloader" because FitGrab only triggers the download; FDM (or Chrome) does the actual transfer.

---

## Configuration

Edit the constants at the top of `FitGrab.py`:

| Setting | Default | Purpose |
|---|---|---|
| `CHROME_PATH` | `C:\Program Files\Google\Chrome\Application\chrome.exe` | Change if Chrome is in `Program Files (x86)` or `AppData\Local` |
| `USER_DATA_DIR` | `C:\chrome_debug` | Dedicated Chrome profile (holds the FDM extension) |
| `DEBUG_PORT` | `9222` | Chrome remote-debugging port |
| `DEFAULT_DOWNLOAD_DIR` | `~/Downloads` | Initial value of the folder field |
| `SELECTORS` | several XPaths | Button selectors; edit if the site's markup changes |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Connect failed: ...` in red | Read the message. Usually a ChromeDriver/Chrome version mismatch; stay online so Selenium can auto-download, or replace `chromedriver.exe` |
| `Chrome not found` | Fix `CHROME_PATH` |
| Downloads go to Chrome instead of FDM | Extension isn't installed/enabled in the **FitGrab** Chrome window (see FDM setup) |
| Chrome won't open or can't attach | Close all Chrome windows and try again; make sure port 9222 isn't in use |
| No button found / nothing downloads | The site's HTML may have changed; run from a terminal and read the `[DEBUG]` output, then update `SELECTORS` |
| Skip-existing doesn't work | Make sure the folder field points at the folder FDM/Chrome actually saves to |
| `python` / `pip` not recognized | Reinstall Python with *Add to PATH*, or try `py` instead of `python` |

Run from a terminal (`python FitGrab.py`) to see detailed `[DEBUG]` and error output.

---

## Optional: build an .exe

Not required; the `.py` is easier to debug.

```
python -m PyInstaller --noconfirm --onefile --windowed --name FitGrab --collect-all customtkinter --collect-all selenium FitGrab.py
```

The exe appears in `dist\`. Put `chromedriver.exe` next to it if you want to use your own driver.

---

## Disclaimer

This tool only automates clicking buttons in a browser. Use it only for content you have the legal right to download. You are responsible for how you use it and for following the terms of the sites involved. Provided as-is, with no warranty.


