"""Remove movies you already own from JellyNext's "Trending Movies" library.

JellyNext stores each suggested movie as a few flat files in one folder:
"<Title> (<Year>) [tmdbid-<ID>].nfo" plus poster/backdrop/logo/landscape images.
This script asks Radarr which movies are already downloaded (hasFile=true),
deletes the suggestion files with a matching TMDB ID and then asks Jellyfin
to refresh the library.
"""
import os
import re
import time
import traceback

import requests

JELLYFIN_URL = os.environ["JELLYFIN_URL"].rstrip("/")
JELLYFIN_API_KEY = os.environ["JELLYFIN_API_KEY"]
JELLYFIN_LIBRARY_ID = os.environ["JELLYFIN_LIBRARY_ID"]
RADARR_URL = os.environ["RADARR_URL"].rstrip("/")
RADARR_API_KEY = os.environ["RADARR_API_KEY"]
TRENDING_DIR = os.environ.get("TRENDING_DIR", "/trending")
POLL_SECONDS = int(os.environ.get("POLL_SECONDS", "7200"))
DRY_RUN = os.environ.get("DRY_RUN", "false").strip().lower() in ("1", "true", "yes")

TMDB_RE = re.compile(r"\[tmdbid-(\d+)\]")


def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def downloaded_tmdb_ids():
    # The key goes in a header, so it cannot end up in logged error URLs.
    resp = requests.get(
        f"{RADARR_URL}/api/v3/movie",
        headers={"X-Api-Key": RADARR_API_KEY},
        timeout=30,
    )
    resp.raise_for_status()
    return {m["tmdbId"] for m in resp.json() if m.get("hasFile")}


def refresh_jellyfin_library():
    resp = requests.post(
        f"{JELLYFIN_URL}/Items/{JELLYFIN_LIBRARY_ID}/Refresh",
        params={
            "Recursive": "true",
            "ImageRefreshMode": "Default",
            "MetadataRefreshMode": "Default",
            "ReplaceAllMetadata": "false",
        },
        headers={"Authorization": f'MediaBrowser Token="{JELLYFIN_API_KEY}"'},
        timeout=30,
    )
    resp.raise_for_status()


def run_once():
    if not os.path.isdir(TRENDING_DIR):
        log(f"WARNING: {TRENDING_DIR} not found - is the volume mounted correctly?")
        return
    owned = downloaded_tmdb_ids()
    removed_ids = set()
    removed_files = 0
    for name in os.listdir(TRENDING_DIR):
        match = TMDB_RE.search(name)
        if not match or int(match.group(1)) not in owned:
            continue
        if DRY_RUN:
            log(f"dry run, would delete: {name}")
            continue
        try:
            os.remove(os.path.join(TRENDING_DIR, name))
        except FileNotFoundError:
            continue
        except OSError as e:
            log(f"could not delete {name!r}: {e}")
            continue
        removed_files += 1
        removed_ids.add(int(match.group(1)))
    if removed_ids:
        log(f"removed {len(removed_ids)} owned movies ({removed_files} files), TMDB IDs: {sorted(removed_ids)}")
        refresh_jellyfin_library()
        log("Jellyfin library refresh requested")
    elif not DRY_RUN:
        log("nothing to remove")


if __name__ == "__main__":
    log(f"watching {TRENDING_DIR}, checking every {POLL_SECONDS}s" + (" (dry run)" if DRY_RUN else ""))
    while True:
        try:
            run_once()
        except Exception:
            log("error:\n" + traceback.format_exc())
        time.sleep(POLL_SECONDS)
