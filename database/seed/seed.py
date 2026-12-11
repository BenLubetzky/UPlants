"""Fill the database with demo data: users, posts, comments, likes, ratings, views, follows,
favourite lists and messages, spread from the project start (2026-10-07) until now.

    set -a; . ./.env; set +a                       # SUPABASE_URL, SUPABASE_SECRET_KEY, DATABASE_URL
    python3 database/seed/fetch_photos.py <photos_dir>
    python3 database/seed/seed.py run <photos_dir>  # refuses if demo data already exists
    python3 database/seed/seed.py clean             # removes every demo user, their files and data

Demo users have e-mails @demo.uplants.test and the password in seed_content.PASSWORD.
Everything they own is deleted with them (ON DELETE CASCADE), so `clean` is complete.

Counters and notifications come from the database triggers, exactly as with real use. The triggers
stamp notifications with now(); the last step moves each one to the time of the event behind it.
"""
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seed_content import (AUTHOR_REPLIES, COMMENTS, CONVERSATIONS, DEVICES, EMAIL_DOMAIN, LIST_NAMES,  # noqa: E402
                          PASSWORD, PHOTO_POSTS, PLACES, SHARE_BODIES, TEXT_POSTS, USERS)

BASE = os.environ.get("SUPABASE_URL", "").removesuffix("/").removesuffix("/rest/v1")
KEY = os.environ.get("SUPABASE_SECRET_KEY", "")
DB = os.environ.get("DATABASE_URL", "")
BUCKET = "post-media"
START = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)  # first commit of the project
NOW = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(minutes=20)

# A few posts/conversations only make sense with a given author
AUTHOR_HINTS = {
    "olive": "andre.olival", "Olive harvest done!": "andre.olival", "tomato": "marta.greenhouse",
    "lithops": "joao_cactos", "bonsai": "tiago.bonsai", "Bonsai wiring basics": "tiago.bonsai",
    "Neem oil: how I use it": "lucas.bugs", "orchid": "leonor_orquideas", "camellia": "filipe.roses",
    "monstera": "ana.monstera", "No-dig bed, year one results": "rui.horta", "spider_mite": "lucas.bugs",
}
CONV_TARGET = {0: ("post", "pilea"), 2: ("post", "monstera"), 4: ("user", "lucas.bugs"),
               5: ("user", "mariana_cuida"), 6: ("post", "Olive harvest done!"), 9: ("post", "orchid"),
               11: ("post", "bonsai")}


# --- plumbing -------------------------------------------------------------------------------------

def http(method: str, path: str, body: bytes | None = None, ctype: str = "application/json", extra=None):
    headers = {"apikey": KEY, "Authorization": f"Bearer {KEY}", "Content-Type": ctype, **(extra or {})}
    req = urllib.request.Request(BASE + path, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def psql(sql: str, *, file: bool = False) -> str:
    args = ["psql", DB, "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1"]
    args += ["-1", "-f", sql] if file else ["-c", sql]
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def q(v) -> str:
    """SQL literal."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, datetime):
        return f"'{v.isoformat()}'::timestamptz"
    if isinstance(v, list):
        return "array[" + ",".join(q(x) for x in v) + "]::text[]"
    if isinstance(v, dict):
        return q(json.dumps(v)) + "::jsonb"
    return "'" + str(v).replace("'", "''") + "'"


def ins(table: str, row: dict) -> str:
    return f"insert into public.{table} ({', '.join(row)}) values ({', '.join(q(v) for v in row.values())});"


def seed_ids() -> list[str]:
    out = psql(f"select id from auth.users where email like '%@{EMAIL_DOMAIN}'")
    return out.split() if out else []


# --- data generation ------------------------------------------------------------------------------

class Gen:
    def __init__(self, ids: dict[str, str], photos: dict[str, dict]):
        self.r = random.Random(2026)
        self.ids = ids
        self.photos = photos
        self.users = {u[0]: {"name": u[0], "interests": u[3], "weight": u[4]} for u in USERS}
        self.events: list[tuple[datetime, int, str]] = []  # (time, seq, sql): inserted in time order
        self.bulk: list[str] = []
        self.seq = 0
        self.posts: list[dict] = []
        # content; seed_more.py swaps in the second wave
        self.photo_posts, self.text_posts, self.author_hints = PHOTO_POSTS, TEXT_POSTS, AUTHOR_HINTS
        self.comment_pool, self.author_replies = COMMENTS, AUTHOR_REPLIES

    def uid(self) -> str:
        return str(uuid.UUID(int=self.r.getrandbits(128), version=4))

    def at(self, t: datetime, sql: str):
        self.seq += 1
        self.events.append((t, self.seq, sql))

    def later(self, t: datetime, mean_hours: float, cap: datetime = None) -> datetime:
        """A random moment after t (exponential, mean_hours); never after cap, without piling up on it."""
        cap = cap or NOW
        if t >= cap:
            return cap
        out = t + timedelta(hours=self.r.expovariate(1 / mean_hours)) + timedelta(minutes=self.r.randint(1, 30))
        return out if out <= cap else t + (cap - t) * self.r.random()

    def joined_before(self, t: datetime, exclude=()) -> list[str]:
        return [u for u, d in self.users.items() if d["joined"] < t and u not in exclude]

    def pick(self, names: list[str], k: int) -> list[str]:
        """k distinct users, favouring the more active ones."""
        pool, out = list(names), []
        while pool and len(out) < k:
            u = self.r.choices(pool, weights=[self.users[n]["weight"] for n in pool])[0]
            pool.remove(u)
            out.append(u)
        return out

    # people
    def make_users(self):
        span = (datetime(2026, 11, 22, tzinfo=timezone.utc) - START).total_seconds()
        for i, (name, _, bio, _, _) in enumerate(USERS):
            # the first 6 are the early community, the rest arrive over time
            frac = self.r.uniform(0, 0.08) if i < 6 else self.r.uniform(0.05, 1) ** 1.3
            joined = START + timedelta(seconds=span * frac, minutes=self.r.randint(0, 600))
            self.users[name]["joined"] = joined
            self.users[name]["bio"] = bio
        for name, d in self.users.items():
            self.bulk.append(
                f"update auth.users set created_at = {q(d['joined'])}, email_confirmed_at = {q(d['joined'])}, "
                f"updated_at = {q(d['joined'])} where id = {q(self.ids[name])};")
            self.bulk.append(
                f"update public.profiles set bio = {q(d['bio'])}, created_at = {q(d['joined'])} where id = {q(self.ids[name])};")
            cats = ", ".join(q(s) for s in d["interests"])
            self.bulk.append(
                f"insert into public.user_interests (user_id, category_id) select {q(self.ids[name])}, id "
                f"from public.categories where slug in ({cats}) on conflict do nothing;")

    def make_follows(self):
        self.follows = set()
        for u, d in self.users.items():
            others = [o for o in self.users if o != u]
            shared = [len(set(d["interests"]) & set(self.users[o]["interests"])) + 0.3 for o in others]
            n = self.r.randint(3, 6 + 2 * d["weight"])
            chosen = set()
            while len(chosen) < min(n, len(others)):
                chosen.add(self.r.choices(others, weights=shared)[0])
            for o in chosen:
                t = self.later(max(d["joined"], self.users[o]["joined"]), 72)
                self.follows.add((u, o))
                self.at(t, ins("follows", {"follower_id": self.ids[u], "following_id": self.ids[o], "created_at": t}))

    # posts
    def post_time(self) -> datetime:
        return START + (NOW - START) * (self.r.random() ** 0.75) + timedelta(hours=self.r.randint(8, 20))

    def make_posts(self):
        specs = [("photo", key, info) for key, info in self.photos.items() if key in self.photo_posts]
        specs += [("text", t[1], t) for t in self.text_posts]
        for kind, key, info in specs:
            cat = info["category"] if kind == "photo" else info[0]
            t = min(self.post_time(), NOW - timedelta(hours=1))
            author = self.author_hints.get(key)
            if not author:
                fans = [u for u, d in self.users.items() if cat in d["interests"]] or list(self.users)
                author = self.pick(fans, 1)[0]
            if self.users[author]["joined"] > t:
                t = min(self.users[author]["joined"] + timedelta(hours=self.r.randint(5, 120)), NOW - timedelta(hours=1))
            pid = self.uid()
            row = {"id": pid, "author_id": self.ids[author], "created_at": t, "updated_at": t}
            row["category_id"] = f"__cat:{cat}"
            if kind == "photo":
                title, desc, tags, live = self.photo_posts[key]
                row |= {"content_type": "photo", "source": "live" if live else "upload", "title": title,
                        "description": desc, "plant_species": info["species"], "tags": tags,
                        "media_url": f"{BASE}/storage/v1/object/public/{BUCKET}/{self.ids[author]}/{pid}.jpg"}
                if live:
                    place, lat, lon = self.r.choice(PLACES)
                    outdoor = cat not in ("houseplants",)
                    row |= {"latitude": round(lat + self.r.uniform(-0.004, 0.004), 6),
                            "longitude": round(lon + self.r.uniform(-0.004, 0.004), 6), "location_name": place,
                            "sensor_data": self.sensors(outdoor)}
            else:
                _, title, desc, tags = info
                row |= {"content_type": "text", "source": "upload", "title": title, "description": desc,
                        "plant_species": None, "tags": tags}
            asks = "help" in row["tags"] or row["title"].endswith("?")
            post = {"id": pid, "key": key, "author": author, "cat": cat, "t": t, "asks": asks,
                    "pop": self.r.lognormvariate(0, 0.6) * (1.3 if kind == "photo" else 1.0), "row": row}
            self.posts.append(post)
        self.posts.sort(key=lambda p: p["t"])
        for p in self.posts:
            cols = dict(p["row"])
            cat = cols.pop("category_id").split(":", 1)[1]
            names = ", ".join(cols) + ", category_id"
            vals = ", ".join(q(v) for v in cols.values())
            self.at(p["t"], f"insert into public.posts ({names}) select {vals}, id from public.categories where slug = {q(cat)};")

    def sensors(self, outdoor: bool) -> dict:
        r = self.r
        return {
            "accelerometer": [round(r.uniform(-0.6, 0.6), 2), round(r.uniform(2.5, 6.5), 2), round(r.uniform(7.2, 9.1), 2)],
            "gyroscope": [round(r.uniform(-0.05, 0.05), 2) for _ in range(3)],
            "light_lux": round(r.uniform(1800, 32000) if outdoor else r.uniform(120, 900), 2),
            "pressure_hpa": round(r.uniform(1008, 1026), 2),
            "device": r.choice(DEVICES),
        }

    # interactions
    def make_interactions(self):
        self.views = []
        self.likes_by_user: dict[str, list[dict]] = {u: [] for u in self.users}
        for p in self.posts:
            self.interact(p, self.joined_before(p["t"] + timedelta(days=3), exclude=(p["author"],)))

    def interact(self, p: dict, audience: list[str], visitors: bool = True):
        """Views, likes, ratings and comments on post p from some of the audience (and visitors' views)."""
        age_days = (NOW - p["t"]).total_seconds() / 86400
        reach = min(1.0, 0.25 + 0.35 * p["pop"]) * min(1.0, 0.4 + age_days / 10)
        viewers = self.pick(audience, max(1, round(len(audience) * reach)))
        mean_h = 30 if not p["asks"] else 12
        quality = min(1.0, 0.45 + 0.25 * p["pop"])
        for u in viewers:
            tv = self.later(max(p["t"], self.users[u]["joined"]), mean_h)
            self.view(p, u, tv)
            if self.r.random() < 0.3:
                self.view(p, u, self.later(tv, 48))
            action_t = tv + timedelta(minutes=self.r.randint(1, 8))
            if action_t > NOW:
                continue
            if self.r.random() < 0.65 * quality:
                self.at(action_t, ins("reactions", {"post_id": p["id"], "user_id": self.ids[u], "value": 1, "created_at": action_t}))
                self.likes_by_user[u].append(p)
            elif self.r.random() < 0.06:
                self.at(action_t, ins("reactions", {"post_id": p["id"], "user_id": self.ids[u], "value": -1, "created_at": action_t}))
            if self.r.random() < 0.4:
                stars = self.r.choices([0, 1, 2, 3, 4, 5], weights=[1, 1, 3, 10, 30 * quality, 40 * quality ** 2])[0]
                t2 = action_t + timedelta(seconds=self.r.randint(5, 90))
                self.at(t2, ins("ratings", {"post_id": p["id"], "user_id": self.ids[u], "stars": stars,
                                            "created_at": t2, "updated_at": t2}))
        # visitors and repeat views without an account
        for _ in range(0 if not visitors else round(p["pop"] * self.r.randint(8, 30) * min(1.0, 0.3 + age_days / 14))):
            self.views.append((p["id"], None, self.later(p["t"], 60)))
        self.comments(p, viewers)

    def view(self, p: dict, u: str, t: datetime):
        self.views.append((p["id"], self.ids[u], t))

    def comments(self, p: dict, viewers: list[str]):
        n = min(len(viewers), self.r.randint(0, 3) + round(p["pop"] * (3 if p["asks"] else 1.5)))
        c = self.comment_pool
        pool = c[p["cat"]] * 2 + c["_any"]
        if p["asks"]:
            pool = c[p["cat"]] * 3 + c["care-tips"] + c["_any"][10:]
        used = set()
        for u in self.r.sample(viewers, n):
            body = self.r.choice([c for c in pool if c not in used] or pool)
            used.add(body)
            t = self.later(max(p["t"], self.users[u]["joined"]), 20)
            self.at(t, ins("comments", {"post_id": p["id"], "author_id": self.ids[u], "body": body, "created_at": t}))
            if self.r.random() < 0.4 and t < NOW - timedelta(hours=1):
                tr = self.later(t, 6)
                self.at(tr, ins("comments", {"post_id": p["id"], "author_id": self.ids[p["author"]],
                                             "body": self.r.choice(self.author_replies), "created_at": tr}))

    # favourites
    def make_lists(self, users=None):
        for u in users or list(self.users):
            d = self.users[u]
            names = self.r.sample(LIST_NAMES, self.r.randint(1, 1 + d["weight"]))
            liked = self.likes_by_user[u]
            for name in names:
                lid = self.uid()
                tl = self.later(d["joined"], 24 * 10)
                self.bulk.append(ins("favorite_lists", {"id": lid, "owner_id": self.ids[u], "name": name,
                                                        "is_public": self.r.random() < 0.55, "created_at": tl}))
                cands = [p for p in liked if p["cat"] in d["interests"]] or liked
                for p in self.r.sample(cands, min(len(cands), self.r.randint(2, 7))):
                    ta = max(tl, p["t"]) + timedelta(minutes=self.r.randint(2, 600))
                    if ta < NOW:
                        self.bulk.append(ins("favorite_list_items", {"list_id": lid, "post_id": p["id"], "added_at": ta})
                                         .replace(");", ") on conflict do nothing;"))

    # messages
    def make_messages(self):
        by_key = {p["key"]: p for p in self.posts}
        names = list(self.users)
        for i, lines in enumerate(CONVERSATIONS):
            kind, ref = CONV_TARGET.get(i, (None, None))
            b = by_key[ref]["author"] if kind == "post" and ref in by_key else ref if kind == "user" else None
            if b is None:
                b = sorted(names, key=lambda n: self.users[n]["joined"])[-1] if i == 8 else self.r.choice(names)
            a = self.r.choice([n for n in names if n != b])
            start = max(self.users[a]["joined"], self.users[b]["joined"])
            if kind == "post" and ref in by_key:
                start = max(start, by_key[ref]["t"])
            t = self.later(start, 24 * 4, cap=max(start, NOW - timedelta(hours=2 * len(lines))))
            for j, body in enumerate(lines):
                s, rcp = (a, b) if j % 2 == 0 else (b, a)
                self.message(s, rcp, t, body=body)
                t = min(t + timedelta(minutes=self.r.randint(1, 240)), NOW)
        # shared posts
        for _ in range(40):
            s = self.pick(names, 1)[0]
            friends = [o for (f, o) in self.follows if f == s] + [f for (f, o) in self.follows if o == s]
            if not friends:
                continue
            rcp = self.r.choice(friends)
            liked = self.likes_by_user[s] or self.posts
            p = self.r.choice(liked)
            t = self.later(max(p["t"], self.users[rcp]["joined"], self.users[s]["joined"]), 24)
            self.message(s, rcp, t, body=self.r.choice(SHARE_BODIES), post=p)

    def message(self, s: str, rcp: str, t: datetime, body: str | None, post: dict | None = None):
        read = None
        if t < NOW - timedelta(hours=6) or self.r.random() < 0.5:
            read = min(t + timedelta(minutes=self.r.randint(1, 600)), NOW)
        self.at(t, ins("messages", {"id": self.uid(), "sender_id": self.ids[s], "recipient_id": self.ids[rcp], "body": body,
                                    "shared_post_id": post["id"] if post else None, "read_at": read, "created_at": t}))

    def sql(self) -> str:
        self.make_users()
        self.make_follows()
        self.make_posts()
        self.make_interactions()
        self.make_lists()
        self.make_messages()
        out = ["-- generated by database/seed/seed.py", "set local statement_timeout = 0;"]
        out += self.bulk[: len(self.users) * 3]  # users first: profiles and interests
        out += [s for _, _, s in sorted(self.events)]
        out += self.bulk[len(self.users) * 3:]  # favourite lists (posts exist by now)
        for i in range(0, len(self.views), 500):
            chunk = self.views[i:i + 500]
            out.append("insert into public.post_views (post_id, viewer_id, viewed_at) values "
                       + ", ".join(f"({q(a)}, {q(b)}, {q(c)})" for a, b, c in chunk) + ";")
        out.append(FIX_NOTIFICATIONS.replace("__DOMAIN__", EMAIL_DOMAIN))
        return "\n".join(out) + "\n"


FIX_NOTIFICATIONS = """
-- The triggers stamped every notification with now() (start of this transaction).
-- Move each one to the time of the event that caused it.
update public.notifications n set created_at = p.created_at
  from public.posts p where n.created_at = now() and n.type = 'new_post' and n.post_id = p.id;
update public.notifications n set created_at = f.created_at
  from public.follows f where n.created_at = now() and n.type = 'follow'
   and f.follower_id = n.actor_id and f.following_id = n.user_id;
update public.notifications n set created_at = r.created_at
  from public.reactions r where n.created_at = now() and n.type = 'like'
   and r.post_id = n.post_id and r.user_id = n.actor_id;
update public.notifications n set created_at = r.created_at
  from public.ratings r where n.created_at = now() and n.type = 'rating'
   and r.post_id = n.post_id and r.user_id = n.actor_id;
update public.notifications n set created_at = m.created_at
  from public.messages m where n.created_at = now() and n.type in ('message', 'share') and n.message_id = m.id;
-- comments: the k-th notification from a person on a post = their k-th comment on it
with c as (
  select post_id, author_id, created_at,
         row_number() over (partition by post_id, author_id order by created_at) as k
  from public.comments
), nn as (
  select id, post_id, actor_id, row_number() over (partition by post_id, actor_id order by id) as k
  from public.notifications where created_at = now() and type = 'comment'
)
update public.notifications n set created_at = c.created_at
  from nn join c on c.post_id = nn.post_id and c.author_id = nn.actor_id and c.k = nn.k
 where n.id = nn.id;
-- older ones have been seen already
update public.notifications set is_read = true
 where created_at < now() - interval '2 days'
   and user_id in (select id from auth.users where email like '%@__DOMAIN__');
do $$ begin
  if exists (select 1 from public.notifications where created_at = now()) then
    raise exception 'some notifications were not re-dated';
  end if;
end $$;
"""


# --- commands -------------------------------------------------------------------------------------

def create_users() -> dict[str, str]:
    ids = {}
    for name, display, *_ in USERS:
        body = {"email": f"{name}@{EMAIL_DOMAIN}", "password": PASSWORD, "email_confirm": True,
                "user_metadata": {"username": name, "display_name": display}}
        status, res = http("POST", "/auth/v1/admin/users", json.dumps(body).encode())
        if status not in (200, 201):
            sys.exit(f"creating {name} failed: {status} {res}")
        ids[name] = res["id"]
    print(f"created {len(ids)} users")
    return ids


def upload(gen: Gen, photos_dir: str):
    n = 0
    for p in gen.posts:
        if p["row"]["content_type"] != "photo":
            continue
        path = p["row"]["media_url"].split(f"/public/{BUCKET}/", 1)[1]
        with open(os.path.join(photos_dir, f"{p['key']}.jpg"), "rb") as f:
            status, res = http("POST", f"/storage/v1/object/{BUCKET}/{path}", f.read(), "image/jpeg", {"x-upsert": "true"})
        if status != 200:
            sys.exit(f"upload of {p['key']} failed: {status} {res}")
        n += 1
    print(f"uploaded {n} photos")


def run(photos_dir: str):
    if seed_ids():
        sys.exit("demo users already exist: run `seed.py clean` first")
    with open(os.path.join(photos_dir, "photos.json")) as f:
        photos = {m["key"]: m for m in json.load(f)}
    ids = create_users()
    try:
        gen = Gen(ids, photos)
        sql = gen.sql()
        upload(gen, photos_dir)
        with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False) as f:
            f.write(sql)
        print(f"running {sql.count(chr(10))} lines of SQL ({f.name})")
        psql(f.name, file=True)
    except BaseException:
        print("failed: removing the demo users again")
        clean()
        raise
    print(psql("""
        select 'users ' || count(*) from auth.users where email like '%@""" + EMAIL_DOMAIN + """'
        union all select 'posts ' || count(*) from public.posts
        union all select 'comments ' || count(*) from public.comments
        union all select 'reactions ' || count(*) from public.reactions
        union all select 'ratings ' || count(*) from public.ratings
        union all select 'views ' || count(*) from public.post_views
        union all select 'follows ' || count(*) from public.follows
        union all select 'messages ' || count(*) from public.messages
        union all select 'lists ' || count(*) from public.favorite_lists
        union all select 'notifications ' || count(*) from public.notifications"""))


def clean():
    ids = seed_ids()
    files = []
    for uid in ids:
        out = psql(f"select name from storage.objects where bucket_id = '{BUCKET}' and name like '{uid}/%'")
        files += out.split() if out else []
    for i in range(0, len(files), 100):
        status, res = http("DELETE", f"/storage/v1/object/{BUCKET}", json.dumps({"prefixes": files[i:i + 100]}).encode())
        if status != 200:
            sys.exit(f"deleting files failed: {status} {res}")
    # profiles and everything they own go with the auth user (ON DELETE CASCADE)
    psql(f"delete from auth.users where email like '%@{EMAIL_DOMAIN}'")
    print(f"removed {len(ids)} demo users and {len(files)} files")


if __name__ == "__main__":
    if not (BASE and KEY and DB):
        sys.exit("load .env first: set -a; . ./.env; set +a")
    match sys.argv[1:]:
        case ["run", photos_dir]:
            run(photos_dir)
        case ["clean"]:
            clean()
        case _:
            sys.exit(__doc__)
