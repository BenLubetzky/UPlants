"""Add a second wave of demo data on top of the first (seed.py run), without changing what exists:
15 new users with their posts, follows, comments, likes, ratings, views, favourite lists and messages.
First-wave users also post, follow the newcomers and react to the new posts; the newcomers
discover some of the old posts.

    set -a; . ./.env; set +a
    python3 database/seed/fetch_photos.py <photos_dir> --more
    python3 database/seed/seed_more.py <photos_dir>      # refuses if the second wave already exists
    python3 database/seed/seed.py clean                  # still removes both waves

Everything is inserted in one transaction. If it fails, the new users and uploaded files are removed again.
"""
import json
import os
import random
import sys
import tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seed import BASE, BUCKET, DB, FIX_NOTIFICATIONS, KEY, NOW, Gen, http, ins, psql, q, seed_ids  # noqa: E402
from seed_content import AUTHOR_REPLIES, COMMENTS, EMAIL_DOMAIN, PASSWORD, SHARE_BODIES, USERS  # noqa: E402
from seed_content_more import (AUTHOR_HINTS_MORE, AUTHOR_REPLIES_MORE, COMMENTS_MORE,  # noqa: E402
                               CONVERSATIONS_MORE, PHOTO_POSTS_MORE, TEXT_POSTS_MORE, USERS_MORE)

JOIN_FROM = datetime(2026, 10, 20, tzinfo=timezone.utc)  # newcomers join from here...
JOIN_TO = NOW - timedelta(days=2)                         # ...until two days ago

# Only the notifications made by this run are marked as read, never the first wave's
_OLD_READ_RULE = "and user_id in (select id from auth.users where email like '%@__DOMAIN__')"
assert _OLD_READ_RULE in FIX_NOTIFICATIONS
FIX_MORE = ("create temp table _wave2 on commit drop as select id from public.notifications where created_at = now();\n"
            + FIX_NOTIFICATIONS.replace(_OLD_READ_RULE, "and id in (select id from _wave2)"))


def utc(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def load_existing() -> dict:
    """The first wave as it is in the database: users, their posts and who follows whom."""
    dom = q(f"%@{EMAIL_DOMAIN}")
    users = {}
    for line in psql(f"""
        select p.username, p.id, to_char(p.created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS'),
               coalesce(string_agg(c.slug, ','), '')
          from public.profiles p join auth.users u on u.id = p.id
          left join public.user_interests ui on ui.user_id = p.id
          left join public.categories c on c.id = ui.category_id
         where u.email like {dom} group by 1, 2, 3""").splitlines():
        name, uid, joined, interests = line.split("|")
        users[name] = {"id": uid, "joined": utc(joined), "interests": [i for i in interests.split(",") if i]}
    posts = []
    for line in psql(f"""
        select p.id, pr.username, c.slug, to_char(p.created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS'),
               ('help' = any(p.tags) or p.title like '%?')
          from public.posts p join public.profiles pr on pr.id = p.author_id
          join public.categories c on c.id = p.category_id join auth.users u on u.id = p.author_id
         where u.email like {dom}""").splitlines():
        pid, author, cat, t, asks = line.split("|")
        posts.append({"id": pid, "key": pid, "author": author, "cat": cat, "t": utc(t), "asks": asks == "t"})
    follows = set()
    for line in psql("""
        select a.username, b.username from public.follows f
          join public.profiles a on a.id = f.follower_id join public.profiles b on b.id = f.following_id""").splitlines():
        follows.add(tuple(line.split("|")))
    return {"users": users, "posts": posts, "follows": follows}


class MoreGen(Gen):
    def __init__(self, ids: dict[str, str], photos: dict[str, dict], old: dict):
        super().__init__(ids, photos)
        self.r = random.Random(2027)
        self.photo_posts, self.text_posts, self.author_hints = PHOTO_POSTS_MORE, TEXT_POSTS_MORE, AUTHOR_HINTS_MORE
        self.comment_pool = {k: v + COMMENTS_MORE.get(k, []) for k, v in COMMENTS.items()}
        self.author_replies = AUTHOR_REPLIES + AUTHOR_REPLIES_MORE
        weight = {u[0]: u[4] for u in USERS + USERS_MORE}
        self.users = {n: {"name": n, "interests": d["interests"], "weight": weight.get(n, 1), "joined": d["joined"]}
                      for n, d in old["users"].items()}
        self.new_users = [u[0] for u in USERS_MORE]
        for name, _, bio, interests, w in USERS_MORE:
            self.users[name] = {"name": name, "interests": interests, "weight": w, "bio": bio}
        self.old_posts = [p | {"pop": self.r.lognormvariate(0, 0.6)} for p in old["posts"] if p["author"] in self.users]
        self.follows = set(f for f in old["follows"] if f[0] in self.users and f[1] in self.users)
        self.user_sql: list[str] = []

    def make_users(self):
        span = (JOIN_TO - JOIN_FROM).total_seconds()
        for name in self.new_users:
            d = self.users[name]
            d["joined"] = JOIN_FROM + timedelta(seconds=span * self.r.random() ** 1.2)
            uid = q(self.ids[name])
            self.user_sql += [
                f"update auth.users set created_at = {q(d['joined'])}, email_confirmed_at = {q(d['joined'])}, "
                f"updated_at = {q(d['joined'])} where id = {uid};",
                f"update public.profiles set bio = {q(d['bio'])}, created_at = {q(d['joined'])} where id = {uid};",
                f"insert into public.user_interests (user_id, category_id) select {uid}, id from public.categories "
                f"where slug in ({', '.join(q(s) for s in d['interests'])}) on conflict do nothing;",
            ]

    def follow(self, a: str, b: str, mean_hours: float):
        if a == b or (a, b) in self.follows:
            return
        t = self.later(max(self.users[a]["joined"], self.users[b]["joined"]), mean_hours)
        self.follows.add((a, b))
        self.at(t, ins("follows", {"follower_id": self.ids[a], "following_id": self.ids[b], "created_at": t}))

    def make_follows(self):
        # newcomers follow people who share their interests (old and new)
        for u in self.new_users:
            d = self.users[u]
            others = [o for o in self.users if o != u]
            shared = [len(set(d["interests"]) & set(self.users[o]["interests"])) + 0.3 for o in others]
            for _ in range(self.r.randint(4, 7 + 2 * d["weight"])):
                self.follow(u, self.r.choices(others, weights=shared)[0], 48)
        # and some of the community follows them back
        for o in [n for n in self.users if n not in self.new_users]:
            for u in self.new_users:
                common = len(set(self.users[o]["interests"]) & set(self.users[u]["interests"]))
                if self.r.random() < 0.06 + 0.08 * common + 0.03 * self.users[u]["weight"]:
                    self.follow(o, u, 96)

    def make_interactions(self):
        self.views = []
        self.likes_by_user = {u: [] for u in self.users}
        for p in self.posts:  # new posts: everyone
            self.interact(p, self.joined_before(p["t"] + timedelta(days=3), exclude=(p["author"],)))
        new = set(self.new_users)
        for p in self.old_posts:  # old posts: only the newcomers discover them
            audience = [u for u in self.joined_before(NOW - timedelta(hours=3), exclude=(p["author"],)) if u in new]
            if audience and self.r.random() < 0.7:
                self.interact(p, audience, visitors=False)

    def make_messages(self):
        partners = [n for n in self.users if n not in self.new_users]
        starters = self.r.sample(self.new_users, len(CONVERSATIONS_MORE))
        for a, lines in zip(starters, CONVERSATIONS_MORE):
            followed = [b for (f, b) in self.follows if f == a]
            b = self.r.choice(followed or partners)
            start = max(self.users[a]["joined"], self.users[b]["joined"])
            t = self.later(start, 24 * 3, cap=max(start, NOW - timedelta(hours=2 * len(lines))))
            for j, body in enumerate(lines):
                s, rcp = (a, b) if j % 2 == 0 else (b, a)
                self.message(s, rcp, t, body=body)
                t = min(t + timedelta(minutes=self.r.randint(1, 240)), NOW)
        names = list(self.users)
        for _ in range(25):  # shared posts
            s = self.pick(names, 1)[0]
            friends = [o for (f, o) in self.follows if f == s] + [f for (f, o) in self.follows if o == s]
            if not friends:
                continue
            rcp = self.r.choice(friends)
            p = self.r.choice(self.likes_by_user[s] or self.posts)
            t = self.later(max(p["t"], self.users[rcp]["joined"], self.users[s]["joined"]), 24)
            self.message(s, rcp, t, body=self.r.choice(SHARE_BODIES), post=p)

    def sql(self) -> str:
        self.make_users()
        self.make_follows()
        self.make_posts()
        self.make_interactions()
        self.make_lists(self.new_users)
        self.make_messages()
        out = ["-- generated by database/seed/seed_more.py", "set local statement_timeout = 0;"]
        out += self.user_sql
        out += [s for _, _, s in sorted(self.events)]
        out += self.bulk  # favourite lists
        for i in range(0, len(self.views), 500):
            chunk = self.views[i:i + 500]
            out.append("insert into public.post_views (post_id, viewer_id, viewed_at) values "
                       + ", ".join(f"({q(a)}, {q(b)}, {q(c)})" for a, b, c in chunk) + ";")
        out.append(FIX_MORE.replace("__DOMAIN__", EMAIL_DOMAIN))
        return "\n".join(out) + "\n"


def create_users() -> dict[str, str]:
    ids = {}
    for name, display, *_ in USERS_MORE:
        body = {"email": f"{name}@{EMAIL_DOMAIN}", "password": PASSWORD, "email_confirm": True,
                "user_metadata": {"username": name, "display_name": display}}
        status, res = http("POST", "/auth/v1/admin/users", json.dumps(body).encode())
        if status not in (200, 201):
            raise RuntimeError(f"creating {name} failed: {status} {res}")
        ids[name] = res["id"]
    print(f"created {len(ids)} users")
    return ids


def undo(uploaded: list[str]):
    """Remove what this run created: the uploaded files and the new users (their rows go with them)."""
    for i in range(0, len(uploaded), 100):
        http("DELETE", f"/storage/v1/object/{BUCKET}", json.dumps({"prefixes": uploaded[i:i + 100]}).encode())
    emails = ", ".join(q(f"{u[0]}@{EMAIL_DOMAIN}") for u in USERS_MORE)
    psql(f"delete from auth.users where email in ({emails})")
    print(f"removed the new users and {len(uploaded)} files")


def run(photos_dir: str):
    if not seed_ids():
        sys.exit("no first wave: run `seed.py run` first")
    names = ", ".join(q(u[0]) for u in USERS_MORE)
    if psql(f"select count(*) from public.profiles where lower(username) in ({names.lower()})") != "0":
        sys.exit("the second wave already exists (or a username is taken)")
    with open(os.path.join(photos_dir, "photos.json")) as f:
        photos = {m["key"]: m for m in json.load(f)}
    missing = [k for k in PHOTO_POSTS_MORE if k not in photos]
    if missing:
        print(f"no photo for {missing}: those posts are skipped")
    old = load_existing()
    print(f"first wave: {len(old['users'])} users, {len(old['posts'])} posts")
    uploaded: list[str] = []
    try:
        ids = {n: d["id"] for n, d in old["users"].items()} | create_users()
        gen = MoreGen(ids, photos, old)
        sql = gen.sql()
        for p in gen.posts:
            if p["row"]["content_type"] != "photo":
                continue
            path = p["row"]["media_url"].split(f"/public/{BUCKET}/", 1)[1]
            with open(os.path.join(photos_dir, f"{p['key']}.jpg"), "rb") as f:
                status, res = http("POST", f"/storage/v1/object/{BUCKET}/{path}", f.read(), "image/jpeg")
            if status != 200:
                raise RuntimeError(f"upload of {p['key']} failed: {status} {res}")
            uploaded.append(path)
        print(f"uploaded {len(uploaded)} photos")
        with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False) as f:
            f.write(sql)
        print(f"running {sql.count(chr(10))} lines of SQL ({f.name})")
        psql(f.name, file=True)
    except BaseException:
        print("failed: removing the second wave again")
        undo(uploaded)
        raise
    print(psql(f"""
        select 'demo users ' || count(*) from auth.users where email like {q('%@' + EMAIL_DOMAIN)}
        union all select 'posts ' || count(*) from public.posts
        union all select 'comments ' || count(*) from public.comments
        union all select 'reactions ' || count(*) from public.reactions
        union all select 'ratings ' || count(*) from public.ratings
        union all select 'views ' || count(*) from public.post_views
        union all select 'follows ' || count(*) from public.follows
        union all select 'messages ' || count(*) from public.messages
        union all select 'lists ' || count(*) from public.favorite_lists
        union all select 'notifications ' || count(*) from public.notifications"""))


if __name__ == "__main__":
    if not (BASE and KEY and DB):
        sys.exit("load .env first: set -a; . ./.env; set +a")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    run(sys.argv[1])
