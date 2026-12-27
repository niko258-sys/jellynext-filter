# jellynext-filter

Small companion service for the Jellyfin plugin [JellyNext](https://github.com/luall0/jellynext).

JellyNext can show Trakt's trending movies as a Jellyfin library. That list also contains movies you already have. This service removes them: it asks Radarr which movies are already downloaded, deletes the matching suggestions from JellyNext's trending folder and refreshes the Jellyfin library.

This is an unofficial project, not affiliated with JellyNext, Jellyfin or Radarr.

## Setup

1. Copy `.env.example` to `.env` and fill in your URLs, API keys and library ID. The library ID is the `parentId` or `topParentId` in the address bar when you open the library in Jellyfin's web interface.
2. In `docker-compose.yml`, set the left side of the volume to your JellyNext `movies_trending` folder.
3. Start it with `docker compose up -d --build`.
4. Check `docker compose logs`. The example configuration has `DRY_RUN=true`, so it only logs what it would delete. If the list looks right, set `DRY_RUN=false` and run `docker compose up -d` again.

## Settings

| Variable | Default | Meaning |
|---|---|---|
| `JELLYFIN_URL` | required | Jellyfin address |
| `JELLYFIN_API_KEY` | required | Jellyfin API key |
| `JELLYFIN_LIBRARY_ID` | required | ID of the JellyNext movies library |
| `RADARR_URL` | required | Radarr address |
| `RADARR_API_KEY` | required | Radarr API key |
| `TRENDING_DIR` | `/trending` | Folder inside the container |
| `POLL_SECONDS` | `7200` | Seconds between checks |
| `DRY_RUN` | `false` | Only log, delete nothing |

## Notes

- Only files with `[tmdbid-<ID>]` in their name are ever deleted. Mount only the `movies_trending` folder, never your real movie library: its files may use the same naming.
- Movies only; TV shows are not handled.
- Developed against Jellyfin 12.2.

## License

[MIT](LICENSE)
