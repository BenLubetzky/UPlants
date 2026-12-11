package com.uplants.notifications.service

import com.uplants.notifications.models.IdRow
import com.uplants.notifications.models.NotificationDto
import com.uplants.notifications.models.NotificationPage
import com.uplants.notifications.models.PostgrestError
import com.uplants.notifications.models.UnreadCount
import io.ktor.client.call.body
import io.ktor.client.request.delete
import io.ktor.client.request.get
import io.ktor.client.request.header
import io.ktor.client.request.parameter
import io.ktor.client.request.patch
import io.ktor.client.request.setBody
import io.ktor.client.statement.HttpResponse
import io.ktor.client.statement.bodyAsText
import io.ktor.http.ContentType
import io.ktor.http.HttpStatusCode
import io.ktor.http.contentType
import io.ktor.http.isSuccess
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import org.slf4j.LoggerFactory

sealed interface ServiceResult<out T> {
    data class Ok<T>(val value: T, val status: HttpStatusCode = HttpStatusCode.OK) : ServiceResult<T>
    data class Fail(val status: HttpStatusCode, val message: String) : ServiceResult<Nothing>
}

private val NOT_FOUND = ServiceResult.Fail(HttpStatusCode.NotFound, "Notification not found")

/**
 * A user's notifications. Owns `notifications` (and `device_tokens`, reserved for push).
 * The database creates the rows with triggers (migration 008); this service lists them and marks them read.
 */
class NotificationsService(private val supabase: SupabaseClient) {

    private val log = LoggerFactory.getLogger(NotificationsService::class.java)

    private companion object {
        const val SELECT = "id,type,is_read,created_at," +
            "actor:profiles!notifications_actor_id_fkey(id,username,display_name,avatar_url)," +
            "post:posts!notifications_post_id_fkey(id,title,content_type,thumbnail_url)," +
            "message:messages!notifications_message_id_fkey(id,body)"
    }

    /** [userId]'s notifications, newest first. */
    suspend fun list(userId: String, query: NotificationQuery): ServiceResult<NotificationPage> = with(supabase) {
        val response = http.get("$restUrl/notifications") {
            asService()
            parameter("select", SELECT)
            parameter("user_id", "eq.$userId")
            if (query.unreadOnly) parameter("is_read", "is.false")
            query.afterId?.let { parameter("id", "gt.$it") }
            parameter("order", "id.desc")
            parameter("limit", query.limit)
            parameter("offset", query.offset)
        }
        if (!response.status.isSuccess()) return upstreamError(response)
        ServiceResult.Ok(NotificationPage(response.body(), query.limit, query.offset))
    }

    suspend fun unreadCount(userId: String): ServiceResult<UnreadCount> {
        val count = supabase.count("notifications", "user_id" to "eq.$userId", "is_read" to "is.false")
            ?: return ServiceResult.Fail(HttpStatusCode.BadGateway, "Database error")
        return ServiceResult.Ok(UnreadCount(count))
    }

    /** Marks one of [userId]'s notifications as read. 404 if it isn't theirs. */
    suspend fun markRead(userId: String, id: Long): ServiceResult<Unit> = setRead(userId, "id" to "eq.$id", notFoundIfNone = true)

    /** Marks all of [userId]'s notifications as read. */
    suspend fun markAllRead(userId: String): ServiceResult<Unit> = setRead(userId, "is_read" to "is.false", notFoundIfNone = false)

    /** Deletes one of [userId]'s notifications. 404 if it isn't theirs. */
    suspend fun delete(userId: String, id: Long): ServiceResult<Unit> = with(supabase) {
        val response = http.delete("$restUrl/notifications") {
            asService()
            header("Prefer", "return=representation")
            parameter("select", "id")
            parameter("id", "eq.$id")
            parameter("user_id", "eq.$userId")
        }
        if (!response.status.isSuccess()) return upstreamError(response)
        if (response.body<List<IdRow>>().isEmpty()) NOT_FOUND else ServiceResult.Ok(Unit, HttpStatusCode.NoContent)
    }

    private suspend fun setRead(userId: String, filter: Pair<String, String>, notFoundIfNone: Boolean): ServiceResult<Unit> = with(supabase) {
        val response = http.patch("$restUrl/notifications") {
            asService()
            header("Prefer", "return=representation")
            parameter("select", "id")
            parameter("user_id", "eq.$userId")
            parameter(filter.first, filter.second)
            contentType(ContentType.Application.Json)
            setBody(buildJsonObject { put("is_read", true) })
        }
        if (!response.status.isSuccess()) return upstreamError(response)
        if (notFoundIfNone && response.body<List<IdRow>>().isEmpty()) NOT_FOUND else ServiceResult.Ok(Unit, HttpStatusCode.NoContent)
    }

    private suspend fun upstreamError(response: HttpResponse): ServiceResult.Fail {
        val text = response.bodyAsText()
        val error = runCatching { supabase.json.decodeFromString<PostgrestError>(text) }.getOrNull()
        return when (error?.code) {
            "22P02" -> ServiceResult.Fail(HttpStatusCode.BadRequest, "Invalid data")
            else -> {
                log.error("Supabase error {}: {}", response.status, text)
                ServiceResult.Fail(HttpStatusCode.BadGateway, "Database error")
            }
        }
    }
}
