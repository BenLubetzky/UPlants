package com.uplants.notifications.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// --- API responses ---

@Serializable
data class ActorDto(
    val id: String,
    val username: String,
    @SerialName("display_name") val displayName: String? = null,
    @SerialName("avatar_url") val avatarUrl: String? = null,
)

/** Enough of the post to name it; the full post comes from content-service. */
@Serializable
data class PostRef(
    val id: String,
    val title: String,
    @SerialName("content_type") val contentType: String,
    @SerialName("thumbnail_url") val thumbnailUrl: String? = null,
)

@Serializable
data class MessageRef(
    val id: String,
    val body: String? = null,
)

/**
 * One notification. The database creates them (triggers in migration 008):
 * `new_post`, `comment`, `like`, `rating`, `follow`, `message`, `share`.
 * Also the `notifications` row shape: PostgREST embeds actor, post and message.
 */
@Serializable
data class NotificationDto(
    val id: Long,
    val type: String,
    @SerialName("is_read") val isRead: Boolean,
    @SerialName("created_at") val createdAt: String,
    val actor: ActorDto? = null,
    val post: PostRef? = null,
    val message: MessageRef? = null,
)

@Serializable
data class NotificationPage(
    val notifications: List<NotificationDto>,
    val limit: Int,
    val offset: Int,
)

@Serializable
data class UnreadCount(val unread: Int)

@Serializable
data class ErrorResponse(val error: String)

// --- Supabase rows ---

@Serializable
data class IdRow(val id: Long)

@Serializable
data class PostgrestError(val code: String? = null, val message: String? = null)

@Serializable
data class SupabaseUser(val id: String)
