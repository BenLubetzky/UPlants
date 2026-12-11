package com.uplants.app.data.notifications

import com.uplants.app.data.model.NotificationItem
import com.uplants.app.data.model.NotificationPage
import com.uplants.app.data.model.UnreadCount
import com.uplants.app.data.network.apiCall
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

/** notifications-service (port 8085). Every endpoint needs login. See services/notifications-service/README.md. */
interface NotificationsApi {
    /** Newest first. [after]: only notifications with a larger id. */
    @GET("api/notifications")
    suspend fun list(
        @Query("limit") limit: Int,
        @Query("offset") offset: Int,
        @Query("unread_only") unreadOnly: Boolean? = null,
        @Query("after") after: Long? = null,
    ): NotificationPage

    @GET("api/notifications/unread-count")
    suspend fun unreadCount(): UnreadCount

    @POST("api/notifications/{id}/read")
    suspend fun markRead(@Path("id") id: Long)

    @POST("api/notifications/read")
    suspend fun markAllRead()

    @DELETE("api/notifications/{id}")
    suspend fun delete(@Path("id") id: Long)
}

class NotificationsRepository(private val api: NotificationsApi) {

    /** A page of notifications, newest first (the notifications screen). */
    suspend fun page(limit: Int, offset: Int): Result<List<NotificationItem>> =
        apiCall { api.list(limit, offset).notifications }

    /** Unread notifications newer than [afterId] (the background check). */
    suspend fun unreadAfter(afterId: Long, limit: Int): Result<List<NotificationItem>> =
        apiCall { api.list(limit, 0, unreadOnly = true, after = afterId).notifications }

    /** The id of the newest notification, 0 if there are none. */
    suspend fun newestId(): Result<Long> = apiCall { api.list(1, 0).notifications.firstOrNull()?.id ?: 0L }

    suspend fun unreadCount(): Result<Int> = apiCall { api.unreadCount().unread }

    suspend fun markRead(id: Long): Result<Unit> = apiCall { api.markRead(id) }

    suspend fun markAllRead(): Result<Unit> = apiCall { api.markAllRead() }

    suspend fun delete(id: Long): Result<Unit> = apiCall { api.delete(id) }
}
