package de.htwk_leipzig.ki_landkarte.data

import io.ktor.server.application.*
import io.ktor.server.response.*
import io.ktor.server.routing.*

fun Application.dataRoutes() {
    routing {
        get("/data") {
            call.respondText("Hello Data!")
        }
    }
}
