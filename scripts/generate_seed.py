"""
Generates realistic seed data for the QA Metrics Dashboard database.

Test case definitions are extracted from the real Playwright test suite at
https://github.com/anna-pearson/playwright-test-suite so the data is authentic,
not randomized gibberish.

Output: sql/02-seed.sql
"""

import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

OUT = Path(__file__).resolve().parent.parent / "sql" / "02-seed.sql"

# ── helpers ──────────────────────────────────────────────────────────────

def sql_str(s):
    """Escape a Python string for SQL single-quote literals."""
    if s is None:
        return "NULL"
    return "'" + s.replace("'", "''") + "'"

def sql_arr(items):
    """Format a Python list as a PostgreSQL array literal."""
    if not items:
        return "NULL"
    inner = ",".join(sql_str(i) for i in items)
    return "ARRAY[" + inner + "]"

def sql_ts(dt):
    return sql_str(dt.strftime("%Y-%m-%d %H:%M:%S"))

def sha(seed_str):
    return hashlib.sha1(seed_str.encode()).hexdigest() + hashlib.md5(seed_str.encode()).hexdigest()[:8]

# ── static data ──────────────────────────────────────────────────────────

BROWSERS = [
    (1, "api",      None,       None),
    (2, "chromium", "Chromium", None),
    (3, "firefox",  "Gecko",    None),
    (4, "webkit",   "WebKit",   None),
    (5, "mobile",   "WebKit",   "iPhone 14"),
]

SUITES = [
    (1, "api.spec.ts",                  "REST API CRUD and contract tests"),
    (2, "dj-player.spec.ts",            "E2E UI tests for the MixDeck DJ player"),
    (3, "security.spec.ts",             "Security and injection tests"),
    (4, "mobile.spec.ts",               "Mobile-responsive layout tests"),
    (5, "network-interception.spec.ts", "Network interception and graceful degradation"),
    (6, "sauce-demo.spec.ts",           "Third-party e-commerce site tests"),
]

# Test cases: (suite_id, title, describe_path, category, tags)
# Extracted from the real spec files in playwright-test-suite
TEST_CASES = [
    # ── api.spec.ts (suite 1) ─────────────────────────────────────────
    (1, "@smoke returns all 6 tracks", "GET /api/tracks", "API", ["@smoke"]),
    (1, "returns JSON content-type", "GET /api/tracks", "API", []),
    (1, "each track has all required fields", "GET /api/tracks", "API", []),
    (1, "tracks have correct data types", "GET /api/tracks", "API", []),
    (1, "tracks are returned in correct order", "GET /api/tracks", "API", []),
    (1, "?genre filters by exact genre match", "GET /api/tracks — filtering", "API", []),
    (1, "?genre=Deep House returns only Deep House tracks", "GET /api/tracks — filtering", "API", []),
    (1, "?genre with no matches returns empty array", "GET /api/tracks — filtering", "API", []),
    (1, "?search matches track title", "GET /api/tracks — filtering", "API", []),
    (1, "?search matches artist name", "GET /api/tracks — filtering", "API", []),
    (1, "?search matches genre", "GET /api/tracks — filtering", "API", []),
    (1, "?search is case-insensitive", "GET /api/tracks — filtering", "API", []),
    (1, "?search with no matches returns empty array", "GET /api/tracks — filtering", "API", []),
    (1, "?genre and ?search combine as AND filter", "GET /api/tracks — filtering", "API", []),
    (1, "?genre and ?search with conflicting filters returns empty", "GET /api/tracks — filtering", "API", []),
    (1, "returns the correct track for a valid ID", "GET /api/tracks/:id", "API", []),
    (1, "returns 404 for a nonexistent ID", "GET /api/tracks/:id", "API", []),
    (1, "returns 400 for a non-numeric ID", "GET /api/tracks/:id", "API", []),
    (1, "@smoke creates a new track and returns 201", "POST /api/tracks", "API", ["@smoke"]),
    (1, "created track appears in GET /api/tracks", "POST /api/tracks", "API", []),
    (1, "created track is retrievable by ID", "POST /api/tracks", "API", []),
    (1, "assigns a unique auto-incrementing ID", "POST /api/tracks", "API", []),
    (1, "returns 400 when title is missing", "POST /api/tracks", "API", []),
    (1, "returns 400 when artist is missing", "POST /api/tracks", "API", []),
    (1, "returns 400 when body is empty", "POST /api/tracks", "API", []),
    (1, "updates a track title and returns the updated track", "PUT /api/tracks/:id", "API", []),
    (1, "updates multiple fields at once", "PUT /api/tracks/:id", "API", []),
    (1, "updated track persists in GET /api/tracks", "PUT /api/tracks/:id", "API", []),
    (1, "updated track appears in filtered results", "PUT /api/tracks/:id", "API", []),
    (1, "returns 404 for nonexistent track", "PUT /api/tracks/:id", "API", []),
    (1, "returns 400 for non-numeric ID", "PUT /api/tracks/:id", "API", []),
    (1, "rejects empty string as title", "PUT /api/tracks/:id", "API", []),
    (1, "rejects empty string as artist", "PUT /api/tracks/:id", "API", []),
    (1, "does not change ID even if included in body", "PUT /api/tracks/:id", "API", []),
    (1, "deletes an existing track and returns 204", "DELETE /api/tracks/:id", "API", []),
    (1, "deleted track is removed from GET /api/tracks", "DELETE /api/tracks/:id", "API", []),
    (1, "deleted track returns 404 on GET", "DELETE /api/tracks/:id", "API", []),
    (1, "returns 404 when deleting nonexistent track", "DELETE /api/tracks/:id", "API", []),
    (1, "returns 400 for non-numeric ID", "DELETE /api/tracks/:id", "API", []),
    (1, "GET / returns HTML", "API — static assets", "API", []),
    (1, "GET /nonexistent returns 404", "API — static assets", "API", []),
    (1, "server handles concurrent requests", "API — static assets", "API", []),
    (1, "creating a track with only required fields leaves optional fields undefined", "POST /api/tracks — edge cases", "API", []),
    (1, "rejects empty string as title", "POST /api/tracks — edge cases", "API", []),
    (1, "rejects empty string as artist", "POST /api/tracks — edge cases", "API", []),
    (1, "reset returns 204", "POST /api/tracks/reset", "API", []),
    (1, "reset restores exactly 6 default tracks", "POST /api/tracks/reset", "API", []),
    (1, "reset resets the ID counter (next track gets ID 7)", "POST /api/tracks/reset", "API", []),
    (1, "deleted IDs are not reused by POST", "DELETE then re-check IDs", "API", []),
    (1, "search with special characters returns empty (no crash)", "Search edge cases", "API", []),
    (1, "search with single character matches", "Search edge cases", "API", []),
    (1, "search with URL-encoded spaces works", "Search edge cases", "API", []),
    (1, "@smoke create → read → update → delete a track", "Full CRUD lifecycle", "API", ["@smoke"]),
    (1, "HEAD /api/tracks returns headers without body", "HEAD requests", "API", []),
    (1, "HEAD / returns HTML content-type", "HEAD requests", "API", []),
    (1, "response matches the track list contract", "API contract: GET /api/tracks", "Contract", []),
    (1, "filtered response still matches the contract", "API contract: GET /api/tracks", "Contract", []),
    (1, "search response matches the contract", "API contract: GET /api/tracks", "Contract", []),
    (1, "empty result is still a valid array", "API contract: GET /api/tracks", "Contract", []),
    (1, "single track response matches the contract", "API contract: GET /api/tracks/:id", "Contract", []),
    (1, "404 response matches the error contract", "API contract: GET /api/tracks/:id", "Contract", []),
    (1, "400 response matches the error contract", "API contract: GET /api/tracks/:id", "Contract", []),
    (1, "created track matches the contract", "API contract: POST /api/tracks", "Contract", []),
    (1, "created track gets an auto-incremented id", "API contract: POST /api/tracks", "Contract", []),
    (1, "validation error matches the error contract", "API contract: POST /api/tracks", "Contract", []),
    (1, "updated track matches the contract", "API contract: PUT /api/tracks/:id", "Contract", []),
    (1, "partial update preserves all contract fields", "API contract: PUT /api/tracks/:id", "Contract", []),
    (1, "track response has no extra properties", "API contract: no unexpected fields", "Contract", []),
    # Data-driven tests (expanded from the for-loops in the spec)
    (1, "POST /api/tracks accepts minimal (title + artist only)", "Data-driven: valid track creation", "API", []),
    (1, "POST /api/tracks accepts all fields populated", "Data-driven: valid track creation", "API", []),
    (1, "POST /api/tracks accepts numeric strings for bpm", "Data-driven: valid track creation", "API", []),
    (1, "POST /api/tracks accepts zero bpm", "Data-driven: valid track creation", "API", []),
    (1, "POST /api/tracks accepts unicode title", "Data-driven: valid track creation", "API", []),
    (1, "POST /api/tracks rejects no title", "Data-driven: invalid track rejection", "API", []),
    (1, "POST /api/tracks rejects no artist", "Data-driven: invalid track rejection", "API", []),
    (1, "POST /api/tracks rejects empty title", "Data-driven: invalid track rejection", "API", []),
    (1, "POST /api/tracks rejects empty artist", "Data-driven: invalid track rejection", "API", []),
    (1, "POST /api/tracks rejects wrong types", "Data-driven: invalid track rejection", "API", []),
    (1, '"Neon" returns 1 results (title match)', "Data-driven: search behavior", "API", []),
    (1, '"Deep" returns 2 results (genre + title match)', "Data-driven: search behavior", "API", []),
    (1, '"zzzzz" returns 0 results (no match)', "Data-driven: search behavior", "API", []),
    (1, '"bass" returns 1 results (case-insensitive)', "Data-driven: search behavior", "API", []),
    (1, "GET /api/tracks → 200 (list all tracks)", "Data-driven: HTTP status codes", "API", []),
    (1, "GET /api/tracks/1 → 200 (single track)", "Data-driven: HTTP status codes", "API", []),
    (1, "GET /api/tracks/999 → 404 (not found)", "Data-driven: HTTP status codes", "API", []),
    (1, "GET /api/tracks/abc → 400 (bad ID)", "Data-driven: HTTP status codes", "API", []),
    (1, "DELETE /api/tracks/999 → 404 (not found)", "Data-driven: HTTP status codes", "API", []),
    (1, "POST /api/tracks → 201 (create)", "Data-driven: HTTP status codes", "API", []),
    (1, "POST /api/tracks → 400 (empty body)", "Data-driven: HTTP status codes", "API", []),
    (1, "POST /api/tracks/reset → 204 (reset)", "Data-driven: HTTP status codes", "API", []),
    (1, "HEAD /api/tracks → 200 (head request)", "Data-driven: HTTP status codes", "API", []),

    # ── dj-player.spec.ts (suite 2) ───────────────────────────────────
    (2, "@smoke page has the correct title", "Page load & initial state", "E2E", ["@smoke"]),
    (2, "header shows the MixDeck logo and tagline", "Page load & initial state", "E2E", []),
    (2, 'defaults to "No track selected"', "Page load & initial state", "E2E", []),
    (2, "BPM, genre and key meta fields are empty on load", "Page load & initial state", "E2E", []),
    (2, "progress bar starts at 0:00 / 0:00", "Page load & initial state", "E2E", []),
    (2, 'play button is visible and labelled "Play" initially', "Page load & initial state", "E2E", []),
    (2, "pause icon is hidden initially", "Page load & initial state", "E2E", []),
    (2, "volume slider defaults to 80", "Page load & initial state", "E2E", []),
    (2, 'mute button is visible and labelled "Mute"', "Page load & initial state", "E2E", []),
    (2, "@smoke all six tracks are rendered in the tracklist", "Page load & initial state", "E2E", ["@smoke"]),
    (2, '"No results" message is hidden on load', "Page load & initial state", "E2E", []),
    (2, '"All" genre filter is active by default', "Page load & initial state", "E2E", []),
    (2, "waveform canvas is present", "Page load & initial state", "E2E", []),
    (2, 'app root does NOT have the "playing" class initially', "Page load & initial state", "E2E", []),
    # Tracklist content
    (2, 'track 1 — "Neon Pulse" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, 'track 2 — "Deep Current" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, 'track 3 — "Binary Sunset" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, 'track 4 — "Acid Rain" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, 'track 5 — "Bass Culture" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, 'track 6 — "Liquid Nights" shows correct metadata', "Tracklist — content & structure", "E2E", []),
    (2, "tracklist header shows all column labels", "Tracklist — content & structure", "E2E", []),
    (2, "each track item has a tabindex so it is keyboard reachable", "Tracklist — content & structure", "E2E", []),
    # Track selection
    (2, '@smoke clicking a track loads it into the "Now Playing" panel', "Track selection", "E2E", ["@smoke"]),
    (2, "clicking the third track loads its details", "Track selection", "E2E", []),
    (2, 'clicking a track marks it as "active" in the list', "Track selection", "E2E", []),
    (2, 'previously active track loses the "active" class', "Track selection", "E2E", []),
    (2, "only one track is active at a time", "Track selection", "E2E", []),
    (2, "pressing Enter on a focused track loads it", "Track selection", "E2E", []),
    (2, "pressing Space on a focused track loads it", "Track selection", "E2E", []),
    (2, "clicking a track starts playback automatically", "Track selection", "E2E", []),
    (2, "track duration appears in the transport bar after loading", "Track selection", "E2E", []),
    # Playback controls
    (2, "pressing Play with no track loads and plays the first track", "Playback controls", "E2E", []),
    (2, "@smoke play icon hides and pause icon appears when playing", "Playback controls", "E2E", ["@smoke"]),
    (2, "pause icon hides and play icon returns after pausing", "Playback controls", "E2E", []),
    (2, 'app gains "playing" class on play', "Playback controls", "E2E", []),
    (2, 'app loses "playing" class on pause', "Playback controls", "E2E", []),
    (2, "Next track advances to the second track", "Playback controls", "E2E", []),
    (2, "Next track wraps around from the last track to the first", "Playback controls", "E2E", []),
    (2, "Previous track goes back one track", "Playback controls", "E2E", []),
    (2, "Previous track wraps from the first track to the last", "Playback controls", "E2E", []),
    (2, "track progresses: current time advances while playing", "Playback controls", "E2E", []),
    (2, "progress bar fill width increases while playing", "Playback controls", "E2E", []),
    (2, "track auto-advances to next when it ends", "Playback controls", "E2E", []),
    (2, "seek slider aria-valuenow updates as track plays", "Playback controls", "E2E", []),
    (2, "clicking Next while paused still advances the track", "Playback controls", "E2E", []),
    (2, "Previous restarts the current track if playback is past 3 seconds", "Playback controls", "E2E", []),
    # Seeking
    (2, "ArrowRight seeks forward by 5 seconds", "Seeking", "E2E", []),
    (2, "ArrowLeft seeks backward by 5 seconds", "Seeking", "E2E", []),
    (2, "seek slider has correct aria attributes", "Seeking", "E2E", []),
    (2, "clicking the progress bar seeks to that position", "Seeking", "E2E", []),
    # Volume controls
    (2, 'dragging the volume slider to 50 shows "50%"', "Volume controls", "E2E", []),
    (2, 'dragging the volume slider to 0 shows "0%"', "Volume controls", "E2E", []),
    (2, 'dragging the volume slider to 100 shows "100%"', "Volume controls", "E2E", []),
    (2, "Mute button sets volume display to 0%", "Volume controls", "E2E", []),
    (2, 'Mute button label changes to "Unmute" after clicking', "Volume controls", "E2E", []),
    (2, "mute icon switches to muted icon", "Volume controls", "E2E", []),
    (2, "Unmute restores the previous volume level", "Volume controls", "E2E", []),
    (2, 'unmuting restores the volume icon to the "on" state', "Volume controls", "E2E", []),
    (2, 'setting slider to 0 changes mute button label to "Unmute"', "Volume controls", "E2E", []),
    (2, 'raising slider above 0 after muting changes label back to "Mute"', "Volume controls", "E2E", []),
    (2, "mute then unmute preserves a custom volume level", "Volume controls", "E2E", []),
    # Mobile responsive (within dj-player)
    (2, "volume controls are hidden on mobile", "Mobile responsive", "E2E", []),
    # Search
    (2, "search box has the correct placeholder text", "Search", "E2E", []),
    (2, "@smoke typing filters the tracklist by title", "Search", "E2E", ["@smoke"]),
    (2, "typing filters by artist name", "Search", "E2E", []),
    (2, "typing filters by genre", "Search", "E2E", []),
    (2, "typing filters by musical key", "Search", "E2E", []),
    (2, "search is case-insensitive", "Search", "E2E", []),
    (2, "partial title match works", "Search", "E2E", []),
    (2, "clearing the search shows all 6 tracks again", "Search", "E2E", []),
    (2, 'a query that matches nothing shows the "No tracks" message', "Search", "E2E", []),
    (2, '"No tracks" message disappears after clearing the query', "Search", "E2E", []),
    (2, "single-character query shows matching tracks", "Search", "E2E", []),
    (2, '"bass culture" uniquely matches the UK Garage track', "Search", "E2E", []),
    # Genre filters
    (2, 'clicking "Deep House" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, 'clicking "Techno" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, 'clicking "Trance" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, 'clicking "Drum & Bass" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, 'clicking "UK Garage" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, 'clicking "Ambient" shows only that genre\'s track', "Genre filters", "E2E", []),
    (2, '@smoke clicking a genre marks it as "active"', "Genre filters", "E2E", ["@smoke"]),
    (2, "only one genre button is active at a time", "Genre filters", "E2E", []),
    (2, 'clicking "All" after a filter restores all 6 tracks', "Genre filters", "E2E", []),
    (2, "genre filter combines with search — both must match", "Genre filters", "E2E", []),
    (2, 'genre filter + mismatching search shows "No tracks" message', "Genre filters", "E2E", []),
    (2, "clearing search after a combined filter reverts to genre-only result", "Genre filters", "E2E", []),
    # Keyboard shortcuts
    (2, "Space plays the first track when nothing is selected", "Keyboard shortcuts", "E2E", []),
    (2, "Space pauses a playing track", "Keyboard shortcuts", "E2E", []),
    (2, "Space does NOT toggle playback when search input is focused", "Keyboard shortcuts", "E2E", []),
    (2, "Shift+ArrowRight skips to the next track", "Keyboard shortcuts", "E2E", []),
    (2, "Shift+ArrowLeft skips to the previous track", "Keyboard shortcuts", "E2E", []),
    (2, "ArrowUp increases volume by 5%", "Keyboard shortcuts", "E2E", []),
    (2, "ArrowDown decreases volume by 5%", "Keyboard shortcuts", "E2E", []),
    (2, "ArrowUp caps volume at 100%", "Keyboard shortcuts", "E2E", []),
    (2, "ArrowDown caps volume at 0%", "Keyboard shortcuts", "E2E", []),
    (2, '"m" key mutes', "Keyboard shortcuts", "E2E", []),
    (2, '"m" key unmutes and restores previous volume', "Keyboard shortcuts", "E2E", []),
    (2, '"M" (uppercase) also toggles mute', "Keyboard shortcuts", "E2E", []),
    (2, "ArrowUp/ArrowDown do not change volume when search input is focused", "Keyboard shortcuts", "E2E", []),
    (2, "Shift+ArrowRight wraps around from last to first", "Keyboard shortcuts", "E2E", []),
    # Accessibility
    (2, '"Now playing" section has an accessible region label', "Accessibility", "Accessibility", []),
    (2, '"Playback controls" section has an accessible region label', "Accessibility", "Accessibility", []),
    (2, '"Track library" section has an accessible region label', "Accessibility", "Accessibility", []),
    (2, "Genre filter group has an accessible label", "Accessibility", "Accessibility", []),
    (2, 'Seek progress bar has role="slider" and aria-label="Seek"', "Accessibility", "Accessibility", []),
    (2, 'Volume slider has aria-label="Volume"', "Accessibility", "Accessibility", []),
    (2, "Play button has an accessible name", "Accessibility", "Accessibility", []),
    (2, 'Pause button aria-label updates to "Pause" when playing', "Accessibility", "Accessibility", []),
    (2, 'Mute button aria-label updates to "Unmute" when muted', "Accessibility", "Accessibility", []),
    (2, "Previous track button has an accessible name", "Accessibility", "Accessibility", []),
    (2, "Next track button has an accessible name", "Accessibility", "Accessibility", []),
    (2, "Waveform canvas has an accessible aria-label", "Accessibility", "Accessibility", []),
    (2, "Search input has an accessible label", "Accessibility", "Accessibility", []),
    (2, "Track items are keyboard focusable", "Accessibility", "Accessibility", []),
    (2, "seek slider aria-valuemin is 0", "Accessibility", "Accessibility", []),
    (2, "seek slider aria-valuemax is 100", "Accessibility", "Accessibility", []),
    (2, "page language is set to English", "Accessibility", "Accessibility", []),
    (2, "axe scan: page has no critical accessibility violations", "Accessibility", "Accessibility", []),
    (2, "axe scan: page has no serious accessibility violations", "Accessibility", "Accessibility", []),
    (2, "@smoke axe scan: full WCAG 2.1 AA compliance check", "Accessibility", "Accessibility", ["@smoke"]),
    # Edge cases
    (2, "clicking Next with no track loaded plays the first track", "Edge cases", "E2E", []),
    (2, "clicking the same track twice keeps it active", "Edge cases", "E2E", []),
    (2, "volume slider min boundary: cannot go below 0", "Edge cases", "E2E", []),
    (2, "volume slider max boundary: cannot exceed 100", "Edge cases", "E2E", []),
    (2, "search with only whitespace shows no tracks (whitespace is not trimmed)", "Edge cases", "E2E", []),
    (2, "rapidly switching genre filters does not crash the app", "Edge cases", "E2E", []),
    (2, "loading tracks in quick succession shows only the last one", "Edge cases", "E2E", []),
    (2, 'BPM display shows correct suffix via CSS ::after — element text is numeric only', "Edge cases", "E2E", []),
    (2, "all genre filter buttons are visible and interactive", "Edge cases", "E2E", []),
    (2, "app layout is present at desktop viewport (900 px wide)", "Edge cases", "E2E", []),
    (2, "app layout is present at mobile viewport (375 px wide)", "Edge cases", "E2E", []),
    (2, "typing in search does not fire global Space shortcut", "Edge cases", "E2E", []),
    # Visual feedback
    (2, "EQ bars appear on the active track while playing", "Visual feedback", "E2E", []),
    (2, "EQ bars disappear when playback is paused", "Visual feedback", "E2E", []),
    (2, "EQ bars move to the new track when switching tracks", "Visual feedback", "E2E", []),
    (2, "volume persists when switching tracks", "Visual feedback", "E2E", []),
    # Visual regression
    (2, "default state", "Visual regression", "Visual", []),
    (2, "playing state", "Visual regression", "Visual", []),
    (2, "genre filter active", "Visual regression", "Visual", []),
    (2, "search results", "Visual regression", "Visual", []),
    (2, "no results state", "Visual regression", "Visual", []),
    (2, "muted state", "Visual regression", "Visual", []),
    # Drag seeking
    (2, "dragging the progress bar seeks through the track", "Drag seeking", "E2E", []),
    (2, "progress fill updates during a drag", "Drag seeking", "E2E", []),
    (2, "dragging to the very start resets time to 0:00", "Drag seeking", "E2E", []),
    # Playback + filter interaction
    (2, "active track stays highlighted when its genre is selected", "Playback + filter interaction", "E2E", []),
    (2, "playing track continues when filtered out of the visible list", "Playback + filter interaction", "E2E", []),
    (2, "clearing genre filter while playing restores active highlight", "Playback + filter interaction", "E2E", []),
    (2, "searching while playing keeps the now-playing panel intact", "Playback + filter interaction", "E2E", []),
    (2, "Next track works correctly after filtering and clearing", "Playback + filter interaction", "E2E", []),
    # Track number display
    (2, "each track shows its number when not playing", "Track number display", "E2E", []),
    (2, "active track shows EQ bars instead of its number while playing", "Track number display", "E2E", []),
    (2, "non-active tracks still show their numbers while another plays", "Track number display", "E2E", []),
    (2, "pausing restores the track number on the active track", "Track number display", "E2E", []),
    (2, "filtered list renumbers tracks starting from 1", "Track number display", "E2E", []),
    # Search input isolation
    (2, '"m" key in search does not toggle mute', "Search input isolation", "E2E", []),
    (2, '"M" (uppercase) in search does not toggle mute', "Search input isolation", "E2E", []),
    (2, "Shift+ArrowRight in search does not skip track", "Search input isolation", "E2E", []),
    (2, "Shift+ArrowLeft in search does not skip track", "Search input isolation", "E2E", []),
    # Play/pause resilience
    (2, "multiple play/pause cycles leave the UI in a consistent state", "Play/pause resilience", "E2E", []),
    (2, "rapid play/pause toggling does not break the UI", "Play/pause resilience", "E2E", []),
    (2, "switching tracks mid-playback leaves a clean state", "Play/pause resilience", "E2E", []),
    (2, "pause, switch track, verify new track auto-plays", "Play/pause resilience", "E2E", []),
    # Performance
    (2, "page load timing: TTFB, DOMContentLoaded, and full load", "Performance", "Performance", []),
    (2, "First Contentful Paint is under 1.5 seconds", "Performance", "Performance", []),
    (2, "Largest Contentful Paint is under 2.5 seconds", "Performance", "Performance", []),
    (2, "Cumulative Layout Shift is under 0.1", "Performance", "Performance", []),
    (2, "/api/tracks responds within 200ms", "Performance", "Performance", []),
    (2, "total page weight is under 500 KB", "Performance", "Performance", []),
    (2, "no individual resource exceeds 200 KB", "Performance", "Performance", []),
    (2, "all static resources load within 1 second", "Performance", "Performance", []),
    (2, "no long tasks block the main thread during load", "Performance", "Performance", []),

    # ── security.spec.ts (suite 3) ────────────────────────────────────
    (3, "script tags in title are stored as plain text, not executed", "XSS (Cross-Site Scripting)", "Security", []),
    (3, "HTML in artist field is not interpreted", "XSS (Cross-Site Scripting)", "Security", []),
    (3, "XSS in search parameter does not crash the server", "XSS (Cross-Site Scripting)", "Security", []),
    (3, "XSS in genre filter does not crash the server", "XSS (Cross-Site Scripting)", "Security", []),
    (3, "@smoke stored XSS payload is returned as-is in GET (not executed)", "XSS (Cross-Site Scripting)", "Security", ["@smoke"]),
    (3, "SQL injection in ID parameter is harmlessly ignored", "Injection attacks", "Security", []),
    (3, "NoSQL injection object in search does not crash", "Injection attacks", "Security", []),
    (3, "SQL UNION attack in search returns safely", "Injection attacks", "Security", []),
    (3, "cannot access files outside the app directory", "Path traversal", "Security", []),
    (3, "cannot access server.js source via path traversal", "Path traversal", "Security", []),
    (3, "cannot access package.json via static files", "Path traversal", "Security", []),
    (3, "encoded path traversal is also blocked", "Path traversal", "Security", []),
    (3, "__proto__ in POST body does not pollute Object prototype", "Prototype pollution", "Security", []),
    (3, "constructor.prototype in body does not pollute", "Prototype pollution", "Security", []),
    (3, "very long title does not crash the server", "Oversized and malformed payloads", "Security", []),
    (3, "very long search query does not crash", "Oversized and malformed payloads", "Security", []),
    (3, "null bytes in title do not crash the server", "Oversized and malformed payloads", "Security", []),
    (3, "unicode edge cases in title are handled", "Oversized and malformed payloads", "Security", []),
    (3, "empty JSON object returns 400", "Oversized and malformed payloads", "Security", []),
    (3, "array as title is handled safely", "Type coercion attacks", "Security", []),
    (3, "number as title is handled safely", "Type coercion attacks", "Security", []),
    (3, "boolean as title is handled safely", "Type coercion attacks", "Security", []),
    (3, "nested object as title is handled safely", "Type coercion attacks", "Security", []),
    (3, "string as bpm is handled safely", "Type coercion attacks", "Security", []),
    (3, "negative bpm is handled safely", "Type coercion attacks", "Security", []),
    (3, "PATCH is not a valid method for tracks", "HTTP method abuse", "Security", []),
    (3, "PUT to /api/tracks (collection) is not allowed", "HTTP method abuse", "Security", []),
    (3, "DELETE to /api/tracks (collection) is not allowed", "HTTP method abuse", "Security", []),
    (3, "negative ID returns 404", "ID manipulation", "Security", []),
    (3, "decimal ID returns 400 or is truncated safely", "ID manipulation", "Security", []),
    (3, "extremely large ID does not crash", "ID manipulation", "Security", []),
    (3, "ID with leading zeros is handled safely", "ID manipulation", "Security", []),
    (3, "ID of zero returns 404 (no track has ID 0)", "ID manipulation", "Security", []),
    (3, "API does not expose server version via X-Powered-By", "Response security headers", "Security", []),
    (3, "API responses have correct content-type", "Response security headers", "Security", []),
    (3, "server handles 50 rapid-fire requests without dropping any", "Rate limiting and abuse resistance", "Security", []),
    (3, "server handles 20 concurrent write operations", "Rate limiting and abuse resistance", "Security", []),
    (3, "server handles mixed read/write concurrency", "Rate limiting and abuse resistance", "Security", []),
    (3, "rapid creation does not produce duplicate IDs", "Rate limiting and abuse resistance", "Security", []),

    # ── mobile.spec.ts (suite 4) ──────────────────────────────────────
    (4, "app renders without horizontal scrollbar", "Mobile layout", "Mobile", []),
    (4, "volume controls are hidden at mobile viewport", "Mobile layout", "Mobile", []),
    (4, "genre column is hidden in the tracklist", "Mobile layout", "Mobile", []),
    (4, "key column is hidden in the tracklist", "Mobile layout", "Mobile", []),
    (4, "artwork is smaller on mobile (80px)", "Mobile layout", "Mobile", []),
    (4, "all 6 tracks are still visible", "Mobile layout", "Mobile", []),
    (4, "now-playing panel is visible", "Mobile layout", "Mobile", []),
    (4, "transport controls are visible", "Mobile layout", "Mobile", []),
    (4, "search input is visible and usable", "Mobile layout", "Mobile", []),
    (4, "genre filter buttons are visible", "Mobile layout", "Mobile", []),
    (4, "tapping a track starts playback", "Mobile interactions", "Mobile", []),
    (4, "tapping a track shows it in the now-playing panel", "Mobile interactions", "Mobile", []),
    (4, "genre filter works on mobile", "Mobile interactions", "Mobile", []),
    (4, "next/previous track buttons work", "Mobile interactions", "Mobile", []),
    (4, "touch targets meet minimum size guidelines", "Mobile accessibility", "Mobile", []),
    (4, "text is readable without zooming (font size >= 14px)", "Mobile accessibility", "Mobile", []),

    # ── network-interception.spec.ts (suite 5) ────────────────────────
    (5, "app loads successfully when CSS is blocked (graceful degradation)", "Network interception", "Network", []),
    (5, "intercepted response can modify the page title", "Network interception", "Network", []),
    (5, "app still renders tracks when served with a slow connection", "Network interception", "Network", []),
    (5, "all expected static assets are requested on page load", "Network interception", "Network", []),
    (5, "no external network requests are made (app is self-contained)", "Network interception", "Network", []),
    (5, "blocking app.js prevents tracklist from rendering", "Network interception", "Network", []),
    (5, "response headers include correct content types", "Network interception", "Network", []),
    (5, "intercepting HTML to inject an extra genre button verifies DOM modification", "Network interception", "Network", []),
    (5, "tracklist is empty when /api/tracks returns 500", "Network interception", "Network", []),
    (5, "@smoke app does not throw when /api/tracks is unreachable", "Network interception", "Network", ["@smoke"]),

    # ── sauce-demo.spec.ts (suite 6) ──────────────────────────────────
    (6, "valid credentials redirect to inventory page", "Login", "E2E", []),
    (6, "locked out user sees error message", "Login", "E2E", []),
    (6, "invalid password shows error message", "Login", "E2E", []),
    (6, "empty username shows error message", "Login", "E2E", []),
    (6, "inventory page shows 6 products", "Inventory", "E2E", []),
    (6, "each product has a name, price, and Add to Cart button", "Inventory", "E2E", []),
    (6, "sort by price low to high", "Inventory", "E2E", []),
    (6, "sort by name Z to A", "Inventory", "E2E", []),
    (6, "adding an item updates the cart badge", "Cart", "E2E", []),
    (6, "added item appears in the cart page", "Cart", "E2E", []),
    (6, "removing an item from the cart updates the badge", "Cart", "E2E", []),
    (6, "checkout button navigates to info form", "Checkout", "E2E", []),
    (6, "submitting empty checkout form shows error", "Checkout", "E2E", []),
    (6, "complete checkout flow shows confirmation", "Checkout", "E2E", []),
]

# Which browser IDs run which suite (mirrors testIgnore in playwright.config.ts)
# api.spec.ts → only api project (browser 1)
# sauce-demo.spec.ts → only chromium (browser 2)
# mobile.spec.ts → only mobile (browser 5)
# everything else → chromium, firefox, webkit, mobile (browsers 2-5)
SUITE_BROWSER_MAP = {
    1: [1],           # api.spec.ts → api only
    2: [2, 3, 4, 5],  # dj-player → all browsers
    3: [2, 3, 4, 5],  # security → all browsers (runs via request, but still in browser projects)
    4: [5],           # mobile → mobile only
    5: [2, 3, 4, 5],  # network-interception → all browsers
    6: [2],           # sauce-demo → chromium only
}

# Duration ranges in ms by category
DURATION_RANGES = {
    "API":           (5, 50),
    "Contract":      (5, 40),
    "E2E":           (200, 2000),
    "Security":      (10, 100),
    "Mobile":        (150, 800),
    "Network":       (500, 4000),
    "Accessibility": (300, 1500),
    "Performance":   (1000, 5000),
    "Visual":        (500, 3000),
}

# Skip reasons for specific tests (mirrors real suite behavior)
ALWAYS_SKIP = {
    # Volume controls are hidden on mobile
    "volume slider defaults to 80": ("mobile", "Volume controls are hidden on mobile"),
    'mute button is visible and labelled "Mute"': ("mobile", "Volume controls are hidden on mobile"),
    'dragging the volume slider to 50 shows "50%"': ("mobile", "Volume controls are hidden on mobile"),
    'dragging the volume slider to 0 shows "0%"': ("mobile", "Volume controls are hidden on mobile"),
    'dragging the volume slider to 100 shows "100%"': ("mobile", "Volume controls are hidden on mobile"),
    "Mute button sets volume display to 0%": ("mobile", "Volume controls are hidden on mobile"),
    'Mute button label changes to "Unmute" after clicking': ("mobile", "Volume controls are hidden on mobile"),
    "mute icon switches to muted icon": ("mobile", "Volume controls are hidden on mobile"),
    "Unmute restores the previous volume level": ("mobile", "Volume controls are hidden on mobile"),
    'unmuting restores the volume icon to the "on" state': ("mobile", "Volume controls are hidden on mobile"),
    'setting slider to 0 changes mute button label to "Unmute"': ("mobile", "Volume controls are hidden on mobile"),
    'raising slider above 0 after muting changes label back to "Mute"': ("mobile", "Volume controls are hidden on mobile"),
    "mute then unmute preserves a custom volume level": ("mobile", "Volume controls are hidden on mobile"),
    "volume slider min boundary: cannot go below 0": ("mobile", "Volume controls are hidden on mobile"),
    "volume slider max boundary: cannot exceed 100": ("mobile", "Volume controls are hidden on mobile"),
    'Volume slider has aria-label="Volume"': ("mobile", "Volume controls are hidden on mobile"),
    "volume persists when switching tracks": ("mobile", "Volume controls are hidden on mobile"),
    # Performance APIs are Chromium-only
    "First Contentful Paint is under 1.5 seconds": ("non-chromium", "Paint Timing API is Chromium-only"),
    "Largest Contentful Paint is under 2.5 seconds": ("non-chromium", "LCP API is Chromium-only"),
    "Cumulative Layout Shift is under 0.1": ("non-chromium", "Layout Shift API is Chromium-only"),
    "no long tasks block the main thread during load": ("non-chromium", "Long Task API is Chromium-only"),
}

# Flaky test candidates (tests that intermittently fail)
FLAKY_TESTS = {
    "clicking the progress bar seeks to that position",
    "track progresses: current time advances while playing",
    "progress bar fill width increases while playing",
    "seek slider aria-valuenow updates as track plays",
    "Previous restarts the current track if playback is past 3 seconds",
    "server handles 50 rapid-fire requests without dropping any",
    "server handles mixed read/write concurrency",
    "app still renders tracks when served with a slow connection",
    "rapid play/pause toggling does not break the UI",
}

COMMIT_PREFIXES = [
    "fix: ", "feat: ", "test: ", "refactor: ", "chore: ", "perf: ", "docs: ",
]

COMMIT_MESSAGES = [
    "resolve flaky seek test with explicit waitForFunction",
    "add genre filter keyboard navigation",
    "add contract tests for PUT endpoint",
    "update tracklist header column alignment",
    "fix mobile viewport detection for iPhone 14",
    "add visual regression baselines for muted state",
    "improve error messages for 400 responses",
    "refactor audio stub to support ended event",
    "add axe-core WCAG 2.1 AA compliance scan",
    "fix race condition in rapid track switching",
    "add network interception tests for slow connections",
    "update CI pipeline to run firefox and webkit",
    "add k6 load test for concurrent API writes",
    "fix XSS test to check stored payload round-trip",
    "improve search input isolation from keyboard shortcuts",
    "add prototype pollution test for constructor.prototype",
    "fix progress bar fill width calculation",
    "add data-driven tests for HTTP status codes",
    "refactor test data factory for cleaner overrides",
    "add Docker multi-stage build for test runner",
    "fix volume persistence across track switches",
    "add EQ bars visual feedback tests",
    "update playwright to latest version",
    "fix path traversal test for encoded sequences",
    "add touch target size validation for mobile",
    "improve CI job parallelization",
    "add custom markdown reporter",
    "fix flaky test detector false positives",
    "add drag seeking tests for progress bar",
    "refactor describe blocks for clearer grouping",
    "update coverage matrix with data-driven counts",
    "fix security test reset between injection attempts",
    "add performance threshold for TTFB",
    "improve Core Web Vitals assertions",
    "add checkout flow E2E for sauce-demo",
]

COMPONENTS = [
    "API / Express Server",
    "UI / Now Playing",
    "UI / Tracklist",
    "UI / Search",
    "UI / Genre Filters",
    "UI / Volume Controls",
    "UI / Transport Controls",
    "CI / Pipeline",
    "Performance / Web Vitals",
    "Security / Input Validation",
    "Mobile / Responsive Layout",
]

DEFECT_TITLES = [
    "X-Powered-By header leaks Express version",
    "Volume slider does not update ARIA value on drag",
    "Search clears active track highlight incorrectly",
    "Genre filter buttons lose focus ring in Firefox",
    "EQ bars persist after pausing in WebKit",
    "Track auto-advance skips track 6 when filtered",
    "API returns 500 instead of 400 for null body",
    "Mute button label does not reset after unmute on mobile",
    "TTFB exceeds 500ms under concurrent load",
    "Prototype pollution via nested __proto__ key",
    "CLS spike on first genre filter click",
    "Search input captures Space key preventing playback toggle",
    "Path traversal with double-encoded %252e bypasses check",
    "LCP regression after adding waveform canvas",
    "Tracklist header misaligned at 768px breakpoint",
    "POST /api/tracks accepts duplicate title silently",
    "Volume icon does not switch to muted state in Firefox",
    "Seek slider jumps to 0 on rapid ArrowRight presses",
    "Mobile touch targets below 44px on genre buttons",
    "API contract test fails when optional fields are null",
    "Cart badge count wrong after removing last item",
    "Race condition in rapid track creation produces gap in IDs",
    "Drag seeking causes progress fill to exceed 100%",
    "WebKit: clicking progress bar seeks to wrong position",
    "HEAD /api/tracks returns body content (should be empty)",
    "Accessibility: tracklist rows missing role=row",
    "Memory leak: audio elements not garbage collected on switch",
    "k6 load test timeout at 200 VUs (connection refused)",
    "Docker build fails on arm64 due to playwright deps",
    "Next track button unresponsive after genre filter + clear",
    "Unicode emoji in track title causes JSON parse error",
    "Flaky: seek test fails intermittently due to timing",
    "Sort by price returns wrong order for equal prices",
    "CI pipeline fails silently when webkit install hangs",
    "No error shown for network timeout on /api/tracks",
]

# ── generation ───────────────────────────────────────────────────────

def generate():
    lines = []
    lines.append("-- Auto-generated seed data for QA Metrics Dashboard")
    lines.append("-- Generated by scripts/generate_seed.py")
    lines.append("-- DO NOT EDIT — regenerate with: python scripts/generate_seed.py")
    lines.append("")

    # ── browsers ─────────────────────────────────────────────────────
    lines.append("-- Browsers")
    for bid, name, engine, device in BROWSERS:
        lines.append(
            f"INSERT INTO browsers (id, name, engine, device) VALUES "
            f"({bid}, {sql_str(name)}, {sql_str(engine)}, {sql_str(device)});"
        )
    lines.append("SELECT setval('browsers_id_seq', 5);")
    lines.append("")

    # ── test_suites ──────────────────────────────────────────────────
    lines.append("-- Test suites")
    # Stagger creation dates: suites were added over time
    suite_dates = [
        datetime(2025, 11, 15),  # api
        datetime(2025, 11, 20),  # dj-player
        datetime(2025, 12, 5),   # security
        datetime(2026, 1, 10),   # mobile
        datetime(2026, 1, 25),   # network-interception
        datetime(2026, 2, 8),    # sauce-demo
    ]
    for (sid, fname, desc), dt in zip(SUITES, suite_dates):
        lines.append(
            f"INSERT INTO test_suites (id, file_name, description, created_at) VALUES "
            f"({sid}, {sql_str(fname)}, {sql_str(desc)}, {sql_ts(dt)});"
        )
    lines.append("SELECT setval('test_suites_id_seq', 6);")
    lines.append("")

    # ── test_cases ───────────────────────────────────────────────────
    lines.append("-- Test cases")
    # Spread test creation dates: tests were added incrementally
    base_date = datetime(2025, 11, 15)
    tc_count = len(TEST_CASES)
    for i, (suite_id, title, desc_path, category, tags) in enumerate(TEST_CASES):
        tc_id = i + 1
        # Tests added over time, roughly following suite creation order
        days_offset = int((i / tc_count) * 180)  # spread over ~6 months
        created = base_date + timedelta(days=days_offset)
        lines.append(
            f"INSERT INTO test_cases (id, suite_id, title, describe_path, category, tags, created_at) VALUES "
            f"({tc_id}, {suite_id}, {sql_str(title)}, {sql_str(desc_path)}, "
            f"{sql_str(category)}, {sql_arr(tags)}, {sql_ts(created)});"
        )
    lines.append(f"SELECT setval('test_cases_id_seq', {tc_count});")
    lines.append("")

    # ── test_runs ────────────────────────────────────────────────────
    lines.append("-- Test runs (180 runs over ~6 months)")
    num_runs = 180
    run_start = datetime(2025, 12, 1, 9, 0, 0)
    runs = []
    for r in range(1, num_runs + 1):
        # ~1 run per day with some variation
        started = run_start + timedelta(days=r - 1, hours=random.randint(0, 12),
                                         minutes=random.randint(0, 59))
        duration_min = random.randint(2, 8)
        finished = started + timedelta(minutes=duration_min, seconds=random.randint(0, 59))

        branch = "main" if random.random() < 0.7 else random.choice([
            "feat/genre-filters", "fix/flaky-seek", "test/contract-tests",
            "feat/mobile-layout", "fix/volume-persistence", "refactor/audio-stub",
            "feat/visual-regression", "fix/ci-pipeline", "test/security-headers",
            "feat/keyboard-shortcuts",
        ])
        commit = sha(f"run-{r}")[:40]
        msg = random.choice(COMMIT_PREFIXES) + random.choice(COMMIT_MESSAGES)
        commit_size = random.randint(5, 500)
        trigger = random.choices(["push", "pull_request", "workflow_dispatch"],
                                  weights=[0.65, 0.30, 0.05])[0]

        # ~85% of runs pass overall, ~15% have failures
        overall = "passed" if random.random() < 0.85 else "failed"

        # Total tests grows over time (tests were added incrementally)
        progress = r / num_runs
        total_tests = int(200 + progress * 143)  # 200 → 343

        workers = 2 if trigger != "workflow_dispatch" else 1

        runs.append({
            "id": r, "started": started, "finished": finished,
            "branch": branch, "commit": commit, "msg": msg,
            "commit_size": commit_size, "trigger": trigger,
            "overall": overall, "total_tests": total_tests, "workers": workers,
        })
        lines.append(
            f"INSERT INTO test_runs (id, run_number, branch, commit_sha, commit_message, "
            f"commit_size, trigger_type, started_at, finished_at, overall_status, "
            f"total_tests, worker_count) VALUES "
            f"({r}, {r}, {sql_str(branch)}, {sql_str(commit)}, {sql_str(msg)}, "
            f"{commit_size}, {sql_str(trigger)}, {sql_ts(started)}, {sql_ts(finished)}, "
            f"{sql_str(overall)}, {total_tests}, {workers});"
        )
    lines.append(f"SELECT setval('test_runs_id_seq', {num_runs});")
    lines.append("")

    # ── ci_jobs ──────────────────────────────────────────────────────
    lines.append("-- CI jobs (4 per run)")
    job_defs = [
        ("Playwright Tests", "playwright", 120, 480),
        ("k6 Load Tests", "load_test", 30, 180),
        ("Docker Build & Test", "docker", 60, 300),
        ("Flaky Detection", "flaky_detection", 300, 900),
    ]
    job_id = 0
    for run in runs:
        for jname, jtype, min_s, max_s in job_defs:
            # Flaky detection only runs on workflow_dispatch
            if jtype == "flaky_detection" and run["trigger"] != "workflow_dispatch":
                continue
            job_id += 1
            j_start = run["started"] + timedelta(seconds=random.randint(0, 30))
            j_dur = random.randint(min_s, max_s)
            j_end = j_start + timedelta(seconds=j_dur)
            # Job failure rate: ~5% for playwright, ~3% for others
            fail_rate = 0.05 if jtype == "playwright" else 0.03
            j_status = "failed" if random.random() < fail_rate else "passed"
            lines.append(
                f"INSERT INTO ci_jobs (id, run_id, job_name, job_type, status, "
                f"started_at, finished_at) VALUES "
                f"({job_id}, {run['id']}, {sql_str(jname)}, {sql_str(jtype)}, "
                f"{sql_str(j_status)}, {sql_ts(j_start)}, {sql_ts(j_end)});"
            )
    lines.append(f"SELECT setval('ci_jobs_id_seq', {job_id});")
    lines.append("")

    # ── test_results ─────────────────────────────────────────────────
    lines.append("-- Test results")
    result_id = 0
    for run in runs:
        progress = run["id"] / num_runs
        # Only include tests that existed at this point
        available_tests = int(progress * tc_count)
        if available_tests < 50:
            available_tests = 50

        for tc_idx in range(min(available_tests, tc_count)):
            tc = TEST_CASES[tc_idx]
            tc_id = tc_idx + 1
            suite_id = tc[0]
            title = tc[1]
            category = tc[3]

            browser_ids = SUITE_BROWSER_MAP[suite_id]
            for bid in browser_ids:
                browser_name = BROWSERS[bid - 1][1]
                result_id += 1

                # Check skip rules
                skip_info = ALWAYS_SKIP.get(title)
                if skip_info:
                    skip_type, skip_reason = skip_info
                    should_skip = False
                    if skip_type == "mobile" and browser_name == "mobile":
                        should_skip = True
                    elif skip_type == "non-chromium" and browser_name in ("firefox", "webkit", "mobile"):
                        should_skip = True

                    if should_skip:
                        dur = 0
                        lines.append(
                            f"INSERT INTO test_results (id, run_id, test_case_id, browser_id, "
                            f"status, duration_ms, retry_count, skip_reason, executed_at) VALUES "
                            f"({result_id}, {run['id']}, {tc_id}, {bid}, 'skipped', "
                            f"{dur}, 0, {sql_str(skip_reason)}, {sql_ts(run['started'])});"
                        )
                        continue

                # Check if flaky
                is_flaky_candidate = title in FLAKY_TESTS
                dur_range = DURATION_RANGES.get(category, (100, 1000))
                dur = random.randint(dur_range[0], dur_range[1])

                if is_flaky_candidate and random.random() < 0.08:
                    # Flaky: failed initially, passed on retry
                    status = "flaky"
                    retry = 1
                    error = random.choice([
                        "Timeout: exceeded 5000ms waiting for selector",
                        "Expected value to be within range but got boundary value",
                        "Target closed: page was closed unexpectedly",
                        "Element is not visible in viewport",
                    ])
                elif run["overall"] == "failed" and random.random() < 0.04:
                    # Genuine failure
                    status = "failed"
                    retry = 1
                    error = random.choice([
                        "AssertionError: expected 'Pause' but received 'Play'",
                        "TimeoutError: locator.click: Timeout 30000ms exceeded",
                        "Error: expect.toHaveText: expected 'Deep House' got ''",
                        "Error: expect.toBeVisible: element not found",
                        "Error: Response status 500 (expected 200)",
                        "AssertionError: expected 6 tracks but received 5",
                    ])
                else:
                    status = "passed"
                    retry = 0
                    error = None

                err_sql = sql_str(error) if error else "NULL"
                lines.append(
                    f"INSERT INTO test_results (id, run_id, test_case_id, browser_id, "
                    f"status, duration_ms, retry_count, error_message, executed_at) VALUES "
                    f"({result_id}, {run['id']}, {tc_id}, {bid}, {sql_str(status)}, "
                    f"{dur}, {retry}, {err_sql}, {sql_ts(run['started'])});"
                )

    lines.append(f"SELECT setval('test_results_id_seq', {result_id});")
    lines.append("")

    # ── defects ──────────────────────────────────────────────────────
    lines.append("-- Defects")
    num_defects = 35
    severities = ["critical", "high", "medium", "low"]
    sev_weights = [0.08, 0.25, 0.45, 0.22]
    priorities = ["P1", "P2", "P3", "P4"]
    statuses = ["open", "in_progress", "resolved", "closed", "wont_fix"]
    status_weights = [0.15, 0.10, 0.30, 0.35, 0.10]
    found_in_opts = ["test", "staging", "production"]
    found_weights = [0.65, 0.20, 0.15]

    for d in range(1, num_defects + 1):
        sev = random.choices(severities, weights=sev_weights)[0]
        pri = priorities[severities.index(sev)]  # severity maps to priority
        st = random.choices(statuses, weights=status_weights)[0]
        found = random.choices(found_in_opts, weights=found_weights)[0]
        comp = random.choice(COMPONENTS)
        title = DEFECT_TITLES[d - 1]

        # Prefix based on component
        if "Security" in comp or "security" in title.lower() or "xss" in title.lower():
            key = f"SEC-{d:03d}"
        elif "CI" in comp or "Docker" in title or "pipeline" in title.lower():
            key = f"CI-{d:03d}"
        elif "Performance" in comp or "LCP" in title or "CLS" in title or "TTFB" in title:
            key = f"PERF-{d:03d}"
        else:
            key = f"BUG-{d:03d}"

        created = datetime(2025, 12, 1) + timedelta(days=random.randint(0, 170))
        resolved = None
        if st in ("resolved", "closed"):
            resolve_days = random.randint(1, 30)
            if sev == "critical":
                resolve_days = random.randint(1, 3)
            elif sev == "high":
                resolve_days = random.randint(1, 7)
            resolved = created + timedelta(days=resolve_days, hours=random.randint(0, 23))

        lines.append(
            f"INSERT INTO defects (id, defect_key, title, severity, priority, status, "
            f"component, found_in, created_at, resolved_at) VALUES "
            f"({d}, {sql_str(key)}, {sql_str(title)}, {sql_str(sev)}, {sql_str(pri)}, "
            f"{sql_str(st)}, {sql_str(comp)}, {sql_str(found)}, {sql_ts(created)}, "
            f"{sql_ts(resolved) if resolved else 'NULL'});"
        )
    lines.append(f"SELECT setval('defects_id_seq', {num_defects});")
    lines.append("")

    # ── defect_test_links ────────────────────────────────────────────
    lines.append("-- Defect-test links")
    links_added = set()
    for d in range(1, num_defects + 1):
        # Link each defect to 1-3 test cases
        num_links = random.randint(1, 3)
        linked_tests = random.sample(range(1, tc_count + 1), num_links)
        for tc_id in linked_tests:
            if (d, tc_id) not in links_added:
                links_added.add((d, tc_id))
                first_run = random.randint(1, num_runs)
                lines.append(
                    f"INSERT INTO defect_test_links (defect_id, test_case_id, first_seen_run) VALUES "
                    f"({d}, {tc_id}, {first_run});"
                )
    lines.append("")

    # ── flaky_snapshots ──────────────────────────────────────────────
    lines.append("-- Flaky snapshots (daily scores for select tests)")
    snap_id = 0
    # Pick ~20 tests that have flakiness tracking
    flaky_tc_ids = []
    for i, tc in enumerate(TEST_CASES):
        if tc[1] in FLAKY_TESTS:
            flaky_tc_ids.append(i + 1)
    # Add some extra tests with low flakiness
    extra_flaky = random.sample(range(1, tc_count + 1), 12)
    flaky_tc_ids = list(set(flaky_tc_ids + extra_flaky))

    snap_start = datetime(2026, 1, 1)
    snap_days = 150  # ~5 months of daily snapshots
    for tc_id in flaky_tc_ids:
        title = TEST_CASES[tc_id - 1][1]
        is_truly_flaky = title in FLAKY_TESTS
        for day in range(snap_days):
            # Only generate every ~3 days to keep data manageable
            if day % 3 != 0:
                continue
            snap_id += 1
            snap_date = (snap_start + timedelta(days=day)).strftime("%Y-%m-%d")
            total = random.randint(3, 8)  # runs in that window

            if is_truly_flaky:
                # Start flaky, gradually improve over time
                base_flaky_rate = max(0.02, 0.25 - (day / snap_days) * 0.20)
                fail_count = max(0, int(total * base_flaky_rate * random.uniform(0.5, 1.5)))
                flaky_count = max(0, int(total * base_flaky_rate * 0.3 * random.uniform(0, 2)))
            else:
                # Mostly stable, occasional blip
                fail_count = 1 if random.random() < 0.03 else 0
                flaky_count = 1 if random.random() < 0.02 else 0

            pass_count = total - fail_count - flaky_count
            if pass_count < 0:
                pass_count = 0
                fail_count = total - flaky_count

            score = round((fail_count + flaky_count * 0.5) / total, 4) if total > 0 else 0

            lines.append(
                f"INSERT INTO flaky_snapshots (id, test_case_id, snapshot_date, total_runs, "
                f"pass_count, fail_count, flaky_count, flakiness_score) VALUES "
                f"({snap_id}, {tc_id}, '{snap_date}', {total}, {pass_count}, "
                f"{fail_count}, {flaky_count}, {score});"
            )
    lines.append(f"SELECT setval('flaky_snapshots_id_seq', {snap_id});")
    lines.append("")

    # ── write output ─────────────────────────────────────────────────
    sql = "\n".join(lines)
    OUT.write_text(sql)
    print(f"Generated {OUT} ({len(lines)} lines)")
    print(f"  browsers:      {len(BROWSERS)}")
    print(f"  test_suites:   {len(SUITES)}")
    print(f"  test_cases:    {tc_count}")
    print(f"  test_runs:     {num_runs}")
    print(f"  ci_jobs:       {job_id}")
    print(f"  test_results:  {result_id}")
    print(f"  defects:       {num_defects}")
    print(f"  defect_links:  {len(links_added)}")
    print(f"  flaky_snaps:   {snap_id}")

if __name__ == "__main__":
    generate()
