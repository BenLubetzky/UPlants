# UPlants – Android app

Kotlin + Jetpack Compose, MVVM.
Built so far: login / sign up / continue as guest, the **feed** (For you + Explore with sorting and filters),
**post detail** (media, comments, like/dislike, 0–5 stars, save to a favourite list, share with a user)
**publish** (photo / video / audio / text, picked from the phone or recorded live with GPS and sensor data),
**profiles** (yours and others': description, counters, posts, follow / unfollow, followers / following, edit profile,
interests), **search** (posts and people), **favourite lists** (create, rename, public/private, delete, remove posts;
others' public lists on their profile) **messages** (inbox with unread badge, chat, shared posts), a **statistics dashboard** for your posts and
**notifications**, plus the optional **offline mode, connectivity / device adaptation and graceful degradation**.

Toolchain: Android Studio 2026.2+, AGP 9.4, Gradle 9.8 (via `gradlew`), Kotlin 2.4, compile SDK 37, target SDK 36 (37 would block emulator → PC traffic, see `app/build.gradle.kts`), min SDK 26.

## Run it

1. Start the services: `docker compose up --build` from the repo root (needs a filled-in `.env`).
2. In Android Studio: **File → Open** → select this `android/` folder (not the repo root) → Trust Project.
3. Wait for Gradle sync, pick an emulator or a phone and press **Run ▶** on the `app` configuration.

## Connecting to the services

`gradle.properties`:

```properties
uplants.useFakeBackend=false        # true = fake login only (demo / password123); everything else still needs the services
uplants.apiHost=http://10.0.2.2     # emulator -> your PC; on a phone use your PC's LAN IP, e.g. http://192.168.1.20
```

The app adds each service's port itself ([`data/network/ServiceUrls.kt`](app/src/main/java/com/uplants/app/data/network/ServiceUrls.kt)):
users 8080, content 8081, interactions 8082, favorites 8083, messaging 8084, notifications 8085.
After changing `gradle.properties`, sync Gradle (elephant icon) and run again.

How requests work ([`AppContainer.kt`](app/src/main/java/com/uplants/app/AppContainer.kt)):

- One Retrofit API per service, all sharing one OkHttp client.
- `AuthInterceptor` adds `Authorization: Bearer <access_token>` while logged in.
- Access tokens expire after about an hour: on a `401`, `TokenAuthenticator` trades the refresh token for a new one
  (`POST /api/users/refresh`) and retries once. If that fails the user is logged out.
- `apiCall { }` turns failures into `ApiException(kind)`: offline, 401, 403, 404, 409, 400 (with the service's message), 503.
  Screens show a matching message, so one service being down only affects the part of the screen that uses it.

## Modules

Each functionality is its own Gradle module (the assignment's "independent mobile application module"), and every
feature module depends only on `:core`, never on another feature. `:app` puts them together.

```
:app                      MainActivity, login / main-app switch, MainScreen (bottom navigation + NavHost)
 ├── :feature:auth          login, sign up, continue as guest              → users-service
 ├── :feature:feed          "For you" + Explore, sorting and filters       → content-service
 ├── :feature:post          post detail, comments, likes, stars, save, share → content, interactions, favorites, messaging
 ├── :feature:publish       photo / video / audio / text, live recording with GPS + sensors → content-service
 ├── :feature:profile       profiles, follow, interests, edit; Profile tab for visitors → users-service
 ├── :feature:search        posts and people                                → content-service, users-service
 ├── :feature:lists         favourite lists                                 → favorites-service
 ├── :feature:messages      inbox and chat                                  → messaging-service
 ├── :feature:dashboard     statistics of your posts                       → content, interactions
 ├── :feature:notifications notifications screen                            → notifications-service
 └── :core                  shared by all of the above (below)
```

`:core` holds what more than one feature needs: the data layer (one repository per microservice), networking,
offline cache, device hardware, notifications, shared components, the theme, the navigation routes, the string
resources and `AppContainer`. Its namespace is `com.uplants.app`, so `R` and `BuildConfig` keep that package.
The Kotlin packages didn't change when the code was split into modules (e.g. `com.uplants.app.ui.feed` is in
`feature/feed/`).

```
core/src/main/java/com/uplants/app/
├── UPlantsApplication.kt, AppContainer.kt   # application class + manual DI
├── data/
│   ├── network/      # service URLs, auth interceptor, token refresh, apiCall error mapping,
│   │                 # NetworkMonitor (online / metered / Data Saver / low RAM), ServiceHealth
│   ├── offline/      # OfflineCache: last answers saved as JSON for offline use
│   ├── model/        # JSON models shared by the services (Post, Comment, UserSummary, ...)
│   ├── auth/         # login/register (network + fake), SessionStore (DataStore), SessionManager
│   ├── content/      # content-service: feed, posts, categories
│   ├── interactions/ # interactions-service: comments, reactions, ratings, views
│   ├── favorites/    # favorites-service: lists, "save to list"
│   ├── messaging/    # messaging-service: inbox, chat, share a post, unread count
│   ├── users/        # users-service: search, profiles, follows, interests
│   ├── device/       # GPS (LocationReader), sensors (SensorReader), microphone (AudioRecorder), local files
│   └── notifications/ # notifications-service, ActivityChecker, ActivityCheckWorker (WorkManager), Notifier, deep links
└── ui/
    ├── navigation/   # type-safe routes (shared, so features can open each other's screens without depending on them)
    ├── common/       # PostCard, UserRow, MediaPlayer, Paginator, avatars, stars, loading/error states, UiText
    └── theme/
```

Each screen follows the same MVVM pattern: a `ViewModel` exposes a `StateFlow<UiState>`,
the `XScreen` composable collects it, and a stateless `XContent` composable draws it (and has a `@Preview`).

Bottom navigation: Feed · Search · Publish · Profile. Tapping an author anywhere opens their profile.
Messages open from the chat icon on the feed (with the unread count); lists from "Lists" on your profile.

Visitors can browse everything; actions that need an account (like, rate, comment, save, share, follow) show a
"Log in to continue" dialog.

## Statistics dashboard

"Statistics" on your profile: totals over all your posts (posts, views, likes, comments, shares, average rating),
views per day for the last 30 days and the histogram of ratings received (added up from interactions-service
`GET /posts/{id}/stats` for your 30 newest posts), then your post history; tap a post for its own charts.
Charts are drawn with Compose `Canvas`, no chart library. If interactions-service is down the totals still show.

## Notifications

The database creates the notifications (triggers: new posts by people you follow, comments, likes, ratings, new
followers, messages, shared posts) and [notifications-service](../services/notifications-service/README.md) serves them.

- **System notifications**: a WorkManager job (`ActivityCheckWorker`) runs `data/notifications/ActivityChecker` every
  15 minutes, even with the app closed, and once more whenever the app comes to the foreground. It asks for unread
  notifications newer than the last one it announced (kept in DataStore) and shows up to 5; messages from the same
  person collapse into one. The first check after logging in only records the newest id, so nothing old is announced.
- **In the app**: the bell on the feed shows the unread count and opens the notifications screen
  (`ui/notifications/`); tapping one marks it read and opens the post, profile or chat it's about.

Tapping a system notification opens the same screen. Android 13+ asks for permission after login.

Testing tip: the 15-minute job can't be forced early (WorkManager refuses); put the app in the background, cause
some activity with another account, then bring the app back to the foreground to run a check.

## Offline, connectivity and degradation (optional requirements 22–25)

- **Offline content (22)**: the last feeds, posts, comments, profiles and categories are saved as JSON files
  (`data/offline/OfflineCache`); images are cached by Coil. When the device is offline or a service is down, screens show
  the saved version with a "Saved content from …" note. The cache is cleared on log out.
- **Adapt to connectivity (23)**: `NetworkMonitor` follows the connection. Offline, requests fail at once (no waiting for
  timeouts), a banner says so, and publishing, commenting, liking and sending messages are disabled with an explanation.
  When the connection returns, the feed and the open post reload by themselves.
- **Fidelity (24)**: on mobile data, with Data Saver, or on a low-memory phone, feed images load only when tapped, video
  and audio wait for "Load", and photos are shrunk (max 1600 px, JPEG 80) before upload. Big photos are always shrunk.
- **Graceful degradation (25)**: `ServiceHealth` learns from real requests which services aren't answering and the banner
  names only the affected parts ("Temporarily unavailable: messages. Everything else works."); those screens fall back to
  saved content where possible, and the banner clears on the next good answer.

Testing on the emulator: `adb shell cmd connectivity airplane-mode enable|disable` (offline), `adb shell svc wifi
disable|enable` (mobile data = metered), `docker compose stop|start messaging-service` (one service down).

## Publishing and device hardware

- **Upload**: photo/video from the system photo picker, audio from the file picker.
- **Live**: photo/video through the system camera app (saved via a `FileProvider`), audio recorded in the app
  (`MediaRecorder`, needs `RECORD_AUDIO`). Live posts need the GPS location (`ACCESS_FINE/COARSE_LOCATION`, asked before
  recording) and attach a sensor snapshot: accelerometer, gyroscope, light and pressure when the phone has them.
- Text and uploads can optionally add the location ("Add my location").
- Files are streamed to content-service (`UriRequestBody`), never loaded whole into memory; max 50 MB.
- On the emulator: the virtual camera works, and the location comes from the emulator's extended controls (⋯ → Location).

Unit tests: `./gradlew test` runs them in every module (they live in `core/src/test` and `feature/*/src/test`).
