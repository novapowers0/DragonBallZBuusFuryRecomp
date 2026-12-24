#pragma once

#include <cstddef>
#include <cstdint>

namespace gbarecomp { class HostOverlay; }

// Optional helps shown over the game or read from it. None of them writes to
// the game: they draw, answer menu rows or ask the host for fast-forward.
namespace buus_fury::aids {

extern bool g_always_run;     // L then walks instead of running
extern bool g_fast_scenes;    // holding Select in a scene also fast-forwards

const void* menu_items();     // RecompRuntimeUiItem[]
std::size_t menu_item_count();
int menu_get(const char* key, int* value);
int menu_set(const char* key, int value);
int menu_enabled(const char* key);
int menu_text(const char* key, char* out, std::size_t size);

void draw(gbarecomp::HostOverlay* overlay);
bool in_play();
std::uint32_t area_id();      // 0 outside ordinary play
bool wants_fast_forward();
void note_scene_skip();       // Select is held in a scene, this frame

}  // namespace buus_fury::aids
