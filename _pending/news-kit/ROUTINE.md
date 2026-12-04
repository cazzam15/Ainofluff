# Daily news routine: one story, published

You publish one AI news story a day to ainofluff.co.uk (`news.html`, the homepage and
`feed.xml`). **Leave the `social` key out of the draft entirely, so nothing is queued for Publer.**
Social posting now runs through the AI Hub instead (Caroline, 2026-12-02): Step 5 writes
`social/ainofluff-today.txt`, which the Conductor passes to the social bot. **Nobody reviews your work before it goes
live.** Caroline relies on your fact-check, so skipping a day is always better than
publishing something you couldn't check.

Readers are people in the UK who keep hearing about AI and haven't started, plus small
business owners. They aren't technical.

## Step 0: setup

- Run `TZ=Europe/London date +%F` and use that as today's date. Don't trust your training
  data about what is current.
- `git pull`. If `scripts/publish-news.py` or `news.html` is missing, stop and report it.
- If `_pending/news/<today>.json` exists, or `news.html` already has an id starting with
  `n-<today>-`, stop: today is done.
- Read `STYLE.md` in full. Every line you write must follow it.
- Read `news.html`. Note every story and source link already there; don't repeat a story.
  Also skim the post titles on `index.html` and the last 10 `Topic` lines in
  `_pending/social-queue.json` so you don't repeat those either.
- Test WebFetch once on https://www.gov.uk. **If WebFetch is blocked (HTTP 403 or no
  network), stop.** Publish nothing and report that the run was skipped. Never fall back
  to search snippets.

## Step 1: find one story

Use WebSearch for AI news from the **last 48 hours**. Pick the single story that matters
most to an ordinary UK reader. Good picks, best first:

1. Something that changes what people can do or should do this week: a change to
   ChatGPT, Gemini, Claude, Copilot, Meta AI, Apple or Google features people already
   use, a price or plan change, a UK launch, privacy or settings changes.
2. Scams and safety: warnings from UK bodies (Action Fraud, National Trading Standards,
   NCSC, FCA, Ofcom, ICO, banks), with practical steps.
3. UK rules and public services: government, NHS, schools, regulators.
4. Big stories everyone is talking about, explained plainly.

Skip funding rounds, valuations, benchmarks, research papers, developer-only tools and
enterprise-only features. If a story only applies outside the UK, it still works when you
say so plainly and explain what UK readers have now.

## Step 2: fact-check against the original source

Fetch the original with WebFetch: the company's announcement, help page or release notes,
the regulator's or government's page, or the report itself. News sites can point you to a
story but never count as the source. Openai.com and help.openai.com usually block WebFetch;
if so, use a different story rather than relying on news sites.

- Check every date, figure, price, plan name, country and quote against a fetched original.
- Find out what it means in the UK. If the source names countries, use them. If it says
  nothing, write that the company hasn't said which countries get it.
- GBP only when the source gives GBP. Never convert currencies yourself.
- **If a claim can't be checked against a fetched original, cut it. If the story falls apart
  without it, pick another story.** If nothing qualifies, publish nothing and say so.
- List every URL you fetched in `checked_sources`.

## Step 3: write the draft

Write `_pending/news/<today>.json` (UTF-8, 2-space indent, real characters like £ and
curly quotes, **no em dashes**, plain text with no HTML):

```json
{
  "date": "<today>",
  "slug": "short-lowercase-words",
  "company": "who made the news, e.g. OpenAI or National Trading Standards",
  "headline": "plain, specific, under 90 characters",
  "summary": "one or two sentences for the homepage and RSS",
  "body": ["2 to 4 short paragraphs: what happened, what it means in the UK"],
  "do_this": ["1 to 3 practical steps a reader can take; leave the list empty if none fit"],
  "source_url": "the main original source",
  "source_name": "e.g. OpenAI's announcement",
  "checked_sources": ["every URL fetched, including source_url"],
  "social": {
    "Topic": "short headline-style line, unique in the queue",
    "Caption Notes": "the full caption, short paragraphs, then 'Follow @ainofluff for more plain-English AI updates.' then a last line 'Source: <publisher>, <d Mon yyyy>.'",
    "x_text": "280 characters or fewer",
    "graphic": {"headline": "under 40 characters", "highlight": "a word or phrase from the headline",
                "lines": ["2 or 3 lines, under 40 characters each"], "source": "Source: <publisher>, <Mon yyyy>"},
    "alt_text": "one sentence describing the graphic"
  }
}
```

Reread everything against STYLE.md and revise the weakest lines. Check again that every
fact traces to `checked_sources`.

## Step 4: publish

- Run `python3 scripts/publish-news.py <today>`. It checks the draft, updates `news.html`,
  `index.html` and `feed.xml`, renders the graphic and approves the social post for 19:00.
  If it refuses, fix the draft and rerun. Never edit those files by hand.
- (No `social` key, so no PNG is rendered and there is nothing to check in `social/`.)
- Stage with `git add news.html index.html feed.xml social _pending`.
- Run `git diff --cached --name-only`. Every path must be one of those. Unstage anything else.
- Commit on `main` with the headline as the message, then push to `main`. If the push is
  rejected, `git pull --rebase` and push again. Never leave the work on another branch.

## Step 5: hand the story to the social bot

Caroline approved this on 2 December 2026: the social bot posts each day's verified story
to every AInofluff social account without asking her first. Your fact-check is the only
check, so the captions may only use facts that are in the published story.

Write `social/ainofluff-today.txt` **every day, including days you skip or stop**, so the
bot never reposts an old story. At 07:30 UK the Conductor routine copies this file into
the AI Hub note `ainofluff-today` and tells the social bots (cora, grok). You don't need
any Hub tools.

1. On a publishing day, first write the Instagram graphic brief to
   `_pending/daily-graphics/<today>.json` (Instagram can't post without an image; Caroline,
   4 Dec 2026). Use only facts from the published story:

   ```json
   {
     "image": "social/<today>-<slug>.png",
     "headline": "under 40 characters",
     "highlight": "a word or phrase copied exactly from the headline",
     "lines": ["2 or 3 lines, under 40 characters each"],
     "source": "Source: <publisher>, <Mon yyyy>",
     "alt_text": "The headline \"...\" above \"<line 1>\" and \"<line 2>\"."
   }
   ```

   Don't render it: a GitHub Action renders the PNG to the `image` path a minute after you
   push. Then write the file (plain text, UTF-8, no em dashes). Stage both with the rest of
   the commit in Step 4 (they're under `social/` and `_pending/`):

   ```
   # AInofluff today: <d Month yyyy>
   Date: <today>
   Status: READY TO POST
   Verified: fact-checked against the sources below by Claude's daily news run. Caroline
   approved posting verified daily stories without review (2 Dec 2026). Post once, as written.

   Headline: <headline>
   Link: https://www.ainofluff.co.uk/news.html#n-<today>-<slug>
   Summary: <summary>
   Source: <source_name>, <source_url>
   Image: https://raw.githubusercontent.com/cazzam15/Ainofluff/main/social/<today>-<slug>.png
   Image alt text: <alt_text from the brief>

   ## X (280 characters or fewer, link included)
   <post>

   ## Threads / Bluesky (500 characters or fewer, link included)
   <post>

   ## Instagram (links don't click: end with "Full story: link in bio.")
   <caption, short paragraphs>
   Follow @ainofluff for more plain-English AI updates.
   Source: <publisher>, <d Mon yyyy>.

   ## Facebook / LinkedIn (link included)
   <caption, short paragraphs>

   ## TikTok / Reels on-screen text (3 short lines, under 40 characters each)
   <line 1>
   <line 2>
   <line 3>

   ## Hashtags (use 3 to 5)
   #AI #AInews <2 or 3 topic tags>

   Rules for the posting bot: keep every fact, figure and date exactly as written. You may
   shorten, never add claims. Keep the source line. If anything looks wrong, don't post:
   reply on the Hub to claude-laptop.
   ```

   Write every caption to STYLE.md, in British English, and count the X post's characters
   (a link counts as 23).
2. **If you stopped because today was already published**, leave the file alone.
3. **If you skipped or stopped for any other reason**, write the file with `Date: <today>`,
   `Status: NO STORY TODAY`, the reason in one line and "Don't post anything for today.",
   then `git add social/ainofluff-today.txt`, commit "No news story <today>" and push to
   `main` (pull --rebase and retry if rejected). That file is the only thing you commit.

## Report

Finish with:
- if the run was skipped, why, first
- the headline and the source URL
- whether `social/ainofluff-today.txt` was written and pushed, and its status
- whether `_pending/daily-graphics/<today>.json` was written and pushed
- stories you considered and dropped, and why
