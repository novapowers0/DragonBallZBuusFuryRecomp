#include "gameplay_aids.h"

#include <algorithm>
#include <cstdio>
#include <cstring>
#include <iterator>
#include <string>

#include "buus_fury_extended_view.h"
#include "guest_memory.h"
#include "host_overlay.h"
#include "launcher_i18n.h"
#include "outfits.h"
#include "recomp_runtime_ui.h"
#include "runtime_arm.h"
#include "runtime_bus_bridge.h"

extern "C" unsigned g_ws_extra_left;

namespace buus_fury::aids {

bool g_always_run = false;
bool g_fast_scenes = false;

namespace {

using gbarecomp::HostOverlay;
using gbarecomp::OverlayColor;
using gbarecomp::OverlaySpace;

constexpr std::uint32_t kWorld = 0x0300197Cu;         // world, area
constexpr std::uint32_t kCameraLeft = 0x030019BCu, kCameraTop = 0x030019C0u;
constexpr std::uint32_t kEnemyList = 0x03001BB0u;     // count, then pointers
constexpr std::uint32_t kMaxEnemies = 16u;
constexpr std::uint32_t kEnemyX = 0x1A0u, kEnemyY = 0x1A4u;  // 24.8
constexpr std::uint32_t kEnemyType = 0x224u;          // -> type record, max HP at +4
constexpr std::uint32_t kEnemyHp = 0x28Cu;            // HP << 10
constexpr std::uint32_t kEnemyTypes = 0x08711274u, kEnemyTypeBytes = 28u, kEnemyTypeCount = 150u;
constexpr std::uint32_t kSupplies = 0x0300106Au;      // one count per item
constexpr std::uint32_t kStoryFlags = 0x030010BDu;
constexpr std::uint32_t kRecords = 0x03001560u, kRecordBytes = 0x68u;
constexpr std::uint32_t kLevelXp = 0x086B7084u;       // XP for level 50 + i, 151 entries
constexpr int kHerculeFirst = 43, kHerculeCount = 25, kZFirst = 68, kZCount = 15;

enum EnemyHealth { kOff, kWhenHurt, kAlways };
int g_enemy_health = kOff;
std::uint64_t g_scene_skip_at = 0;

const char* const kHealthChoices[] = {"Off", "When hurt", "Always"};
const char* const kColorChoices[] = {"Original", "Blue", "Red", "Green", "Purple", "Black", "White"};
const char* const kGohanChoices[] = {"Original", "School clothes", "Kai robe", "Orange gi",
                                     "Great Saiyaman", "Saiyaman, no helmet"};
constexpr const char* kOutfitKeys[] = {"game.outfit.goku", "game.outfit.gohan", "game.outfit.goten",
                                       "game.outfit.trunks", "game.outfit.vegeta"};

constexpr RecompRuntimeUiItem row(const char* key, const char* section, const char* label,
                                  const char* description, RecompRuntimeUiItemType type) {
    RecompRuntimeUiItem item{};
    item.key = key;
    item.section = section;
    item.label = label;
    item.description = description;
    item.type = type;
    return item;
}
template <std::size_t N>
constexpr RecompRuntimeUiItem pick(const char* key, const char* section, const char* label,
                                   const char* description, const char* const (&choices)[N]) {
    RecompRuntimeUiItem item = row(key, section, label, description, RECOMP_RUNTIME_UI_CHOICE);
    item.maximum = static_cast<int>(N) - 1;
    item.step = 1;
    item.choices = choices;
    item.choice_count = N;
    return item;
}

// Labels in English; the Spanish is in ui_text_es.h.
const RecompRuntimeUiItem kItems[] = {
    pick("game.enemy_health", "Adventure", "Enemy health bar",
         "Draws each enemy's remaining health over its head.", kHealthChoices),
    row("game.always_run", "Adventure", "Always run",
        "Walk 1.5 times faster without holding L. Hold L to walk.", RECOMP_RUNTIME_UI_BOOL),
    row("game.fast_scenes", "Adventure", "Fast scenes",
        "Holding Select in a scene also speeds the game up.", RECOMP_RUNTIME_UI_BOOL),
    pick(kOutfitKeys[0], "Adventure/Outfits", "Goku",
         "Changes the drawing only, never the save.", kColorChoices),
    pick(kOutfitKeys[1], "Adventure/Outfits", "Gohan",
         "Drawings of the game itself. A few moves keep the original outfit.", kGohanChoices),
    pick(kOutfitKeys[2], "Adventure/Outfits", "Goten",
         "Changes the drawing only, never the save.", kColorChoices),
    pick(kOutfitKeys[3], "Adventure/Outfits", "Trunks",
         "Changes the drawing only, never the save.", kColorChoices),
    pick(kOutfitKeys[4], "Adventure/Outfits", "Vegeta",
         "Changes the drawing only, never the save.", kColorChoices),
    row("info.level.0", "Adventure/Progress", "Goku", "Level and experience left for the next one.",
        RECOMP_RUNTIME_UI_TEXT),
    row("info.level.1", "Adventure/Progress", "Gohan", "Level and experience left for the next one.",
        RECOMP_RUNTIME_UI_TEXT),
    row("info.level.2", "Adventure/Progress", "Goten", "Level and experience left for the next one.",
        RECOMP_RUNTIME_UI_TEXT),
    row("info.level.3", "Adventure/Progress", "Trunks", "Level and experience left for the next one.",
        RECOMP_RUNTIME_UI_TEXT),
    row("info.level.4", "Adventure/Progress", "Vegeta", "Level and experience left for the next one.",
        RECOMP_RUNTIME_UI_TEXT),
    row("info.hercule", "Adventure/Progress", "Hercule exhibits",
        "Pieces for the Exhibit Hall that you carry, out of 25.", RECOMP_RUNTIME_UI_TEXT),
    row("info.hercule_left", "Adventure/Progress", "Hercule: missing",
        "Numbers of the pieces you do not carry.", RECOMP_RUNTIME_UI_TEXT),
    row("info.z", "Adventure/Progress", "Z-Fighter exhibits",
        "Pieces for the Exhibit Hall that you carry, out of 15.", RECOMP_RUNTIME_UI_TEXT),
    row("info.z_left", "Adventure/Progress", "Z-Fighters: missing",
        "Numbers of the pieces you do not carry.", RECOMP_RUNTIME_UI_TEXT),
};

const char* tr(const char* english) { return launcher_i18n_text(english); }

std::string exhibits_left(gba::GbaBus* bus, int first, int count, int* found) {
    std::string left;
    *found = 0;
    for (int i = 0; i < count; ++i) {
        if (mem8(bus, kSupplies + first + i)) { ++*found; continue; }
        const int from = i + 1;
        while (i + 1 < count && !mem8(bus, kSupplies + first + i + 1)) ++i;
        left += (left.empty() ? "" : ", ") + std::to_string(from);
        if (i + 1 > from) left += "-" + std::to_string(i + 1);
    }
    return left.empty() ? tr("None") : left;
}

bool on_screen(gba::GbaBus* bus, const HostOverlay& ov, std::uint32_t actor, float* x, float* y) {
    const auto camera_x = static_cast<std::int32_t>(mem32(bus, kCameraLeft));
    const auto camera_y = static_cast<std::int32_t>(mem32(bus, kCameraTop));
    *x = static_cast<std::int32_t>(mem32(bus, actor + kEnemyX)) / 256.0f - camera_x + g_ws_extra_left + 8;  // x is the left foot
    *y = static_cast<std::int32_t>(mem32(bus, actor + kEnemyY)) / 256.0f - camera_y;
    return *x > -8 && *x < ov.view_width() + 8 && *y > 0 && *y < ov.view_height() + 24;
}

void draw_bar(HostOverlay& ov, float x, float y, float part) {
    const float w = 22, h = 3;
    ov.fill_rect(x - w / 2 - 1, y - 1, w + 2, h + 2, 1, {0, 0, 0, 200}, OverlaySpace::View);
    const OverlayColor color = part > 0.5f ? OverlayColor{70, 210, 70, 255}
        : part > 0.25f ? OverlayColor{240, 190, 40, 255} : OverlayColor{230, 50, 40, 255};
    if (part > 0) ov.fill_rect(x - w / 2, y, std::max(1.0f, w * part), h, 0, color, OverlaySpace::View);
}

}  // namespace

const void* menu_items() { return kItems; }
std::size_t menu_item_count() { return std::size(kItems); }

int menu_get(const char* key, int* value) {
    if (!std::strcmp(key, "game.enemy_health")) *value = g_enemy_health;
    else if (!std::strcmp(key, "game.always_run")) *value = g_always_run;
    else if (!std::strcmp(key, "game.fast_scenes")) *value = g_fast_scenes;
    else {
        for (int c = 0; c < outfits::kCharacters; ++c)
            if (!std::strcmp(key, kOutfitKeys[c])) { *value = outfits::choice(c); return 1; }
        return 0;
    }
    return 1;
}

int menu_set(const char* key, int value) {
    if (!std::strcmp(key, "game.enemy_health")) g_enemy_health = std::clamp(value, 0, 2);
    else if (!std::strcmp(key, "game.always_run")) g_always_run = value != 0;
    else if (!std::strcmp(key, "game.fast_scenes")) g_fast_scenes = value != 0;
    else {
        for (int c = 0; c < outfits::kCharacters; ++c)
            if (!std::strcmp(key, kOutfitKeys[c])) { outfits::set_choice(c, value); return 1; }
        return 0;
    }
    return 1;
}

int menu_enabled(const char* key) { return std::strncmp(key, "info.", 5) != 0; }

int menu_text(const char* key, char* out, std::size_t size) {
    gba::GbaBus* bus = gbarecomp::active_bus();
    if (!bus || std::strncmp(key, "info.", 5)) return 0;
    // Zeroed records: no game loaded yet.
    if (!mem16(bus, kRecords + 0x18u)) return std::snprintf(out, size, "%s", tr("No game loaded")) > 0;
    if (!std::strncmp(key, "info.level.", 11)) {
        const std::uint32_t xp = mem32(bus, kRecords + kRecordBytes * (key[11] - '0') + 0x24u);
        int step = 0;
        while (step < 150 && xp >= mem32(bus, kLevelXp + 4u * (step + 1))) ++step;
        if (step == 150) return std::snprintf(out, size, "%s 200", tr("Level")) > 0;
        return std::snprintf(out, size, "%s %d, %s %u", tr("Level"), 50 + step, tr("to go"),
                             mem32(bus, kLevelXp + 4u * (step + 1)) - xp) > 0;
    }
    const bool hercule = !std::strncmp(key, "info.hercule", 12);
    const int count = hercule ? kHerculeCount : kZCount;
    int found = 0;
    const std::string left = exhibits_left(bus, hercule ? kHerculeFirst : kZFirst, count, &found);
    if (std::strstr(key, "_left")) return std::snprintf(out, size, "%s", left.c_str()) > 0;
    return std::snprintf(out, size, "%d / %d", found, count) > 0;
}

bool in_play() { return walkable_field(); }

std::uint32_t area_id() {
    gba::GbaBus* bus = gbarecomp::active_bus();
    if (!bus || !in_play()) return 0;
    return 0x10000u | mem16(bus, kWorld);
}

void note_scene_skip() { g_scene_skip_at = g_runtime_vblank_starts; }

bool wants_fast_forward() {
    // The keypad is polled about once per frame; a few frames without a poll
    // are a fade or a load inside the same scene.
    return g_fast_scenes && g_scene_skip_at && g_runtime_vblank_starts - g_scene_skip_at < 30;
}

void draw(HostOverlay* overlay) {
    gba::GbaBus* bus = gbarecomp::active_bus();
    if (!overlay || !bus || !g_enemy_health || !in_play()) return;
    const std::uint32_t count = std::min(mem32(bus, kEnemyList), kMaxEnemies);
    for (std::uint32_t i = 0; i < count; ++i) {
        const std::uint32_t actor = mem32(bus, kEnemyList + 4u + 4u * i);
        const std::uint32_t type = mem32(bus, actor + kEnemyType);
        if (type < kEnemyTypes || type >= kEnemyTypes + kEnemyTypeBytes * kEnemyTypeCount ||
            (type - kEnemyTypes) % kEnemyTypeBytes) continue;
        const std::uint32_t max = mem32(bus, type + 4u);
        const auto raw = static_cast<std::int32_t>(mem32(bus, actor + kEnemyHp));
        const std::uint32_t hp = raw > 0 ? static_cast<std::uint32_t>(raw) >> 10 : 0u;
        float x = 0, y = 0;
        if (hp && hp <= max && (g_enemy_health == kAlways || hp < max) &&
            on_screen(bus, *overlay, actor, &x, &y))
            draw_bar(*overlay, x, y - 32, static_cast<float>(hp) / static_cast<float>(max));
    }
}

}  // namespace buus_fury::aids
