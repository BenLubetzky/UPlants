package com.uplants.notifications

import io.ktor.client.request.delete
import io.ktor.client.request.get
import io.ktor.client.request.post
import io.ktor.client.statement.bodyAsText
import io.ktor.http.HttpStatusCode
import io.ktor.server.testing.testApplication
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

/** Only checks that answer before calling Supabase, so no database is needed. */
class ApplicationTest {

    @Test
    fun `health check answers`() = testApplication {
        application { module() }
        val response = client.get("/health")
        assertEquals(HttpStatusCode.OK, response.status)
        assertTrue(response.bodyAsText().contains("notifications-service"))
        assertEquals(HttpStatusCode.OK, client.get("/api/notifications/health").status)
    }

    @Test
    fun `everything else needs login`() = testApplication {
        application { module() }
        assertEquals(HttpStatusCode.Unauthorized, client.get("/api/notifications").status)
        assertEquals(HttpStatusCode.Unauthorized, client.get("/api/notifications/unread-count").status)
        assertEquals(HttpStatusCode.Unauthorized, client.post("/api/notifications/read").status)
        assertEquals(HttpStatusCode.Unauthorized, client.post("/api/notifications/12/read").status)
        assertEquals(HttpStatusCode.Unauthorized, client.delete("/api/notifications/12").status)
    }

    @Test
    fun `bad input is refused before calling the database`() = testApplication {
        application { module() }
        assertEquals(HttpStatusCode.BadRequest, client.get("/api/notifications?limit=500").status)
        assertEquals(HttpStatusCode.BadRequest, client.get("/api/notifications?unread_only=maybe").status)
        assertEquals(HttpStatusCode.BadRequest, client.get("/api/notifications?after=abc").status)
    }
}
