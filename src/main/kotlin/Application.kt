package de.htwk_leipzig.ki_landkarte

import de.htwk_leipzig.ki_landkarte.data.dataRoutes
import de.htwk_leipzig.ki_landkarte.user.userRoutes
import io.ktor.server.application.*

fun main(args: Array<String>) {
    io.ktor.server.netty.EngineMain.main(args)
}

fun Application.module() {
    dataRoutes()
    userRoutes()
}
