# Demo data

Fills the database with a small plant community, so the feed, profiles, statistics dashboard,
lists and inbox have something to show. The activity is spread from the project start (2026-10-07)
until the moment the script runs. It comes in two waves: `seed.py run` builds the first one,
and `seed_more.py` adds a second one on top without changing what is there.

| What | About |
|---|---|
| Users | 35 (`@demo.uplants.test`): 20 in the first wave, 15 newcomers in the second, each with a bio, interests and a join date |
| Posts | ~155: 74 photo posts (some *live*, with GPS and sensor data) and 82 text posts, in all 8 categories |
| Interactions | ~1,150 comments, ~1,550 likes/dislikes, ~1,150 ratings, ~7,300 views (some by visitors) |
| Social | ~300 follows, 18 conversations, ~65 shared posts, ~60 favourite lists |
| Notifications | Created by the database triggers, dated at the event that caused them |

Counters and notifications come from the triggers, exactly as with real use.

## Log in as a demo user

Any username from `seed_content.py` with the password `UPlantsDemo2026!`. Good ones for a demo:
`inesplants` (most followers), `marta.greenhouse` (most posts) and `joao_cactos`.

## Run it

From the repository root, with `.env` filled in:

```bash
set -a; . ./.env; set +a
python3 database/seed/fetch_photos.py /tmp/uplants-photos       # downloads the photos + credits
python3 database/seed/seed.py run /tmp/uplants-photos           # refuses if demo data exists

python3 database/seed/fetch_photos.py /tmp/uplants-photos-2 --more
python3 database/seed/seed_more.py /tmp/uplants-photos-2        # second wave; refuses if it already exists

python3 database/seed/seed.py clean                             # removes demo users, files and data (both waves)
```

`clean` deletes the demo users from Supabase Auth. Their profiles, posts, comments, messages, and so on
go with them (`ON DELETE CASCADE`), and their photos are removed from Storage. Real accounts are not touched.

If `run` or `seed_more.py` fails half-way, it cleans up after itself.

## Files

| File | What it has |
|---|---|
| `seed_content.py` | The hand-written content: users, post texts, comments, conversations |
| `seed.py` | Builds the timeline and inserts it in one transaction |
| `seed_content_more.py` | The second wave's content: 15 newcomers, their posts, comments and conversations |
| `seed_more.py` | Adds the second wave: newcomers post and interact with everyone, the community follows them back |
| `fetch_photos.py` | Downloads freely licensed photos from Wikimedia Commons |
| `CREDITS.md` | Author and licence of every photo (required by CC BY / BY-SA) |
