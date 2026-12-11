package com.uplants.messaging.service

import com.uplants.messaging.models.Conversation
import com.uplants.messaging.models.MessageDto
import java.time.Instant
import java.time.OffsetDateTime

/** Building the inbox: which messages belong to a conversation and how they're grouped. No I/O, so it's easy to unit test. */

/** The PostgREST `or=(...)` filter for the messages between two users, in both directions. */
fun threadFilter(me: String, other: String) =
    "(and(sender_id.eq.$me,recipient_id.eq.$other),and(sender_id.eq.$other,recipient_id.eq.$me))"

/**
 * Groups [messages] (any order) into one conversation per person, newest conversation first.
 * Messages without the other person's profile embedded are skipped.
 */
fun groupConversations(me: String, messages: List<MessageDto>): List<Conversation> =
    messages
        .groupBy { if (it.senderId == me) it.recipientId else it.senderId }
        .mapNotNull { (_, thread) ->
            val latest = thread.maxBy { instantOf(it.createdAt) }
            val other = if (latest.senderId == me) latest.recipient else latest.sender
            other?.let {
                Conversation(
                    user = it,
                    lastMessage = latest,
                    unreadCount = thread.count { m -> m.recipientId == me && m.readAt == null },
                )
            }
        }
        .sortedByDescending { instantOf(it.lastMessage.createdAt) }

private fun instantOf(timestamp: String): Instant =
    runCatching { OffsetDateTime.parse(timestamp).toInstant() }.getOrDefault(Instant.EPOCH)

/** Messages read to build the inbox (the newest ones). */
const val INBOX_MESSAGES = 500
