# How Holidates works

[Live app](https://holidates.onrender.com/) · [Setup and deployment](../README.md#deploy-on-render) · [Recommendation feature PR](https://github.com/bizzybits/holidates/pull/6)

Holidates is a public holiday movie catalog with a shared family watch history. Anyone can browse the list, download it and ask for suggestions. Everyone sees the same ratings. Anyone who should be able to change the list needs a separate path through Airtable.

**Security rating — 6/10 for a deliberately public watchlist.** The server limits what visitors can change, but anyone can read the published history or consume the shared AI allowance. If the family expects privacy, restrict access before adding more viewing data.

## Where data moves

```mermaid
flowchart TD
  CSV[Starter CSV] --> Build[Python site generator]
  Build --> Page[HTML with embedded catalog]
  Build --> Catalog[Agent catalog]
  Page --> Server[Node.js on Render]
  Catalog --> Server
  Family[Family editors] -->|Form or direct edit| Base[(Airtable)]
  Base -->|Selected fields via read-only requests| Server
  Browser[Public browser] -->|Browse or ask| Server
  Server -->|Page, movie feed and picks| Browser
  Server -->|Query, then candidates and favorites| AI[OpenAI]
  AI -->|Search filters, then ranked IDs and reasons| Server
```

Browsing does not call OpenAI. The browser talks to the same origin for the page and both API routes. The Node process holds the credentials. OpenAI has no direct connection to Airtable.

## How we built it

1. **Start with a portable list.** The [CSV](../holiday-romcom-watchlist.csv) contains 199 movies. The [Python generator](../build/make_site.py) builds the page with embedded data and JavaScript, and writes the [agent catalog](../agent/catalog.json). This lets someone try the list offline. Rebuild both outputs after changing the source data.
2. **Share one watch history.** The family imports the CSV into Airtable. Editors can update records directly. The form workflow relies on an Airtable automation to match submissions to existing movies. We removed the public form link. The owner still needs to control access to the form itself.
3. **Put a small server in front of the data.** [Node's HTTP server](../server.mjs) serves an explicit file list and two API routes. The [browser](../site/watchlist.js) handles search, filtering and CSV export. This keeps credentials on the server and avoids a separate application database.
4. **Add recommendations.** We split catalog search from ranking so the server can check every returned ID. Early live evaluations exposed missed favorites and loose plot matches. We broadened searches for favorite requests and clarified how to rank sequels and honor plot details.
5. **Move the live service to Render.** The original Hive site could serve a static page, but this Hive restricted server publishing. Render runs the Node service from the GitHub repository. The build enables both browser features in the deployed config. Credentials belong in Render's environment settings. The [free service](https://render.com/docs/free) can sleep when idle, delaying the first visit.

## What happens on a request

### Loading the list

The browser renders the starter catalog first. It fetches `GET /api/movies` on load, when the tab becomes visible and every minute while visible. The server pages through Airtable with a 12-second timeout. Both routes share one in-memory promise for 60 seconds, so simultaneous requests reuse the same read. A failed read can also persist until that cache expires.

The server skips matched submissions and keeps the oldest duplicate by normalized title and release year. It publishes title, year, category, watched status and a score. Scores outside 1–5 or for unwatched titles become zero. The browser retains the last loaded list if a refresh fails.

**Tradeoff.** Matching by title and year works across CSV imports without shared IDs. Different films with the same title and year can collide. Removing a starter movie from Airtable leaves it in the embedded catalog, potentially shown as unwatched. Permanent removal requires updating the starter data and rebuilding.

### Asking for a movie

1. The browser posts a query to `/api/recommendations`. The server checks JSON content type, limits the decoded body to 2,048 JavaScript string units and trims the query to validate a length of 1–400.
2. [The planner](../agent/recommend.mjs) sends the query and [instructions](../agent/prompt.mjs) to GPT-4.1 mini. It requires one `search_catalog` call. The server runs [the search](../agent/tools.mjs) locally by watched status, years and keywords. Favorite requests clear keyword filters because the planner has not yet seen the favorites.
3. If nothing matches, the server returns an empty list. Otherwise the second call includes the query, matching candidates without watched or rating fields, and up to eight favorites rated four or five stars with their ratings. **Favorites can accompany any ranking request**, even if the visitor did not ask for personalization.
4. The server accepts up to three distinct candidate IDs with nonempty reasons. It supplies the title, year and watched status itself, limits reasons to 300 string units and renders them as text in the browser.

**Tradeoff.** Two calls allow flexible natural language and a closed set of titles. Broad queries can send most of the catalog, raising cost and latency. The calls share a 25-second timeout. A valid ID cannot prove a plot claim or guarantee a good match. If suggestions fail, browsing remains available.

## Security review

This is a design review of revision `1fafb20` and a production smoke check. The score is a maintainer judgment, not a penetration test or certification. Each area earns 0 for missing safeguards, 1 for partial safeguards or 2 for strong controls within this app's scope.

| Area | Score | Evidence and remaining risk |
|---|---:|---|
| Write protection | 2/2 | The app has no Airtable write route. The model can only request a local catalog search. Actual form permissions and token scope require separate verification. |
| Credential handling | 1/2 | Server environment variables, an explicit public file list and generic upstream errors reduce exposure. Production key scope, rotation and access controls were not audited. |
| Privacy | 1/2 | The feed omits editor names, dates and internal IDs. Anyone can download watched flags and ratings. OpenAI receives prompts and selected history. Both calls set `store: false`, which alone does not establish zero retention. |
| Abuse and cost | 1/2 | A shared limit allows 20 validated requests per UTC hour per process. A visitor can exhaust it. Restarts reset it and multiple instances count separately. The browser origin check does not authenticate callers. |
| Model and rendering safety | 1/2 | Structured output, candidate checks and text rendering constrain output. Untrusted prompts and catalog text can still influence rankings or explanations. |
| **Total** | **6/10** | **Strongest boundary — writes. Biggest remaining concerns — public history and shared spending.** |

### What to improve first

1. **Decide who should see the history.** For family-only use, authenticate access to the feed and recommendations, and check that snapshots contain no private history. If browsing stays public, consider separating public titles from private ratings. Verify the old form's audience directly in Airtable.
2. **Protect the AI budget.** Add per-user limits and a shared durable quota, cap candidate volume, and alert on spend and repeated failures. Keep a way to disable paid requests on the server. See [OWASP on resource consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/).
3. **Reduce third-party data sharing.** Explain the data flow beside the prompt. Send favorites only for personalization, verify a base-specific read-only token and rotate credentials when access changes.
4. **Keep testing the AI boundary.** Retain server-side checks when adding tools. Expand adversarial catalog and prompt cases as behavior changes. See [OWASP on prompt injection](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).

## Evidence and limits

The Render smoke check returned HTTP 200 for the homepage, feature configuration, 214 feed records and a personalized request with three unwatched picks. That count reflects the feed at the time of the check. It can change independently of the starter CSV.

The [local tests](../tests/agent.test.mjs) and [server tests](../tests/server.test.mjs) use simulated services. The [paid evaluation suite](../tests/evaluate.mjs) uses synthetic history. All 13 local tests and all 13 live scenarios passed on the feature's final runs. This samples model behavior. It does not measure attack resistance statistically or verify production permissions, provider logs or billing limits.
