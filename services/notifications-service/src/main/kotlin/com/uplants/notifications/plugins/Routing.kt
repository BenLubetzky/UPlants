package com.uplants.notifications.plugins

import com.uplants.notifications.service.AuthVerifier
import com.uplants.notifications.service.Checked
import com.uplants.notifications.service.NotificationsService
import com.uplants.notifications.service.parseNotificationId
import com.uplants.notifications.service.parseQuery
import io.ktor.http.HttpStatusCode
import io.ktor.server.application.Application
import io.ktor.server.application.ApplicationCall
import io.ktor.server.response.respond
import io.ktor.server.routing.delete
import io.ktor.server.routing.get
import io.ktor.server.routing.post
import io.ktor.server.routing.route
import io.ktor.server.routing.routing

/** Every endpoint is about your own notifications, so all of them need login (except health). */
fun Application.configureRouting(service: NotificationsService, auth: AuthVerifier) {
    routing {
        get("/health") { call.respond(mapOf("status" to "ok", "service" to "notifications-service")) }

        route("/api/notifications") {
            get("/health") { call.respond(mapOf("status" to "ok", "service" to "notifications-service")) }

            // Newest first. ?unread_only=true, ?after=<id> (only newer ones: for the app's background check)
            get {
                val p = call.request.queryParameters
                when (val query = parseQuery(p["limit"], p["offset"], p["unread_only"], p["after"])) {
                    is Checked.Invalid -> call.respondError(HttpStatusCode.BadRequest, query.message)
                    is Checked.Valid -> {
                        val userId = call.requireUser(auth) ?: return@get
                        call.respondResult(service.list(userId, query.value))
                    }
                }
            }

            get("/unread-count") {
                val userId = call.requireUser(auth) ?: return@get
                call.respondResult(service.unreadCount(userId))
            }

            post("/read") {
                val userId = call.requireUser(auth) ?: return@post
                call.respondResult(service.markAllRead(userId))
            }

            post("/{id}/read") {
                val userId = call.requireUser(auth) ?: return@post
                val id = call.notificationId() ?: return@post
                call.respondResult(service.markRead(userId, id))
            }

            delete("/{id}") {
                val userId = call.requireUser(auth) ?: return@delete
                val id = call.notificationId() ?: return@delete
                call.respondResult(service.delete(userId, id))
            }
        }
    }
}

/** The id in the path, or null after answering 404. */
private suspend fun ApplicationCall.notificationId(): Long? =
    parseNotificationId(parameters["id"]) ?: run {
        respondError(HttpStatusCode.NotFound, "Notification not found")
        null
    }
