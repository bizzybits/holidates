# Family Movie Night — Airtable Setup Guide (Free Plan)

**Files:** `holiday-romcom-watchlist.csv` (198 movies) and this guide.
**Time:** about 10 minutes, no paid plan needed.

The CSV has 198 verified Christmas, holiday and New Year's romantic comedies (plus one rom-com-adjacent), with an IMDb link for every row. The columns are:

| Column | What it holds |
| --- | --- |
| `Title` | Movie title |
| `Year` | Release year |
| `Kind` | Christmas / Holiday / New Year's / Rom-com-adjacent |
| `Note` | A one-line "what it is / why it fits" |
| `IMDb URL` | Direct IMDb title link |
| `Watched` | Blank — a checkbox you tick |
| `Rating` | Blank — 1–5 stars you set |
| `Watched On` | Blank — date |
| `Rated By` | Blank — who rated it |

Nothing is pre-rated or pre-watched.

---

## 1. Import the CSV (about 3 minutes)

1. Sign in at airtable.com (or create a free account). A brand-new workspace starts on a 14-day Team trial and then drops to the Free plan automatically — your base stays either way.
2. On your Airtable home screen, click **Create base**, choose **Start from scratch**, and name it something like `Family Movie Night`.
3. In the new base, click **+ Add or import** (next to the table tabs) and choose **CSV file**.
4. Drag in `holiday-romcom-watchlist.csv`, click **Upload file**.
5. On the "Adjust your import" screen:
   - **Use the first row as headers:** ON.
   - **Auto-select field types:** OFF (we'll set the types by hand in Step 2 — this avoids Airtable guessing wrong).
   - Click **Import**.
6. Rename the imported table to `Watchlist`. If the blank starter table (`Table 1`) still exists, delete it.

### If an extra first column appears

Airtable's **primary field** is always the first column and cannot be deleted or hidden until you point the table at a different field.

- **If `Title` is already the first column:** you're done — `Title` is the primary field.
- **If there is an empty leftover first column** (common if you import into a table that already had a primary field, e.g. `Name` or `Field 1`):
  1. Click the `Title` column header → **Change primary field** → pick `Title` from the dropdown → **Change primary field**.
  2. Click the old empty column's header → dropdown → **Delete field** → confirm.

---

## 2. Set the field types

Click a column header → **Edit field** → change **Field type** → **Save**. There is no need to re-enter data.

| Field | Field type | Settings |
| --- | --- | --- |
| `Title` | Single line text | Primary field |
| `Year` | Number | Format: Integer |
| `Kind` | Single select | Options: `Christmas`, `Holiday`, `New Year's`, `Rom-com-adjacent` — give each a color |
| `Note` | Long text | (single line text is fine too) |
| `IMDb URL` | URL | Makes each cell a clickable link |
| `Watched` | Checkbox | Leave default style; blank cells import as unchecked |
| `Rating` | Rating | **Maximum rating: 5**, icon star (yellow star is the default) |
| `Watched On` | Date | Pick any format you like (e.g. Local `MM/DD/YYYY`) |
| `Rated By` | Single line text | (or Single select with family names) |

Notes:
- If `Watched` imported as a text column of blanks, just change its type to **Checkbox** — every cell will be unchecked.
- `Year` may import as text; switching it to **Number** keeps the values.
- On the Free plan, the Rating field keeps the default yellow star. Changing the star's icon/color is a paid-plan option. The 1–5 maximum is available on every plan.
- Changing a field's type keeps the data in place. Airtable will warn you before converting if it can't interpret values.

**Optional extra columns** (add via the `+` at the right edge of the table):
- `Family Pick` — **Checkbox**, or a **Single select** (`Must watch`, `Maybe`, `Skip`).
- `Suggested By` — Single line text or Single select.
- `Poster` — Attachment, if you later want gallery cover images.

---

## 3. Build the views

Your first Grid view can be renamed **All Movies** (click the view tab's dropdown → **Rename**).

### (a) `To Watch` — everything not yet watched

1. Duplicate the grid view (view tab dropdown → **Duplicate view**) and rename it `To Watch`.
2. Click **Filter** (top of the view) → add a condition: **Where `Watched` is `unchecked`**.
3. Click elsewhere to close the filter panel. Only unwatched movies remain.
4. Choose **Sort → Year → 9 → 1** and enable **Automatically sort records** to keep newest releases first.

### (b) `Watched — Ranked` — watched movies, highest rating first

1. Duplicate the `To Watch` view and rename it `Watched — Ranked`.
2. Open **Filter** and change the condition to: **Where `Watched` is `checked`**.
3. Click **Sort** → replace the inherited Year sort with **`Rating`** → choose the **descending** direction (shown as `9 → 1`, i.e. high to low).
4. Optional: add a second sort on `Title` A → Z for ties.

The ranking on this tab comes entirely from that sort: Airtable does not re-order rows by stars unless the view is sorted on `Rating` descending. Movies with no rating won't have a meaningful place, so rate them as you watch. If you want only rated movies shown, add a second filter condition **`Rating` is not empty** (filters combine with AND).

### (c) Gallery view with big cards

1. Click **+ Add view** (or the `+` in the view bar) → **Gallery** → name it `Family Gallery`.
2. Open the view configurator (the view tab's dropdown → **Edit view** / the panel on the right) and set:
   - **Card size: Large**
   - **Cover field:** none for now (or `Poster` if you add one later)
   - **Show fields on card:** `Rating`, `Kind`, `Year`, `Note` (and `Watched`)
3. Optional: set a **Sort** on `Rating` `9 → 1` so the best watch floats to the top, or on `Year` for release order.

### Colors on `Kind`

Click the `Kind` header → **Edit field** → click each option (`Christmas`, `Holiday`, `New Year's`, `Rom-com-adjacent`) and choose a color. Colored option chips appear in Grid cells and on Gallery cards. Per-record "record coloring" is not part of the Free plan; option colors are.

### Optional: a view grouped by `Kind`

Either add **Group** → **`Kind`** inside `To Watch` or the Gallery, or duplicate the Gallery as `Browse by Kind` and group by `Kind`. That gives you Christmas / Holiday / New Year's / Rom-com-adjacent shelves without duplicating any records.

---

## 4. Share it with family (what Free actually allows)

Checked against Airtable's Help Center in December 2026. I could not log into an Airtable account to test this live, so treat exact button wording as current-but-movable and the seat count as described in Airtable's docs.

### A. Read-only link — simplest, free, no Airtable account needed

1. Open the view you want people to see (for example `Family Gallery`, or `To Watch`).
2. Click **Share and sync** (top-right) → **Create link to view** → **Copy link**.
3. Send the link to family. Anyone with the link can open it in a browser without an Airtable account, and the view is **read-only**: they can browse, but cannot tick `Watched`, pick stars or edit cells.
4. Under **Link settings** you can turn on/off extras such as allowing viewers to copy data out of the view or expand records. View links are live — when you check off a movie, visitors see the change.
5. Make more than one link if you like: share the `To Watch` view link for browsing and the `Watched — Ranked` view link for the leaderboard.

**Free-plan honesty:** on Free, a view link's access is "anyone with the link." Password protection and email-domain restrictions for share links are paid-plan features. Share the link with family rather than posting it publicly. The URL is randomly generated, and you can disable or delete the link from the share settings later.

### B. Let family rate / tick movies themselves — requires editor access

Read-only viewers cannot change anything. To let someone tick `Watched` or add a `Rating`, invite them as a collaborator on the base:

1. **Share and sync** → invite their email → give them **Editor** access (editing records; enough to tick boxes and add ratings). Each person needs their own free Airtable account.
2. **Free-plan seat limits** (Airtable Help Center):
   - Up to **5 collaborators with Creator or Editor** permissions per workspace. The workspace owner is a Creator, so budget about **four invited family editors alongside you**. (Airtable counts "collaborators" in this limit; I'm reading that as the owner being one of the five — if you only need one or two editors you won't come close either way.)
   - Up to **50 Commenter** collaborators (they can comment, not edit cells).
   - Unlimited **Read-only** collaborators.
   - Bases can hold **1,000 records** on Free — this list is 198, so plenty of room.
3. If you need more than ~4 editors, options are: one shared family login on a shared device (Airtable's terms assume individual accounts, so this is a practical workaround, not a supported feature), have family text their picks to you, or upgrade a workspace to Team for more seats. None of that is needed for the simple workflow below.

### C. The simplest workflow for your ask

- One base owned by you. You tick `Watched`, add `Watched On`, set a 1–5 `Rating`, and put your name in `Rated By`.
- Share **one read-only view link** (the `Family Gallery`, or `Watched — Ranked`) with the whole family — no accounts, no seats used.
- Want family input? Add the optional `Family Pick` checkbox (or a `Suggested By` column) and invite just the family members who want to vote as editors (up to about four on Free), or keep one link and collect suggestions in the family chat.
- The `Watched — Ranked` view always shows the household leaderboard sorted by your star ratings, highest first.

---

## 5. Quick troubleshooting

- **Rows all imported into one column:** the CSV wasn't split — re-import and make sure "Use the first row as headers" is ON.
- **`IMDb URL` isn't clickable:** change the field type to URL.
- **`Rating` shows more than 5 stars:** Edit field → set Maximum rating to 5.
- **`Kind` values didn't become options:** set the field to Single select and add the four options; existing values match automatically (or re-import with auto-select types on).
- **A view looks empty:** check the filter — `To Watch` needs `Watched is unchecked`; everything imports unchecked, so it should show all 198 to start.
- **"You've hit the record limit":** not possible here (198 of 1,000), but check you didn't import the CSV multiple times.

## 6. What is verified vs. not

- **Verified:** all 198 titles, years, and IMDb title IDs were matched against IMDb's public title dataset (`title.basics.tsv.gz`, snapshot dated 21 Dec 2026); every row is a `movie` or `tvMovie` entry and no IMDb ID is repeated. Years follow IMDb's start year, except *Remember the Night* (shown as 1940, its common release year; IMDb lists 1939).
- **Verified from Airtable's Help Center (Dec 2026):** Free-plan limits (1,000 records/base, 5 Creator/Editor collaborators, 50 Commenters, unlimited read-only), view share links being read-only for non-account viewers, "Anyone with the link" default access, paid-only password/domain restrictions on links, the primary-field change flow, Rating field maximum range 1–10 (we use 5), and the CSV import screen labels.
- **Not verified live:** I could not sign in to Airtable, so menu labels may shift slightly and the exact count of "5 editors" including the owner is my reading of the help text. If a label differs, look for the same idea (e.g., "Share" instead of "Share and sync").
- **Curated judgment calls:** the list is intentionally imperfect-honest. Entries that are holiday comedies leaning light on romance (e.g. *Christmas with the Kranks*, *Jingle All the Way*, *Last Holiday*, *Office Christmas Party*) are flagged by their `Note`; *Sleepless in Seattle* is the one `Rom-com-adjacent` entry. Clearly non-holiday or non-romantic Christmas titles were left out, and the list was trimmed to 198 notable picks rather than every Hallmark-style title ever made.
