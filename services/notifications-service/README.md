# Notifications Service (`notifications-service`)

Kotlin + Ktor microservice for a user's notifications: likes, comments and ratings on your posts, new posts by people
you follow, new followers, messages and posts shared with you.
It owns the `notifications` table (and `device_tokens`, reserved for push notifications).

The database creates the notifications itself, with triggers on `posts`, `comments`, `reactions`, `ratings`, `follows`
and `messages` (migration [`008`](../../database/migrations/008_dedupe_triggers_and_notifications.sql)), so no other
service has to call this one. This service lists them and marks them as read.

Runs on **port 8085**. From the Android emulator: `http://10.0.2.2:8085/`.

## Endpoints

All paths start with `/api/notifications`. **Login** = header `Authorization: Bearer <access_token>` from `users-service`.
Every endpoint is about your own notifications, so all of them need login.

| Method | Path | What it does |
|---|---|---|
| `GET` | `/?limit=&offset=&unread_only=&after=` | Your notifications, newest first. `unread_only=true`: only unread. `after=<id>`: only newer than that id (the app's background check) |
| `GET` | `/unread-count` | `{"unread": 3}`: for the bell badge |
| `POST` | `/{id}/read` | Mark one as read → `204` (`404` if it isn't yours) |
| `POST` | `/read` | Mark all as read → `204` |
| `DELETE` | `/{id}` | Delete one → `204` (`404` if it isn't yours) |
| `GET` | `/health` | `{"status": "ok", "service": "notifications-service"}` (no login) |

Paging: `limit` 1–50 (default 20), `offset` from 0.

### Answer

```json
{
  "notifications": [
    {
      "id": 2222,
      "type": "like",
      "is_read": false,
      "created_at": "2026-12-11T11:41:33Z",
      "actor": { "id": "…", "username": "ana.monstera", "display_name": "Ana Ribeiro", "avatar_url": null },
      "post": { "id": "…", "title": "New leaf on my monstera", "content_type": "photo", "thumbnail_url": null },
      "message": null
    }
  ],
  "limit": 20,
  "offset": 0
}
```

| `type` | When | `actor` | `post` | `message` |
|---|---|---|---|---|
| `new_post` | Someone you follow published | the author | the new post | — |
| `comment` / `like` / `rating` | Someone reacted to your post | who did it | your post | — |
| `follow` | Someone followed you | the follower | — | — |
| `message` | Someone sent you a message | the sender | — | the message |
| `share` | Someone shared a post with you | the sender | the shared post | the message |

`actor` is `null` if that account was deleted.

## Errors

`{"error": "message"}`:

| Code | When |
|---|---|
| `400` | Bad `limit` / `offset` / `unread_only` / `after` |
| `401` | No token, or it expired |
| `404` | Notification not found (or not yours) |
| `503` | Supabase can't be reached |

## How the app uses it

- A WorkManager job (every 15 minutes, and when the app comes to the foreground) asks for unread notifications newer
  than the last one it announced (`after=`) and shows them as system notifications.
- The bell on the feed shows `/unread-count`; it opens the notifications screen, where tapping one marks it read
  and opens the post, profile or chat it's about.

## Running

From the repo root (with `.env` filled in): `docker compose up --build notifications-service`.

Tests: `./gradlew test` (no Gradle or JDK install needed: the wrapper downloads Gradle 9.8.2 and JDK 21).
