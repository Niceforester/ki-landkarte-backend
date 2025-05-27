package de.htwk_leipzig.ki_landkarte.user

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*

fun Application.userRoutes() {
    routing {
        get("/user") {
            call.respondText("Hello User!")
        }
    }
}
