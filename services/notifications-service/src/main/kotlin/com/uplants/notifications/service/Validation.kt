package com.uplants.notifications.service

/** Input checks with no I/O, so they're easy to unit test. */

sealed interface Checked<out T> {
    data class Valid<T>(val value: T) : Checked<T>
    data class Invalid(val message: String) : Checked<Nothing>
}

/** What to list: a page, optionally only unread ones and/or only those newer than [afterId]. */
data class NotificationQuery(val limit: Int, val offset: Int, val unreadOnly: Boolean, val afterId: Long?)

/** Reads `limit` (1-50, default 20), `offset` (default 0), `unread_only` (true/false) and `after` (an id). */
fun parseQuery(limit: String?, offset: String?, unreadOnly: String?, after: String?): Checked<NotificationQuery> {
    val l = limit?.let { it.toIntOrNull()?.takeIf { n -> n in 1..50 } ?: return Checked.Invalid("limit must be 1-50") } ?: 20
    val o = offset?.let { it.toIntOrNull()?.takeIf { n -> n >= 0 } ?: return Checked.Invalid("offset must be 0 or more") } ?: 0
    val u = when (unreadOnly?.lowercase()) {
        null, "false" -> false
        "true" -> true
        else -> return Checked.Invalid("unread_only must be true or false")
    }
    val a = after?.let { it.toLongOrNull()?.takeIf { n -> n >= 0 } ?: return Checked.Invalid("after must be a notification id") }
    return Checked.Valid(NotificationQuery(l, o, u, a))
}

/** Notification ids are positive numbers (bigint identity). */
fun parseNotificationId(value: String?): Long? = value?.toLongOrNull()?.takeIf { it > 0 }
