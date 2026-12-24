cmake_minimum_required(VERSION 3.20)
project(DragonBallZBuusFuryRecomp VERSION 1.0.0 LANGUAGES C CXX)
set(GBARECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/gbarecomp" CACHE PATH "Shared engine")
include("${GBARECOMP_ROOT}/cmake/GbaGame.cmake")
gbarecomp_add_game(DragonBallZBuusFuryRecomp
    CONFIG game.toml DEBUG_PORT 19889 WINDOW_TITLE "DragonBallZBuusFuryRecomp"
    BOXART recomp/launcher/boxart.tga
    THEME recomp/launcher/theme.ini
    SOURCES src/main.cpp
        src/buus_fury_extended_view.cpp
        src/gameplay_aids.cpp
        src/outfits.cpp
        src/mods/buus_fury_adaptive_view_plugin.cpp)

# Omit the MinGW COFF symbol table from release packages. Keep symbols in
# development builds for diagnostics, including the quick runtime profile.
if(MINGW AND (NOT DEFINED GBARECOMP_BUILD_PROFILE OR GBARECOMP_BUILD_PROFILE STREQUAL "release"))
    target_link_options(DragonBallZBuusFuryRecomp PRIVATE "$<$<CONFIG:Release>:-Wl,--strip-all>")
endif()

if(MINGW)
    target_sources(DragonBallZBuusFuryRecomp PRIVATE src/spain_text.cpp)
    target_link_options(DragonBallZBuusFuryRecomp PRIVATE "-Wl,--wrap=runtime_init")
endif()
