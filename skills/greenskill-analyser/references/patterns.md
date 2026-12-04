# Resource-hungry structures: how to recognise them, how to fix them

Each row: the symptom EcoBudget measures → the structure in the code → the fix. Fix only what a measurement shows over budget.

## Server and database (on every visit, for every visitor)

| Measured symptom | Structure to look for | Fix |
|---|---|---|
| Same SQL statement N times in one request («Instructions répétées») | **N+1**: a query inside `for`/`map`/`forEach`, often hidden in a helper called per item (`getById(id)` in a loop) | One query: `WHERE id IN (…)`, a `JOIN`, or load once then index in a `Map` |
| Same URL fetched N times in one request | **Web service called in a loop**: `await fetch()` / `axios` / `HttpClient.GetAsync` inside a loop | One batch call, or `Promise.all` on distinct URLs plus a cache keyed by URL; never the same URL twice |
| `sqlQueries` high but no repeat | Several independent queries for one screen | Merge into one query, or precompute a summary table |
| `serverMs` high, few queries | Full table scan: `WHERE`/`ORDER BY` on a column without index; `LIKE '%x%'` | `CREATE INDEX` on the filtered/sorted column (check with `EXPLAIN QUERY PLAN`) |
| `serverMs` high, CPU-bound | Work redone per request: parsing a file, compiling a regex, sorting the whole dataset, reading config or templates from disk | Compute once at startup or cache with an explicit invalidation |
| `payloadKB` high | Endpoint returns every column/row; no `limit`; nested objects repeated | Select only the fields the page shows; paginate; return ids instead of whole objects |
| Many requests per page, each small | Polling (`setInterval(fetch…)`) or one request per item | Server-Sent Events or one aggregated endpoint; poll only while visible (`document.visibilityState`) |
| Same response sent again and again | No HTTP caching | `ETag`/`Cache-Control` (revalidation), long `max-age` for fingerprinted assets |

## Code structures (CPU, memory)

| Structure | Language example | Fix |
|---|---|---|
| **String concatenation in a loop** (quadratic copies) | C#: `s += x` in a loop → use `StringBuilder`; Java: `StringBuilder`; JS: `s += x` over large loops → `parts.push(x)` then `parts.join('')`; Python: `''.join(parts)` | Build a list, join once |
| Copying arrays in a loop | JS `arr = [...arr, x]`, `concat` in a loop; Python `lst = lst + [x]` | `push` / `append` |
| Lookup in a list inside a loop (O(n²)) | `list.find`/`includes`/`indexOf` inside `map`; C# `List.Contains` in a loop | Build a `Map`/`Set`/`Dictionary` once |
| Reading a file or the DB inside a loop | `readFileSync`, `File.ReadAllText`, `open()` per item | Read once, outside the loop |
| Unbounded caches or listeners | `Map` that only grows, `addEventListener` without removal, timers never cleared | Bound the cache (LRU/TTL), remove listeners on unmount |
| Synchronous heavy work on the request path | Sync crypto, compression or image processing per request | Do it ahead of time (build step) or in a worker |

## Pages (bytes over the network)

| Measured symptom | Structure | Fix |
|---|---|---|
| Heaviest resource is a photo larger than its slot | `<img src="big.jpg">` shown at 44–300 px | Thumbnails + `srcset`/`sizes`; WebP/AVIF; `loading="lazy"` below the fold |
| Background image on every page | Full-width decorative photo | A small variant for phones (`srcset` 800w), darker/blurrier needs fewer bytes |
| Fonts weigh more than the text | Full character sets, many weights | Subset to the languages used (`pyftsubset`), one variable font instead of many weights, `font-display: swap` |
| JS over budget | Whole libraries for one function; code for other pages loaded upfront | Remove the dependency; dynamic `import()` per page |

## Not a finding

Do not «fix» what costs nothing measurable: a loop over 7 items, a query that runs once at startup, an image already under its slot size. Say so in the report instead.
