package com.uplants.notifications

import com.uplants.notifications.plugins.configureCORS
import com.uplants.notifications.plugins.configureErrors
import com.uplants.notifications.plugins.configureRouting
import com.uplants.notifications.plugins.configureSerialization
import com.uplants.notifications.service.AuthVerifier
import com.uplants.notifications.service.NotificationsService
import com.uplants.notifications.service.SupabaseClient
import io.ktor.server.application.Application
import io.ktor.server.engine.embeddedServer
import io.ktor.server.netty.Netty

fun main() {
    val port = System.getenv("PORT")?.toIntOrNull() ?: 8085
    embeddedServer(Netty, port = port, host = "0.0.0.0", module = Application::module)
        .start(wait = true)
}

fun Application.module() {
    val supabase = SupabaseClient()
    configureSerialization()
    configureCORS()
    configureErrors()
    configureRouting(NotificationsService(supabase), AuthVerifier(supabase))
}
