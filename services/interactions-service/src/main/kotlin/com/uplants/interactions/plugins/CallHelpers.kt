package com.uplants.interactions.plugins

import com.uplants.interactions.models.ErrorResponse
import com.uplants.interactions.service.AuthVerifier
import com.uplants.interactions.service.ServiceResult
import io.ktor.http.HttpStatusCode
import io.ktor.server.application.ApplicationCall
import io.ktor.server.response.respond

/** Small helpers shared by the routes: who is calling, and how results and errors are sent back. */

internal fun ApplicationCall.bearerToken(): String? =
    request.headers["Authorization"]
        ?.takeIf { it.startsWith("Bearer ", ignoreCase = true) }
        ?.substring(7)?.trim()
        ?.takeIf { it.isNotEmpty() }

/** The logged-in user's id, or null after answering 401. */
internal suspend fun ApplicationCall.requireUser(auth: AuthVerifier): String? {
    val token = bearerToken()
    if (token == null) {
        respondError(HttpStatusCode.Unauthorized, "Log in first")
        return null
    }
    val userId = auth.userIdFor(token)
    if (userId == null) respondError(HttpStatusCode.Unauthorized, "Session expired, log in again")
    return userId
}

/** The user's id if a valid token was sent, otherwise null (visitor). */
internal suspend fun ApplicationCall.optionalUser(auth: AuthVerifier): String? = bearerToken()?.let { auth.userIdFor(it) }

internal suspend inline fun <reified T : Any> ApplicationCall.respondResult(result: ServiceResult<T>) = when (result) {
    is ServiceResult.Ok -> if (result.value is Unit) respond(result.status) else respond(result.status, result.value)
    is ServiceResult.Fail -> respondError(result.status, result.message)
}

internal suspend fun ApplicationCall.respondError(status: HttpStatusCode, message: String) =
    respond(status, ErrorResponse(message))
