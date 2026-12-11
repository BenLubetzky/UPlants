package com.uplants.interactions.service

import java.time.Duration
import java.time.Instant

/**
 * Visitors (no account) have no user id, so their repeated views are told apart by network address:
 * the same address opening the same post again within [window] isn't counted again.
 * Kept in memory (no extra table); a restart just forgets it. Logged-in users are de-duplicated in the
 * database instead (see InteractionsService.recordView).
 *
 * Trade-off: several visitors behind the same address (one Wi-Fi network) count as one view per post per window,
 * which is better than letting one visitor inflate a post's views by reopening it.
 */
class VisitorViews(
    private val window: Duration = Duration.ofMinutes(VIEW_DEDUP_MINUTES),
    private val maxEntries: Int = 10_000,
) {
    private val lastSeen = HashMap<String, Instant>()

    /** True if this view should be counted, and remembers it. */
    @Synchronized
    fun shouldCount(address: String, postId: String, now: Instant = Instant.now()): Boolean {
        val key = "$address|$postId"
        val previous = lastSeen[key]
        if (previous != null && previous.plus(window).isAfter(now)) return false
        if (lastSeen.size >= maxEntries) forgetOlderThan(now)
        if (lastSeen.size >= maxEntries) lastSeen.clear() // still full: all recent, start over rather than grow
        lastSeen[key] = now
        return true
    }

    private fun forgetOlderThan(now: Instant) {
        lastSeen.values.removeIf { !it.plus(window).isAfter(now) }
    }
}
