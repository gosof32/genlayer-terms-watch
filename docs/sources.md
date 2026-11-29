# Policy pages used as fixtures

Every page below was fetched with `curl` (no cookies, no key, plain `GET`, user agent
`Mozilla/5.0 (genlayer-terms-watch)`) on **2026-11-29 at about 10:16 UTC**. The verbatim
response bodies are committed in [`tests/fixtures/`](../tests/fixtures) and are what the
direct-mode tests feed to the contract. A second, independent read with
`node scripts/check-sources.mjs` at about 10:26 UTC is saved in
[`check-sources-2026-11-29.txt`](check-sources-2026-11-29.txt): every hint sentence was the same.

A page qualifies only if a single `GET` returns the policy text in the HTML itself: no
JavaScript, no login, no cookie wall. That's what a GenLayer validator sees.

## Chosen (`scripts/sources.mjs`)

| Watch | Kind | URL | Fixture (bytes, sha256 prefix) |
|---|---|---|---|
| Steam Refunds (Valve) | refund | `https://store.steampowered.com/steam_refunds/` | `steam_refunds.html` (36,810, `b22acd71`) |
| Gumroad pricing | fees | `https://gumroad.com/pricing` | `gumroad_pricing.html` (47,617, `3d572954`) |
| GitHub Terms of Service | terms | `https://docs.github.com/en/site-policy/github-terms/github-terms-of-service` | `github_terms.html` (367,615, `fdd258fd`) |
| DuckDuckGo Privacy Policy | privacy | `https://duckduckgo.com/privacy` | `duckduckgo_privacy.html` (132,561, `c3e323ea`) |

### Clauses and values read (fixtures, 2026-11-29)

| Watch | Clause | Type / unit | Hint | Material | Value | Sentence on the page |
|---|---|---|---|---|---|---|
| Steam | `refund_window_days` | int / day | `days of purchase` | yes | **14** | "DLC … is refundable within fourteen days of purchase …"; "… Steam Wallet funds within fourteen days of purchase …" |
| Steam | `playtime_limit_hours` | int / hour | `played for less than` | yes | **2** | "… if the title has been played for less than two hours." |
| Steam | `subscription_refund_hours` | int / hour | `hours of the initial purchase` | no | **48** | "… request a refund within 48 hours of the initial purchase …" |
| Gumroad | `fee_percent` | decimal / % | `Per transaction for all sales` | yes | **10** | "10% + $0.50 Per transaction for all sales through your profile …" |
| Gumroad | `fixed_fee_usd` | decimal / $ | `Per transaction for all sales through` | yes | **0.5** | same sentence |
| Gumroad | `discover_fee_percent` | decimal / % | `discover marketplace` | yes | **30** | "30% Per transaction when new customers find and buy from you through our discover marketplace." |
| Gumroad | `merchant_of_record` | bool | `merchant of record` | no | **true** | three sentences, none negated |
| GitHub | `governing_law` | enum | `governed by` | yes | **California** | "… are governed by the federal laws of the United States of America and the laws of the State of California …" (two other "governed by" sentences name no option and are ignored) |
| GitHub | `arbitration_required` | bool, `absent: false` | `arbitration` | yes | **false** | the word does not occur on the page, so the value is the declared absent default, with no model involved |
| GitHub | `notice_days_material_changes` | int / day | `notice of material changes` | yes | **30** | "… we will give you 30 days' notice of material changes." |
| GitHub | `invoice_payment_days` | int / day | `invoice date` | no | **30** | "User must pay the fees within thirty (30) days of the GitHub invoice date." |
| GitHub | `data_deletion_days` | int / day | `days of cancellation` | no | **90** | two sentences, both 90 |
| DuckDuckGo | `data_sold_to_third_parties` | bool | `sell your personal information` | yes | **false** | "We do not sell your personal information." |

Notes:

* Steam's games rule says "within two weeks of purchase". The `days of purchase` hint matches the
  DLC and Steam Wallet sentences, which say fourteen days. A stricter watch could add a clause with
  hint `weeks of purchase` and unit `week`.
* Steam's HTML changes a little between requests (36,810 vs 36,714 bytes ten minutes apart:
  session and asset tokens). That has no effect, because the wording fingerprint only covers the
  sentences around material hints.
* GitHub's page is 367 KB of HTML and about 49,000 characters of text. The model never sees all of
  it, only the sentences that contain the hints (under 6,000 characters in the prompt).

### Why these four

* **One of each kind:** a refund policy, a fee schedule, a terms of service and a privacy policy.
* **Every clause type and parser:** number words ("fourteen", "two"), `thirty (30)`, `30 days'`
  with an HTML-entity apostrophe, percentages and a `$` amount in one sentence, an enum with
  irrelevant hint sentences, a negated boolean, a boolean decided by absence, and a boolean stated
  three times.
* **Server-rendered.** The text is in the HTML.

## Rejected

| Page | Why |
|---|---|
| `https://www.airbnb.com/help/article/2908` (refund policy) | **JavaScript-rendered**: 469 KB of HTML but only about 1,200 characters of text outside scripts (a sign-in shell). A validator's `GET` sees no policy. |
| `https://www.craigslist.org/about/terms.of.use` | Plain HTML with good clauses (California law, $100 liability cap, fees non-refundable), but its terms forbid automated access ("robots, spiders, scripts …"). Left out for that reason. |
| `https://www.etsy.com/legal/fees/`, `https://www.kickstarter.com/help/fees`, `https://www.gog.com/en/support/refunds` | HTTP 403 to a plain `GET` (bot protection). |
| `https://www.uber.com/legal/en/document/?name=general-terms-of-use…` | HTTP 406. |
| `https://stripe.com/pricing` | Server-rendered (2.9% + 30¢ is in the HTML), but it's 986 KB and every fee line repeats the same "per successful transaction" wording, so a hint can't pick out one clause. Possible with longer hints; not used. |
| `https://www.lemonsqueezy.com/pricing` | Mixes its own fee with competitors' fee ranges in the same sentences ("+ 2.9% - 12% + 50¢"), so consistency checks would reject most hints. |
