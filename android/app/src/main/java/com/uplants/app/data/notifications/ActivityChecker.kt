package com.uplants.app.data.notifications

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.uplants.app.data.auth.SessionManager
import com.uplants.app.data.model.NotificationItem
import kotlinx.coroutines.flow.first

/** Where tapping a notification takes the user. */
sealed interface DeepLink {
    data class Post(val postId: String) : DeepLink
    data class Chat(val userId: String, val name: String) : DeepLink
    data class Profile(val userId: String) : DeepLink
}

/** A notification to show, with a stable [key] so a newer one for the same thing replaces the old one. */
data class AppNotification(val key: String, val title: String, val text: String, val link: DeepLink?)

private val Context.notificationStateStore by preferencesDataStore(name = "notification_state")

/**
 * Requirement 21: finds the notifications that arrived since the last check, from notifications-service.
 * The database creates them (triggers in migration 008: new posts by people you follow, comments, likes, ratings,
 * new followers, messages and shared posts); this only remembers the newest id it has already announced.
 * The first check for an account only records that id, so nothing old is announced.
 */
class ActivityChecker(
    context: Context,
    private val sessions: SessionManager,
    private val notifications: NotificationsRepository,
) {
    private val store = context.applicationContext.notificationStateStore

    /** Empty when nobody is logged in or notifications-service can't be reached. */
    suspend fun check(): List<AppNotification> {
        val me = sessions.current() ?: sessions.stored.first() ?: return emptyList()
        val prefs = store.data.first()
        val lastSeen = prefs[LAST_ID]?.takeIf { prefs[OWNER] == me.userId }

        val (newest, found) = if (lastSeen == null) {
            (notifications.newestId().getOrNull() ?: return emptyList()) to emptyList()
        } else {
            val items = notifications.unreadAfter(lastSeen, MAX_FETCH).getOrNull() ?: return emptyList()
            maxOf(lastSeen, items.maxOfOrNull { it.id } ?: lastSeen) to toAppNotifications(items)
        }

        store.edit { e ->
            e[OWNER] = me.userId
            e[LAST_ID] = newest
        }
        return found
    }

    /** Forget everything (e.g. on log out), so the next account starts with a fresh baseline. */
    suspend fun reset() {
        store.edit { it.clear() }
    }

    private companion object {
        val OWNER = stringPreferencesKey("owner")
        val LAST_ID = longPreferencesKey("last_notification_id")
        const val MAX_FETCH = 50
    }
}

/** At most this many system notifications per check, so a busy day doesn't flood the shade. */
internal const val MAX_SHOWN = 5

/**
 * [items] (newest first) as system notifications. Messages from the same person collapse into one
 * (the newest), like a chat app; everything else gets its own.
 */
internal fun toAppNotifications(items: List<NotificationItem>): List<AppNotification> =
    items.map { n ->
        val key = if (n.type == "message" || n.type == "share") "chat-${n.actor?.id}" else "n-${n.id}"
        AppNotification(key, headline(n), detail(n), deepLink(n))
    }
        .distinctBy { it.key }
        .take(MAX_SHOWN)

/** "Ana liked your post". Plain text keeps this free of Android resources; the app is in English. */
internal fun headline(n: NotificationItem): String {
    val who = n.actor?.shownName ?: "Someone"
    return when (n.type) {
        "new_post" -> "$who published a new post"
        "comment" -> "$who commented on your post"
        "like" -> "$who liked your post"
        "rating" -> "$who rated your post"
        "follow" -> "$who started following you"
        "message" -> "$who sent you a message"
        "share" -> "$who shared a post with you"
        else -> "New activity from $who"
    }
}

/** The second line: the post's title or the message. */
internal fun detail(n: NotificationItem): String = when (n.type) {
    "message" -> n.message?.body.orEmpty()
    "share" -> listOfNotNull(n.post?.title, n.message?.body?.takeIf { it.isNotBlank() }).joinToString(" · ")
    "follow" -> n.actor?.let { "@${it.username}" }.orEmpty()
    else -> n.post?.title.orEmpty()
}

/** Messages and shares open the chat, follows the profile, the rest the post. */
internal fun deepLink(n: NotificationItem): DeepLink? {
    val actor = n.actor
    return when (n.type) {
        "message", "share" -> actor?.let { DeepLink.Chat(it.id, it.shownName) }
        "follow" -> actor?.let { DeepLink.Profile(it.id) }
        else -> n.post?.let { DeepLink.Post(it.id) } ?: actor?.let { DeepLink.Profile(it.id) }
    }
}
