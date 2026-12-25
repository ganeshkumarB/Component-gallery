# The server behind "Describe it"

`/describe/` turns a sentence into gallery styles, and a screenshot into the styles closest to it. This folder is its server: a Cloudflare Worker that asks Claude which styles fit. **It is not running yet.** Until it is, the page matches the words people type against the gallery itself, and doesn't offer screenshots.

Claude never writes HTML or CSS. It names styles and proposes values for fields those styles already have; `assemble.js` drops anything else; the page draws the result with the gallery's own files.

## Which services it needs

| Service | What for | Cost |
|---|---|---|
| Claude API (Anthropic) | Choosing the styles, reading screenshots | Paid, by use: below |
| Cloudflare Workers, free plan | Running this folder and keeping the limits (one Durable Object) | Free up to 100,000 requests a day |

## What it costs

Estimates from the size of the prompts and the prices of December 2026, not yet measured with a real key. The list of styles is sent with every request; Claude keeps it ready for five minutes, so a request soon after another costs much less than one after a quiet spell.

| Model (`MODEL`) | A description, after a quiet spell | Soon after another | A screenshot | What $5 a month covers |
|---|---|---|---|---|
| `claude-opus-5-6` (set now) | about 14¢ | about 5¢ | 2–11¢ | 35 to 100 descriptions |
| `claude-sonnet-5-6` | about 7¢ | about 2¢ | 1–6¢ | 70 to 200 |
| `claude-haiku-5-5` | under 1¢ | under 1¢ | under 1¢ | over 1,000 |

Compare them on some twenty real requests before choosing: how well each one picks hasn't been measured.

## How misuse is limited

- **Money:** never more than `DAY_USD` ($1) a day and `MONTH_USD` ($5) a month for everyone together. The most a call could cost is held before it is made, so requests that arrive together can't go past it. Set a monthly limit in the Anthropic console too, as a second lock.
- **Each address:** 4 requests a minute, 15 a day. Addresses are kept only as a hash whose key changes every day.
- **Size:** 300 characters, one picture under 900 KB as sent (the page makes it smaller first).
- **Where from:** only the gallery's own address. This stops other websites, not someone writing their own script; the limits above are what hold then.
- **Switch:** `AI` set to `off` stops every call to Claude.
- **Privacy:** nothing people send is stored or logged here. Anthropic handles it under its own API terms.

Past a limit, the page says so and matches by words instead.

## Switching it on

1. Create a key in the Anthropic console, in a workspace of its own with a monthly spending limit.
2. In this folder: `npm install`, then `npx wrangler deploy` (it asks you to sign in to Cloudflare).
3. `npx wrangler secret put ANTHROPIC_API_KEY`, and paste the key when it asks. It never goes in a file or the browser.
4. Put the address it prints, with a closing slash, into `SITE["ai"]` in `tools/build.py`. Build and publish.

Some company networks block `workers.dev`. There the page falls back to words. An address of your own on this Worker needs a domain whose DNS is at Cloudflare.

## Trying and testing it

```bash
npm test               # after a build; no key, no network, no cost
node dev.mjs           # a stand-in for Claude, for http://localhost:8813/describe/?ai=local
```

A request Claude declines is an error on the page, not a second try with another model: that keeps the cost of a request known.
