import customtkinter as ctk
from tkinter import filedialog
import threading
import subprocess
import os
import sys
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

# === CONFIGURATION ===
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
USER_DATA_DIR = r"C:\chrome_debug"
DEBUG_PORT = "9222"

# chromedriver.exe should sit next to FitGrab.exe (or this .py file)
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROME_DRIVER_PATH = os.path.join(BASE_DIR, "chromedriver.exe")

DEFAULT_DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads")

SELECTORS = [
    "//button[@class='link-button text-5xl gay-button']",
    "//button[contains(@class,'link-button') and contains(@class,'gay-button')]",
    "//button[contains(@class,'link-button')]",
    "//button[contains(@class,'gay-button')]",
    "//button[contains(text(),'DOWNLOAD')]",
    "//button[contains(@class,'text-5xl')]",
    "//button[contains(@class,'download')]",
    "//a[contains(text(),'DOWNLOAD')]",
    "//a[contains(@class,'download')]",
]

# Globals
driver = None
download_thread_running = False
check_items = []  # list of (link, name, have, BooleanVar)
queued_links = []


# === HELPERS ===
def set_status(text, color="white"):
    """Thread-safe status label update."""
    root.after(0, lambda: status_label.configure(text=text, text_color=color))


def get_part_name(link):
    if "#" in link:
        return link.split("#", 1)[1]
    return os.path.basename(link.split("?")[0])


def already_downloaded(name):
    folder = folder_entry.get().strip()
    if not folder or not os.path.isdir(folder):
        return False
    for _, _, files in os.walk(folder):
        if name in files:
            return True
    return False


def browse_folder():
    path = filedialog.askdirectory(initialdir=folder_entry.get() or DEFAULT_DOWNLOAD_DIR)
    if path:
        folder_entry.delete(0, "end")
        folder_entry.insert(0, os.path.normpath(path))
        refresh_have_status()


def clear_list():
    for w in list_frame.winfo_children():
        w.destroy()
    check_items.clear()


def populate_list(links):
    clear_list()
    missing = 0
    for i, link in enumerate(links, 1):
        name = get_part_name(link)
        have = already_downloaded(name)
        if not have:
            missing += 1
        var = ctk.BooleanVar(value=not have)
        cb = ctk.CTkCheckBox(
            list_frame,
            text=f"{i}. {name}" + ("  [already have]" if have else ""),
            variable=var,
            font=("Consolas", 11),
        )
        cb.pack(anchor="w", pady=2)
        check_items.append((link, name, have, var, cb, i))
    set_status(f"Found {len(links)} parts, {missing} missing.", "green")


def refresh_have_status():
    """Re-check the folder (e.g. after changing it) and re-tick missing parts."""
    if not check_items:
        return
    missing = 0
    for link, name, have, var, cb, i in list(check_items):
        now_have = already_downloaded(name)
        var.set(not now_have)
        cb.configure(text=f"{i}. {name}" + ("  [already have]" if now_have else ""))
        if not now_have:
            missing += 1
    set_status(f"{len(check_items)} parts, {missing} missing.", "green")


def set_all(value):
    for item in check_items:
        item[3].set(value)


def select_missing():
    refresh_have_status()


# === CHROME ===
def driver_alive():
    if driver is None:
        return False
    try:
        _ = driver.current_url
        return True
    except Exception:
        return False


def fetch_links_worker2(url):
    global driver
    try:
        if not driver_alive():
            subprocess.Popen([
                CHROME_PATH,
                f"--remote-debugging-port={DEBUG_PORT}",
                f"--user-data-dir={USER_DATA_DIR}",
            ])
            max_retries = 5
            for attempt in range(max_retries):
                try:
                    opts = Options()
                    opts.add_experimental_option("debuggerAddress", f"localhost:{DEBUG_PORT}")
                    driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=opts)
                    break
                except Exception as e:
                    print(f"[DEBUG] Waiting for Chrome... ({attempt + 1}/{max_retries}) {e}")
                    time.sleep(2)
            else:
                set_status("Failed to connect to Chrome. Is chromedriver.exe next to the app?", "red")
                return

        driver.get(url)
        time.sleep(3)

        links = []
        for el in driver.find_elements(By.TAG_NAME, "a"):
            href = el.get_attribute("href")
            if href and ".rar" in href.lower() and href not in links:
                links.append(href)

        root.after(0, lambda: populate_list(links))

    except Exception as e:
        set_status(f"Error: {e}", "red")
    finally:
        root.after(0, lambda: fetch_btn.configure(state="normal"))

def fetch_links_worker(url):
    global driver
    try:
        if not driver_alive():
            if not os.path.exists(CHROME_PATH):
                set_status("Chrome not found. Edit CHROME_PATH in the script.", "red")
                return

            subprocess.Popen([
                CHROME_PATH,
                f"--remote-debugging-port={DEBUG_PORT}",
                f"--user-data-dir={USER_DATA_DIR}",
            ])

            driver = None
            last_err = ""
            for attempt in range(5):
                # try your chromedriver.exe first, then Selenium's auto-downloaded one
                for svc in (Service(CHROME_DRIVER_PATH), Service()):
                    try:
                        opts = Options()
                        opts.add_experimental_option("debuggerAddress", f"localhost:{DEBUG_PORT}")
                        driver = webdriver.Chrome(service=svc, options=opts)
                        break
                    except Exception as e:
                        last_err = str(e).strip().splitlines()[0]
                        print(f"[DEBUG] Attempt {attempt + 1} failed: {e}")
                if driver:
                    break
                time.sleep(2)
            else:
                set_status(f"Connect failed: {last_err[:140]}", "red")
                return

        driver.get(url)
        time.sleep(3)

        links = []
        for el in driver.find_elements(By.TAG_NAME, "a"):
            href = el.get_attribute("href")
            if href and ".rar" in href.lower() and href not in links:
                links.append(href)

        root.after(0, lambda: populate_list(links))

    except Exception as e:
        set_status(f"Error: {e}", "red")
    finally:
        root.after(0, lambda: fetch_btn.configure(state="normal"))


def launch_chrome():
    url = url_entry.get().strip()
    if url and not url.lower().startswith(("http://", "https://")):
        url = "https://" + url
    if not url:
        set_status("Please enter a valid URL.", "red")
        return
    fetch_btn.configure(state="disabled")
    set_status("Fetching links...", "white")
    threading.Thread(target=fetch_links_worker, args=(url,), daemon=True).start()


def click_download_button():
    """Find and click the DOWNLOAD button. Returns True if clicked."""
    btn = None
    for s_idx, selector in enumerate(SELECTORS):
        try:
            btn = driver.find_element(By.XPATH, selector)
            print(f"[DEBUG] Found button with selector {s_idx + 1}: {selector}")
            break
        except Exception:
            continue
    if not btn:
        print(f"[ERROR] No download button. Title: {driver.title} | URL: {driver.current_url}")
        return False
    try:
        driver.execute_script("arguments[0].click();", btn)
    except Exception as e:
        print(f"[DEBUG] JS click failed: {e}")
        try:
            btn.click()
        except Exception as e2:
            print(f"[DEBUG] Regular click failed: {e2}")
            return False
    return True


def close_popups():
    """Close any extra tabs (ads) and return to the first tab. Returns True if any were closed."""
    handles = driver.window_handles
    if len(handles) <= 1:
        return False
    main = handles[0]
    for h in handles[1:]:
        try:
            driver.switch_to.window(h)
            driver.close()
        except Exception as e:
            print(f"[ERROR] Popup close failed: {e}")
    driver.switch_to.window(main)
    return True


# === DOWNLOAD ===
def start_download():
    global download_thread_running, queued_links
    if download_thread_running:
        set_status("Already downloading.", "orange")
        return
    if not driver_alive():
        set_status("Chrome not connected. Fetch links first.", "red")
        return
    # read checkboxes on the main thread
    queued_links = [(link, name) for link, name, have, var, cb, i in check_items if var.get()]
    if not queued_links:
        set_status("Nothing selected.", "red")
        return
    download_thread_running = True
    threading.Thread(target=download_worker, daemon=True).start()


def download_worker():
    global download_thread_running
    links = list(queued_links)
    total = len(links)
    try:
        for n, (link, name) in enumerate(links, 1):
            if not download_thread_running:
                set_status("Download canceled.", "orange")
                return
            try:
                print(f"[DEBUG] ({n}/{total}) {name}")
                set_status(f"Working on {n}/{total}: {name}", "blue")
                driver.get(link)
                time.sleep(3)

                if not click_download_button():
                    continue
                time.sleep(3)

                # ad popup -> close it and click again
                if close_popups():
                    time.sleep(1)
                    click_download_button()
                    time.sleep(3)
                    close_popups()

                set_status(f"Sent {n}/{total} to downloader", "blue")
            except Exception as e:
                print(f"Error processing link {n}: {e}")
                continue

        set_status("All selected parts sent ✅", "green")
    except Exception as e:
        print(f"Unexpected download error: {e}")
        set_status("Download stopped.", "orange")
    finally:
        download_thread_running = False


def terminate_app():
    global download_thread_running
    download_thread_running = False
    url_entry.delete(0, "end")
    clear_list()
    ctk.CTkLabel(list_frame, text="Links will appear here after fetching...").pack()
    set_status("Stopped and cleared.", "orange")
    try:
        if driver_alive():
            close_popups()
    except Exception:
        pass


# === GUI ===
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")
root = ctk.CTk()
root.title("FitGrab 2.0")
root.geometry("640x560")
root.resizable(True, True)
root.minsize(560, 420)

ctk.CTkLabel(root, text="Works only for FuckingFast link page of FitGirl.",
             font=("Segoe UI", 14)).pack(pady=(15, 5))

# URL row
top_row = ctk.CTkFrame(root, fg_color="transparent")
top_row.pack(pady=(5, 5), padx=20, fill="x")
url_entry = ctk.CTkEntry(top_row, width=450, height=30, placeholder_text="Enter link of the page...",
                         border_color="#3B82F6", border_width=1)
# url_entry.pack(side="left", padx=(0, 10))
url_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)
fetch_btn = ctk.CTkButton(top_row, text="Fetch Links", command=launch_chrome, width=150, height=30,
                          fg_color="#3B82F6", hover_color="#2563EB", text_color="white")
fetch_btn.pack(side="left")

# Folder row
folder_row = ctk.CTkFrame(root, fg_color="transparent")
folder_row.pack(pady=(0, 5), padx=20, fill="x")
folder_entry = ctk.CTkEntry(folder_row, width=450, height=30, placeholder_text="Download folder (to skip existing parts)",
                            border_color="#3B82F6", border_width=1)
folder_entry.pack(side="left", padx=(0, 10))
folder_entry.insert(0, DEFAULT_DOWNLOAD_DIR)
folder_entry.bind("<FocusOut>", lambda e: refresh_have_status())
ctk.CTkButton(folder_row, text="Browse", command=browse_folder, width=150, height=30,
              fg_color="#3B82F6", hover_color="#2563EB", text_color="white").pack(side="left")

# Checkbox list
list_frame = ctk.CTkScrollableFrame(root, height=200)
list_frame.pack(padx=20, pady=(5, 5), fill="both", expand=True)
ctk.CTkLabel(list_frame, text="Links will appear here after fetching...").pack()

# Selection buttons
sel_row = ctk.CTkFrame(root, fg_color="transparent")
sel_row.pack(padx=20, pady=(0, 5), fill="x")
ctk.CTkButton(sel_row, text="Select All", width=110, command=lambda: set_all(True)).pack(side="left", padx=(0, 10))
ctk.CTkButton(sel_row, text="Deselect All", width=110, command=lambda: set_all(False)).pack(side="left", padx=(0, 10))
ctk.CTkButton(sel_row, text="Only Missing", width=110, command=select_missing).pack(side="left")

# Status + action buttons
middle_row = ctk.CTkFrame(root, fg_color="transparent")
middle_row.pack(pady=5, padx=20, fill="x")
status_label = ctk.CTkLabel(middle_row, text="", font=("Segoe UI", 12), anchor="w", wraplength=260, justify="left")
status_label.pack(side="left", padx=(0, 10), fill="x", expand=True)
ctk.CTkButton(middle_row, text="Start Download", command=start_download, width=150, height=35,
              fg_color="#3B82F6", hover_color="#2563EB", text_color="white").pack(side="left", padx=10)
ctk.CTkButton(middle_row, text="Stop & Reset", command=terminate_app, width=150, height=35,
              fg_color="#3B82F6", hover_color="#2563EB", text_color="white").pack(side="left")

root.mainloop()
