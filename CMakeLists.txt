cmake_minimum_required(VERSION 3.20)
project(DragonBallZBuusFuryRecomp VERSION 0.1.0 LANGUAGES C CXX)
set(GBARECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/gbarecomp" CACHE PATH "Shared engine")
include("${GBARECOMP_ROOT}/cmake/GbaGame.cmake")
gbarecomp_add_game(DragonBallZBuusFuryRecomp
    CONFIG game.toml DEBUG_PORT 19889 WINDOW_TITLE "DragonBallZBuusFuryRecomp"
    BOXART recomp/launcher/boxart.tga
    SOURCES src/main.cpp
        src/buus_fury_extended_view.cpp
        src/mods/buus_fury_adaptive_view_plugin.cpp)
