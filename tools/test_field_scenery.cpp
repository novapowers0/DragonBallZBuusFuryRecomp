#include "../src/field_scenery.h"
#include <cassert>
#include <array>

int main() {
    using buus_fury::scenery::papaya_source;
    for (int x = -16; x <= 75; ++x) {
        for (int y = 0; y < 96; ++y) {
            const bool edge = x >= -15 && x < 75 && (x < 0 || x >= 60);
            const auto bank = papaya_source(0x0824BDD0u, x, y);
            const auto sea = papaya_source(0x0824BA40u, x, y);
            assert((bank.x >= 0) == (edge && y >= 24 && y < 84));
            if (bank.x >= 0 && y < 35) assert(bank.x >= 8 && bank.x < 16 && bank.y == y);
            if (bank.x >= 0 && y >= 35) assert(bank.x < 3 && bank.y >= 39 && bank.y <= 41);
            if (sea.x >= 0) assert(edge && y >= 63 && y < 85 && sea.x < 20 && sea.y >= 69 && sea.y <= 82);
            assert(papaya_source(0x0824B324u, x, y).x < 0);
        }
    }
    assert(papaya_source(0x0824BA40u, -1, 68).y == 69);
    assert(papaya_source(0x0824BA40u, 60, 71).x == 17);
    using buus_fury::scenery::training_source;
    using buus_fury::scenery::campus_source;
    for (int x = -16; x <= 55; ++x) {
        for (int y = -1; y <= 30; ++y) {
            const bool edge = x >= -15 && x < 55 && (x < 0 || x >= 40) && y >= 0 && y < 30;
            const auto grass = campus_source(0x08271878u, x, y);
            const auto wall = campus_source(0x08271520u, x, y);
            assert((grass.x >= 0) == edge);
            assert((wall.x >= 0) == (edge && y >= 24));
            if (edge) assert(grass.x < 8 && grass.y == y % 4);
            if (wall.x >= 0) assert(wall.x % 2 == (x + 16) % 2 && wall.y == y);
            assert(campus_source(0x082716FCu, x, y).x < 0);
        }
    }
    struct Field { std::uint32_t trees, grass; int width, height; };
    using buus_fury::scenery::district_source;
    for (const Field f : {Field{0x08286CFCu, 0x082873C8u, 60, 40},
                          Field{0x082862E4u, 0x08286728u, 40, 40},
                          Field{0x08284F9Cu, 0x08285A10u, 40, 60},
                          Field{0x08283830u, 0x08283D90u, 30, 60}}) {
        for (auto layer : {f.trees, f.grass}) {
            for (int y = -1; y <= f.height; ++y) {
                for (int x = -16; x <= f.width + 15; ++x) {
                    const auto t = district_source(layer, x, y);
                    const bool outside = x >= -15 && x < f.width + 15 &&
                        (x < 0 || x >= f.width) && y >= 0 && y < f.height;
                    const bool water = x < 0 && (layer == 0x08284F9Cu ||
                        (layer == 0x08286CFCu && y < 7));
                    assert((t.x >= 0) == (outside && !water));
                    if (t.x >= 0) assert(t.x < f.width && t.y >= 0 && t.y < f.height);
                }
            }
        }
    }
    assert(district_source(0u, -1, 0).x < 0);
    for (const Field f : {Field{0x08292C88u, 0x082932D0u, 41, 43},
                          Field{0x0829213Cu, 0x08292680u, 47, 34},
                          Field{0x08291750u, 0x08291B38u, 41, 38}}) {
        for (auto layer : {f.trees, f.grass}) {
            for (int y = -1; y <= f.height; ++y) {
                for (int x = -16; x <= f.width + 15; ++x) {
                    const auto tile = training_source(layer, x, y);
                    const bool margin = (x < 0 || x >= f.width) &&
                        x >= -15 && x < f.width + 15 && y >= 0 && y < f.height;
                    assert((tile.x >= 0) == margin);
                    if (margin)
                        assert(tile.x < f.width && tile.y >= 0 && tile.y < f.height);
                }
            }
        }
    }
    for (int x = -16; x <= 75; ++x) {
        for (int y = -1; y <= 64; ++y) {
            for (auto layer : {0x08287AACu, 0x08288CB8u, 0x082882FCu}) {
                const auto t = training_source(layer, x, y);
                const int height = layer == 0x08287AACu ? 45 : 60;
                const bool left = layer != 0x082882FCu && x >= -15 && x < 0;
                const bool right = layer != 0x08287AACu && x >= 60 && x < 75;
                const bool outside = (left || right) && y < height &&
                    y >= (layer == 0x082882FCu ? 12 : 0);
                assert((t.x >= 0) == outside);
                if (outside) assert(t.x < 60 && t.y >= 0 && t.y < 60);
            }
        }
    }
    assert(training_source(0x08287AACu, -1, 41).x == 38);
    assert(training_source(0x08287AACu, -1, 31).y == 16);
    assert(training_source(0x08288CB8u, -1, 43).y == 38);
    assert(training_source(0x082882FCu, 60, 26).x == 58);
    assert(training_source(0x082882FCu, 61, 26).x >= 50);
    assert(training_source(0x082882FCu, 61, 26).y < 55);
    assert(training_source(0u, -1, 10).x < 0);
    assert(training_source(0x08291750u, -1, 33).x == 9);
    assert(training_source(0x0829213Cu, -1, 3).y == 28);
    using buus_fury::scenery::continue_strip;
    std::array<std::array<std::uint16_t, 64>, 5> rows{};
    for (int row = 0; row < 5; ++row)
        for (int x = 4; x < 60; ++x)
            rows[row][x] = 1 + x % 4 + row * 16;
    int missing = -1;
    auto read = [&](int x, int y, std::uint16_t* out) {
        assert(x >= 0 && x < 64 && y >= 0 && y < 5);
        if (x == missing) return false;
        *out = rows[y][x];
        return true;
    };
    std::uint16_t tile = 0;
    for (int x : {-11, -1, 0, 3, 60, 63, 64, 74}) {
        assert(continue_strip(x, 2, 64, 5, read, &tile));
        assert(tile == 33 + (x + 64) % 4);
    }
    for (int x : {-12, 4, 20, 59, 75})
        assert(!continue_strip(x, 2, 64, 5, read, &tile));
    assert(!continue_strip(2, 0, 64, 5, read, &tile));
    missing = 8;
    assert(!continue_strip(-1, 2, 64, 5, read, &tile));
    missing = -1;
    rows[1][12] = 99;
    assert(!continue_strip(0, 2, 64, 5, read, &tile));
    rows[2][15] = 0;
    assert(!continue_strip(15, 2, 64, 5, read, &tile));
    rows[3][62] = 1;
    assert(!continue_strip(63, 2, 64, 5, read, &tile));
}
