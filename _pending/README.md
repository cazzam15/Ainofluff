# _pending: staging area for the AI news automation

Nothing in this folder is published. The leading underscore means GitHub Pages
(Jekyll) excludes the whole directory from the built site, so these files are not
reachable at ainofluff.co.uk. They ARE visible in the public GitHub repo.

## Daily news: published automatically

Since 6 October 2026 the daily news routine (cloud, 06:00 UTC, so 07:00 UK in summer and
06:00 in winter) follows `news-kit/ROUTINE.md`. It picks one story, fact-checks it against
the original source and writes `news/<date>.json`. Then it runs

```
python3 scripts/publish-news.py <date>
```

That puts the story at the top of `news.html`, in the "Today's AI news" slot on the
homepage and in `feed.xml`. It also adds the social post to the queue, renders the graphic
and approves it for 19:00 that day. Nobody reviews it first. The JSON stays in `news/` as
the record of sources.

You still bulk-import into Publer yourself: run `scripts/queue-to-publer.py` whenever
suits. Posts whose time has passed move to the next free day at 19:00.

To take a story down, delete its `<article>` from `news.html`, its `<item>` from
`feed.xml`, and the homepage block if it's today's, then commit and push.

## Daily Instagram image

Instagram needs an image, so on publishing days the news routine also writes
`daily-graphics/<date>.json`. The GitHub Action `render-daily-graphic.yml` renders it with
`graphics-kit` to `social/<date>-<slug>.png` and commits it. `social/ainofluff-today.txt`
links to that PNG (`Image:` and `Image alt text:` lines). To render one by hand:

```
python3 _pending/graphics-kit/render.py --brief _pending/daily-graphics/<date>.json social/<date>-<slug>.png
```

## The flow: hold → approve → Publer

1. **Hold.** The news routine (cloud, Mondays 07:00 UTC) researches AI news,
   fact-checks each story against its original source, and appends up to 3 posts
   to `social-queue.json` with `"Status": "hold"`. For each one it renders a
   graphic to `_pending/graphics/<id>.png` and commits to `main`. It never
   writes outside `_pending/`.
2. **Review.** Pull, then read each held post: caption, `x_text`, graphic and
   `checked_sources`. Edit anything you want to change in place. To redo a
   graphic after editing its `graphic` brief:

   ```
   python3 _pending/graphics-kit/render.py <id>
   ```

   To reject a post, delete it from the queue and delete its PNG.
3. **Approve.** Pick a posting time and run:

   ```
   python3 scripts/approve.py <id> "YYYY-MM-DD HH:MM"
   ```

   This moves the graphic into `social/`, sets `Status` to `"publer"`, fills in
   `Date` and `media`. It refuses posts that aren't on hold, times in the past,
   and posts missing a caption, alt text or graphic.
4. **Push.** Run through `DEPLOY.md`, then commit and push. Wait until
   `https://www.ainofluff.co.uk/social/<id>.png` loads, because Publer fetches
   the image from the live site.
5. **Export.** Run `python3 scripts/queue-to-publer.py`. It writes
   `exports/publer-fb-ig.csv` for every approved post not yet exported and
   stamps each with `exported_at`. Bulk-import the CSV into Publer, then commit
   the queue so the stamps stick.

Held posts you leave alone are pruned by the routine 14 days after their
`added` date, along with their graphic. It never touches approved or exported
posts.

## social-queue.json

A JSON array, UTF-8, 2-space indent. A post as the routine writes it:

```json
{
  "id": "2026-10-05-bank-voice-scam",
  "added": "2026-10-05",
  "Date": "",
  "Platform": "All",
  "Format": "Photo",
  "Content Type": "AI News",
  "Topic": "short headline-style line, unique in the queue",
  "Caption Notes": "the full caption; last line is 'Source: <publisher>, <d Mon yyyy>.'",
  "x_text": "280 characters or fewer (X export is paused, kept for later)",
  "graphic": {"headline": "...", "highlight": "...", "lines": ["...", "..."], "source": "Source: ..."},
  "alt_text": "one sentence describing the graphic",
  "label": "news",
  "source_url": "original source, kept as a record only",
  "checked_sources": ["every URL fetched to check the story"],
  "Status": "hold",
  "Posted At": ""
}
```

`source_url` is not exported: Publer's free plan doesn't allow first comments, so
the CSV's Comment(s) column is always empty. The caption's last line names the
source instead.

`Status` is `"hold"` until approved, then `"publer"`. `approve.py` adds `media`;
`queue-to-publer.py` adds `exported_at`. Older posts use `_sources` instead of
`checked_sources` and have no `id`; the export script doesn't need either.

Carousels and hand-made posts skip the routine and `approve.py`: put the images
in `social/`, set `media` and `alt_text` as matching lists, set `Status` to
`"publer"` and a `Date`, then export as above.

The old Google Sheet sync (Status `"Ready"`, n8n, Telegram approval) is retired.

## graphics-kit/ and graphics/

`graphics-kit/` holds `render.py`, the HTML template and the two fonts. It turns
a post's `graphic` brief into a 1080x1350 PNG in the house style. It needs
Chromium or Chrome on `PATH`, or the `playwright` Python package.

`graphics/` holds rendered PNGs for posts on hold. Only `approve.py` moves them
into `social/`, which is public.

## posts/

Draft blog posts as full `.html` files, matching the structure of the live posts
in `/posts/`. The blog-draft routine that writes them is paused. A draft here is
NOT on the site. Promoting it means:

1. `git mv _pending/posts/<name>.html posts/<name>.html`
2. Add its card to the post grid in `index.html`
3. Add its `<item>` to `feed.xml`

Each draft has a sibling `<name>.sources.md` listing every claim and where it
came from. Check those before promoting. AI news moves fast and gets reported
wrong, and a blog post is public and indexed.

## tools/ and tools-kit/: the New tools page

The tools routine (cloud, Mondays 09:00 UTC) follows `tools-kit/ROUTINE.md`. It
looks for last week's launches in tools UK small businesses use, checks each one
against the company's own announcement, and writes one draft update for
`tools.html`:

- `tools/<date>.html`: one `<section class="update">` block, ready to insert
- `tools/<date>.sources.md`: every claim and the URL that confirms it

To publish: pull, read both files, edit or delete entries in the `.html` draft,
then run

```
python3 scripts/approve-tools.py <date>
```

It inserts the block at the top of the list on `tools.html`, sets "Last updated"
and deletes the draft. It refuses drafts with em dashes, duplicate source links,
or an entry without exactly one source link. Then run through `DEPLOY.md`, commit
and push. To skip a week, delete the draft. The routine never edits `tools.html`.
