// Outfits against a real cartridge image: every drawing the game can ask for
// exists, unpacks, and only the garment's colours differ from the original.
//   g++ -std=c++20 -Isrc tools/test_outfits.cpp src/outfits.cpp -o test_outfits && ./test_outfits <rom.gba>
#include "outfits.h"
#include "graphics_codec.h"

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <set>

using namespace buus_fury;
#define CHECK(x) do { if (!(x)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #x); std::exit(1); } } while (0)

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream in(argv[1], std::ios::binary);
    std::vector<std::uint8_t> rom((std::istreambuf_iterator<char>(in)), {});
    const auto source = rom;
    outfits::extend_rom(rom);
    CHECK(std::equal(source.begin(), source.end(), rom.begin()));
    CHECK(rom.size() < 0x1000000);
    const auto u32 = [&](std::uint32_t a) { return rom_u32(rom.data(), rom.size(), a - 0x08000000u); };
    const auto pixels = [&](std::uint32_t container) {
        std::vector<std::uint8_t> out(u32(container + 4));
        CHECK(!out.empty() && out.size() <= 0x4000);
        CHECK(decode_graphics(rom.data(), rom.size(), container - 0x08000000u, out.data(), out.size()));
        return out;
    };
    int frames = 0, changed = 0, kept = 0;
    for (int who = 0; who < outfits::kCharacters; ++who)
        for (int look = 0; look < outfits::choice_count(who); ++look) {
            outfits::set_choice(who, look);
            for (int gfx = 106; gfx <= 283; ++gfx) {
                const std::uint32_t entry = 0x086B6BDCu + 4u * gfx - 40u;
                std::uint32_t def = 0;
                const std::uint32_t own = u32(entry);
                CHECK(!outfits::sprite_read(own + 4u, &def));
                if (!outfits::sprite_read(own, &def)) continue;
                std::uint32_t again = 0;
                CHECK(!outfits::sprite_read(def, &again));  // already the chosen one
                CHECK(look != 0);
                CHECK(u32(def) == u32(own) && u32(def + 4) == u32(own + 4));
                for (std::uint32_t s = 0; s < (u32(def) & 0xFF); ++s) {
                    const std::uint32_t a = u32(def + 0x54 + 4 * s), o = u32(own + 0x54 + 4 * s);
                    if (!o && !a) continue;
                    CHECK(a && (!o || u32(a) >= u32(o)));
                    kept += who == outfits::Gohan && a == o;
                    for (std::uint32_t f = 0; f < u32(a) * 4; ++f) {
                        const std::uint32_t fr = u32(a + 4 + 4 * f), fo = o && f < u32(o) * 4 ? u32(o + 4 + 4 * f) : 0;
                        ++frames;
                        for (std::uint32_t p = 0; p < u32(fr); ++p) {
                            const auto now = pixels(u32(fr + 16 + 12 * p));
                            if (who == outfits::Gohan) continue;
                            const auto was = pixels(u32(fo + 16 + 12 * p));
                            CHECK(was.size() == now.size());
                            for (std::size_t i = 0; i < now.size(); ++i) {
                                CHECK((now[i] == 0) == (was[i] == 0));
                                changed += now[i] != was[i];
                            }
                        }
                    }
                }
            }
            outfits::set_choice(who, 0);
        }
    CHECK(frames > 1000 && changed > 10000);
    std::printf("outfits OK: %d frames, %d dyed pixels, %d Gohan slots kept, image %zu bytes\n",
                frames, changed, kept, rom.size());
}
