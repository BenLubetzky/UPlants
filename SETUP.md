# UPlants – setup guide

Step by step, from an empty machine to the app running on an emulator with demo data:
create the database, start the six services with Docker Compose, fill the database, and run the Android app.

## What you need

| Tool | Used for |
|---|---|
| A [Supabase](https://supabase.com) project (the free plan is enough) | Database (PostgreSQL), sign-up / login (Auth) and media files (Storage) |
| Docker Desktop (with Docker Compose) | Building and running the six microservices |
| Android Studio 2026.2 or later (ships its own JDK) | Building and running the Android app |
| Python 3.10+ and `psql` (PostgreSQL client) | Only for the demo data (step 4) |

## 1. Create the database

1. Create a new Supabase project.
2. Open **SQL Editor** and run the files in [`database/migrations/`](database/migrations/) **in order**, each one
   pasted into the editor and run:
   - `000_schema.sql` creates the tables, types, functions, triggers and indexes (an export of our live database);
   - `001` to `009` add the sign-up trigger, the Storage buckets, the 8 plant categories, the grants for the services
     and the rest. What each one does: [`database/README.md`](database/README.md#applying-the-migrations).

   Every migration from `001` on is safe to run again.
3. **Authentication → Sign In / Providers → Email**: turn **"Confirm email" off**.
   The app expects to be logged in right after registering.

## 2. Configure the services

Copy `.env.example` to `.env` in the repository root and fill in the four values from the Supabase dashboard:

| Variable | Where to find it |
|---|---|
| `SUPABASE_URL` | Project Settings → Data API |
| `SUPABASE_PUBLISHABLE_KEY` | Project Settings → API Keys (`sb_publishable_…`) |
| `SUPABASE_SECRET_KEY` | Project Settings → API Keys (`sb_secret_…`) |
| `DATABASE_URL` | **Connect** (top bar) → **Session pooler** connection string (only needed for the demo data) |

`.env` stays on the PC: the services read it, the Android app never sees these keys.

## 3. Start the services

From the repository root:

```bash
docker compose up --build
```

The first build downloads Gradle and the dependencies, so it takes a few minutes. Then the six services answer on:

| Service | Port | Base path |
|---|---|---|
| users-service | 8080 | `/api/users` |
| content-service | 8081 | `/api/content` |
| interactions-service | 8082 | `/api/interactions` |
| favorites-service | 8083 | `/api/favorites` |
| messaging-service | 8084 | `/api/messages` |
| notifications-service | 8085 | `/api/notifications` |

Quick check: `curl http://localhost:8081/api/content/categories` returns the 8 categories.
Each service's endpoints are listed in its own `services/<name>/README.md`.
Stop everything with `docker compose down`.

## 4. Fill the database with demo data (optional)

The seed adds 35 users, about 155 posts and their comments, ratings, follows, lists and messages.
From the repository root, with `.env` filled in (Git Bash, macOS or Linux):

```bash
set -a; . ./.env; set +a
python3 database/seed/fetch_photos.py /tmp/uplants-photos            # downloads the photos (Wikimedia Commons)
python3 database/seed/seed.py run /tmp/uplants-photos

python3 database/seed/fetch_photos.py /tmp/uplants-photos-2 --more   # second wave, optional
python3 database/seed/seed_more.py /tmp/uplants-photos-2
```

The scripts use only the Python standard library. Log in to the app as any demo user, for example
`inesplants`, with the password `UPlantsDemo2026!`.
To remove all demo data again: `python3 database/seed/seed.py clean`. Details: [`database/seed/README.md`](database/seed/README.md).

## 5. Run the Android app

1. In Android Studio: **File → Open** → select the **`android/`** folder (not the repository root) → Trust Project.
2. Check `android/gradle.properties`:
   ```properties
   uplants.useFakeBackend=false
   uplants.apiHost=http://10.0.2.2     # emulator → this PC; on a real phone use the PC's LAN IP, e.g. http://192.168.1.20
   ```
   The app adds each service's port itself. After a change, sync Gradle.
3. Wait for the Gradle sync, choose an emulator or a phone and press **Run ▶** on the `app` configuration.

On a real phone, the phone and the PC must be on the same network and Windows Firewall must allow ports 8080–8085.

More about the app (modules, how requests work): [`android/README.md`](android/README.md).

## Troubleshooting

| Problem | Fix |
|---|---|
| A service answers `503` | It can't reach Supabase: check the values in `.env`, then `docker compose up --build` again |
| `DATABASE_URL` won't connect | Use the *Session pooler* string, not *Direct connection* (IPv6 only on the free plan) |
| Sign-up says "Database error saving new user" | That username is taken, or migration `002` wasn't run |
| The app shows "offline" or "service unavailable" | Services not running, or wrong `uplants.apiHost` for an emulator vs. a phone |
