#include "outfits.h"

#include <algorithm>
#include <array>
#include <cstdio>
#include <map>
#include <unordered_map>

#include "graphics_codec.h"

namespace buus_fury::outfits {
namespace {

// Every sprite is found through one function, 0x0801713C: form -> graphics id
// -> definition, from this table. The actor then keeps the pointer, so it is
// translated each time it is read: a change shows on the next movement, and a
// state saved in one outfit follows the outfit chosen when it is loaded. A
// definition is {u8 slot count, ..., slot pointers at +0x54}; a slot is
// {u32 frames, 4 frame pointers (S N W E) each}; a frame is {u32 pieces, box,
// 12 bytes per piece ending in its graphics container}.
constexpr std::uint32_t kDefinitions = 0x086B6BDCu - 4u * 10u;
constexpr std::uint32_t kRomBase = 0x08000000u;
constexpr std::uint32_t kSlots = 0x54u;
// Past the largest accepted dump (10.5 MB) and below the 16 MB where the
// cartridge's EEPROM answers.
constexpr std::uint32_t kExtraAt = 0x00B00000u;
constexpr std::uint32_t kRomLimit = 0x01000000u;
constexpr int kGraphicsIds = 512;

// Palette indices of each garment, dark to light, and what replaces them.
struct Garment { int count; std::uint8_t shade[4]; };
constexpr Garment kGi{4, {79, 63, 64, 65}}, kTraining{3, {112, 113, 114, 0}},
    kSuit{3, {93, 94, 95, 0}};
constexpr std::uint8_t kColors[][4] = {
    {158, 160, 174, 164},  // blue
    {31, 32, 33, 34},      // red
    {47, 48, 49, 218},     // green
    {85, 86, 88, 90},      // purple
    {111, 112, 113, 114},  // black
    {116, 117, 118, 120},  // white
};
constexpr int kColorCount = 6;

struct Dyed { int gfx; Character who; const Garment* garment; };
constexpr Dyed kDyed[] = {
    {115, Goku, &kGi}, {117, Goku, &kGi}, {118, Goku, &kGi}, {119, Goku, &kGi},
    {120, Goku, &kGi}, {121, Goku, &kGi}, {123, Goten, &kGi}, {124, Goten, &kGi},
    {269, Trunks, &kTraining}, {270, Trunks, &kTraining}, {271, Trunks, &kTraining},
    {279, Vegeta, &kSuit}, {280, Vegeta, &kSuit}, {282, Vegeta, &kSuit}, {283, Vegeta, &kSuit},
};
// Gohan's own cartridge outfits: school, Kai robe, orange gi, Great Saiyaman,
// Saiyaman without helmet. As a Super Saiyan only school and Saiyaman exist.
constexpr int kGohanLooks[] = {107, 108, 110, 111, 112};
constexpr int kGohanSuperLooks[] = {113, 0, 0, 114, 114};

struct Pixels { std::uint32_t at, size; int dyed; };

std::array<int, kCharacters> g_choice{};
std::array<std::uint32_t, kGraphicsIds> g_replacement{};  // gfx -> definition, 0 = own
std::unordered_map<std::uint32_t, int> g_owner;  // definition, own or added -> gfx
std::array<std::uint32_t, kGraphicsIds> g_own_def{};
std::uint32_t g_first_own = 0, g_last_own = 0;    // where the own ones lie
std::array<std::uint32_t, std::size(kDyed)> g_dyed_def{};
std::map<std::pair<int, int>, std::uint32_t> g_gohan_def;  // {own gfx, look gfx}
std::vector<Pixels> g_pixels;
std::vector<std::uint8_t> g_original;  // the appended area before dyeing
std::uint8_t* g_extra = nullptr;

class Builder {
public:
    explicit Builder(std::vector<std::uint8_t>& rom) : rom_(rom) {}

    std::uint32_t u32(std::uint32_t address) const {
        return address < kRomBase ? 0 : rom_u32(rom_.data(), rom_.size(), address - kRomBase);
    }
    std::uint32_t definition(int gfx) const { return u32(kDefinitions + 4u * gfx); }
    int slots(std::uint32_t def) const { return u32(def) & 0xFFu; }

    std::uint32_t reserve(std::uint32_t bytes) {
        const std::size_t at = rom_.size();
        rom_.resize(at + ((bytes + 3u) & ~3u), 0);
        return kRomBase + static_cast<std::uint32_t>(at);
    }
    void put32(std::uint32_t address, std::uint32_t value) {
        for (int i = 0; i < 4; ++i)
            rom_[address - kRomBase + i] = static_cast<std::uint8_t>(value >> (8 * i));
    }
    std::uint32_t copy_definition(std::uint32_t def) {
        const std::uint32_t bytes = kSlots + 4u * slots(def);
        const std::uint32_t out = reserve(bytes);
        for (std::uint32_t i = 0; i < bytes; i += 4) put32(out + i, u32(def + i));
        return out;
    }

    // A full copy of `gfx` whose pixels are raw and can be dyed in place.
    // 0 when the data is not what this cartridge should hold.
    std::uint32_t dyeable(int gfx, int dyed) {
        const std::uint32_t def = definition(gfx);
        const int count = slots(def);
        if (!count || count > 64) return 0;
        const std::uint32_t out = copy_definition(def);
        std::map<std::uint32_t, std::uint32_t> anims, frames, containers;
        for (int s = 0; s < count; ++s) {
            const std::uint32_t anim = u32(def + kSlots + 4u * s);
            if (!anim) continue;
            std::uint32_t& anim_copy = anims[anim];
            if (!anim_copy) {
                const std::uint32_t pointers = u32(anim) * 4u;
                if (!pointers || pointers > 256u) return 0;
                anim_copy = reserve(4u + 4u * pointers);
                put32(anim_copy, pointers / 4u);
                for (std::uint32_t f = 0; f < pointers; ++f) {
                    const std::uint32_t frame = u32(anim + 4u + 4u * f);
                    std::uint32_t& frame_copy = frames[frame];
                    if (!frame_copy && !(frame_copy = copy_frame(frame, containers, dyed))) return 0;
                    put32(anim_copy + 4u + 4u * f, frame_copy);
                }
            }
            put32(out + kSlots + 4u * s, anim_copy);
        }
        return out;
    }

    // `own` with the animations of `look`, keeping its own hit boxes, and its
    // own animation wherever the other outfit was never drawn that far.
    std::uint32_t dressed(int own, int look) {
        const std::uint32_t def = definition(own), other = definition(look);
        const std::uint32_t out = copy_definition(def);
        for (int s = 0; s < slots(def) && s < slots(other); ++s) {
            const std::uint32_t mine = u32(def + kSlots + 4u * s);
            const std::uint32_t theirs = u32(other + kSlots + 4u * s);
            if (theirs && (!mine || u32(theirs) >= u32(mine)))
                put32(out + kSlots + 4u * s, theirs);
        }
        return out;
    }

private:
    std::uint32_t copy_frame(std::uint32_t frame, std::map<std::uint32_t, std::uint32_t>& containers,
                             int dyed) {
        const std::uint32_t pieces = u32(frame);
        if (pieces > 64u) return 0;
        const std::uint32_t out = reserve(8u + 12u * pieces);
        for (std::uint32_t i = 0; i < 8u + 12u * pieces; i += 4) put32(out + i, u32(frame + i));
        for (std::uint32_t p = 0; p < pieces; ++p) {
            const std::uint32_t field = 8u + 12u * p + 8u, container = u32(frame + field);
            std::uint32_t& raw = containers[container];
            if (!raw) {
                const std::uint32_t size = u32(container + 4u);
                if (!size || size > 0x4000u) return 0;
                std::vector<std::uint8_t> pixels(size);
                if (!decode_graphics(rom_.data(), rom_.size(), container - kRomBase,
                                     pixels.data(), size)) return 0;
                raw = reserve(8u + size);
                put32(raw + 4u, size);
                std::copy(pixels.begin(), pixels.end(), rom_.begin() + (raw + 8u - kRomBase));
                g_pixels.push_back({raw + 8u - kRomBase - kExtraAt, size, dyed});
            }
            put32(out + field, raw);
        }
        return out;
    }
    std::vector<std::uint8_t>& rom_;
};

void apply(int character) {
    if (!g_extra) return;
    const int chosen = g_choice[character];
    if (character == Gohan) {
        for (int gfx = 106; gfx <= 114; ++gfx) {
            const int look = !chosen ? 0 : gfx >= 113 ? kGohanSuperLooks[chosen - 1]
                                                      : kGohanLooks[chosen - 1];
            const auto it = g_gohan_def.find({gfx, look});
            g_replacement[gfx] = it == g_gohan_def.end() ? 0 : it->second;
        }
        return;
    }
    for (std::size_t i = 0; i < std::size(kDyed); ++i) {
        if (kDyed[i].who != character) continue;
        g_replacement[kDyed[i].gfx] = chosen ? g_dyed_def[i] : 0;
        if (!chosen) continue;
        std::array<std::uint8_t, 256> dye;
        for (int c = 0; c < 256; ++c) dye[c] = static_cast<std::uint8_t>(c);
        const Garment& garment = *kDyed[i].garment;
        for (int c = 0; c < garment.count; ++c) dye[garment.shade[c]] = kColors[chosen - 1][c];
        if (&garment == &kGi) dye[80] = kColors[chosen - 1][1];
        for (const Pixels& p : g_pixels)
            if (p.dyed == static_cast<int>(i))
                for (std::uint32_t b = 0; b < p.size; ++b)
                    g_extra[p.at + b] = dye[g_original[p.at + b]];
    }
}

}  // namespace

void extend_rom(std::vector<std::uint8_t>& rom) {
    g_extra = nullptr;
    g_pixels.clear();
    g_gohan_def.clear();
    g_replacement = {};
    g_owner.clear();
    if (rom.size() > kExtraAt) return;
    rom.reserve(kExtraAt + 0x300000u);
    rom.resize(kExtraAt, 0xFF);
    Builder build(rom);
    for (std::size_t i = 0; i < std::size(kDyed); ++i)
        g_dyed_def[i] = build.dyeable(kDyed[i].gfx, static_cast<int>(i));
    for (int own = 106; own <= 112; ++own)
        for (int look : kGohanLooks)
            if (own != look) g_gohan_def[{own, look}] = build.dressed(own, look);
    g_gohan_def[{113, 114}] = build.dressed(113, 114);
    g_gohan_def[{114, 113}] = build.dressed(114, 113);
    if (rom.size() > kRomLimit) {
        rom.resize(kExtraAt);
        std::fprintf(stderr, "[buus-fury] outfits unavailable: drawings do not fit\n");
        return;
    }
    g_original.assign(rom.begin() + kExtraAt, rom.end());
    g_extra = rom.data() + kExtraAt;
    const auto own = [&](int gfx, std::uint32_t added) {
        const std::uint32_t def = build.definition(gfx);
        if (g_owner.empty()) g_first_own = g_last_own = def;
        g_owner.emplace(def, gfx);
        g_own_def[gfx] = def;
        if (added) g_owner.emplace(added, gfx);
        g_first_own = std::min(g_first_own, def);
        g_last_own = std::max(g_last_own, def);
    };
    for (std::size_t i = 0; i < std::size(kDyed); ++i) own(kDyed[i].gfx, g_dyed_def[i]);
    for (const auto& [looks, def] : g_gohan_def) own(looks.first, def);
    for (int c = 0; c < kCharacters; ++c) apply(c);
}

int choice(int character) { return g_choice[character]; }
int choice_count(int character) {
    return 1 + (character == Gohan ? static_cast<int>(std::size(kGohanLooks)) : kColorCount);
}

void set_choice(int character, int value) {
    if (character < 0 || character >= kCharacters || value < 0 || value >= choice_count(character))
        return;
    g_choice[character] = value;
    apply(character);
}

bool sprite_read(std::uint32_t value, std::uint32_t* out_value) {
    if ((value < g_first_own || value > g_last_own) &&
        (value < kRomBase + kExtraAt || value >= kRomBase + kRomLimit)) return false;
    const auto it = g_owner.find(value);
    if (it == g_owner.end()) return false;
    const std::uint32_t chosen = g_replacement[it->second];
    *out_value = chosen ? chosen : g_own_def[it->second];
    return *out_value != value;
}

}  // namespace buus_fury::outfits
