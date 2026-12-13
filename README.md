# UPlants

A mobile app for plant lovers to browse, publish and share plant content (photos, videos, audio and text),
built for CC3049 – Mobile Device Programming. The assignment is in [`docs/`](docs/Practical_assignment.pdf).

## Status

**📋 Full checklist: [`docs/REQUIREMENTS.md`](docs/REQUIREMENTS.md)**: every requirement, its status and where it's implemented.
**📄 Project report**: delivered separately as a Word/PDF document (in Portuguese). Architecture diagram: [`docs/img/deployment-flow.svg`](docs/img/deployment-flow.svg); data model: [`database/README.md`](database/README.md).

| Area | ✅ Done | 🟡 Partial | ❌ Not started |
|---|---|---|---|
| App requirements (1–21) | 21 | 0 | 0 |
| Optional (22–25) | 4 | 0 | 0 |
| Infrastructure (I1–I7) | 7 | 0 | 0 |

Every requirement, including the four optional ones, is implemented in the services and the Android app.
The demo video is ready. Deadline: **15 December 2026** (report + GitHub link + demo video).

## Architecture

![Where each part runs and how a request flows](docs/img/deployment-flow.svg)

The app never calls the Supabase APIs. Each feature is an independent service with its own REST API,
and only the services hold the Supabase keys. The one exception is media: photos, videos and audio are uploaded
through content-service, which returns their public Supabase Storage URL, and the app loads them from that URL.
The services run in Docker on the developer's PC; Supabase is in the cloud. See the [deployment diagram](docs/img/deployment-flow.svg).

## Repository layout

| Folder | What's inside |
|---|---|
| [`android/`](android/README.md) | Kotlin + Jetpack Compose app (MVVM): one Gradle module per feature (`feature/*`), shared `core`, and `app` that ties them together |
| [`database/`](database/README.md) | Supabase schema and the migrations applied to it |
| [`services/users-service/`](services/users-service/README.md) | Accounts, profiles, user search, follows, interests (Kotlin / Ktor, port 8080) |
| [`services/content-service/`](services/content-service/README.md) | Posts & categories: browse, search, personalised feed, publish (Kotlin / Ktor, port 8081) |
| [`services/interactions-service/`](services/interactions-service/README.md) | Comments, likes, ratings, views, post stats (Kotlin / Ktor, port 8082) |
| [`services/favorites-service/`](services/favorites-service/README.md) | Favourite lists with custom names (Kotlin / Ktor, port 8083) |
| [`services/messaging-service/`](services/messaging-service/README.md) | Private messages and sharing posts with other users (Kotlin / Ktor, port 8084) |
| [`services/notifications-service/`](services/notifications-service/README.md) | Your notifications (likes, comments, follows, messages, new posts), created by database triggers (Kotlin / Ktor, port 8085) |
| `docs/` | Assignment brief, [requirements checklist](docs/REQUIREMENTS.md) and the [deployment diagram](docs/img/deployment-flow.svg) |

## Getting started

**Full step-by-step guide (database, services, demo data, app): [`SETUP.md`](SETUP.md).**

1. Copy `.env.example` to `.env` and fill in the Supabase values ([where to find them](database/README.md#keys-who-gets-what)).
   `.env` is git-ignored, so never commit it.
2. **Backend microservices:** Run `docker-compose up --build` from the root directory to start `users-service` on `http://localhost:8080`, `content-service` on `http://localhost:8081`, `interactions-service` on `http://localhost:8082`, `favorites-service` on `http://localhost:8083`, `messaging-service` on `http://localhost:8084` and `notifications-service` on `http://localhost:8085`.
3. **Android:** in Android Studio, **File → Open** the `android/` folder (not the repo root).
   It talks to the six services on ports 8080–8085; to try the login without a backend, switch to the fake one
   (see [`android/README.md`](android/README.md)).
