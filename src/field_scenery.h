#pragma once

#include <cstdint>
#include <initializer_list>

namespace buus_fury::scenery {

struct SourceTile {
    int x, y;
    constexpr SourceTile(int tx, int ty) : x(tx), y(ty) {}
};

// Papaya Island airfield. The last chunk has four unused columns.
// Continue the rocky bank and its diagonal shoreline behind the palms.
// The lower water strip has scattered glints, independent of the sand.
constexpr SourceTile papaya_source(std::uint32_t resource, int x, int y) {
    if (x < -15 || x >= 75 || (x >= 0 && x < 60) || y < 24 || y >= 85)
        return {-1, -1};
    const int depth = x < 0 ? -x : x - 59;
    const int shore = (x < 0 ? 69 : 72) - (depth < 6 ? depth : 6);
    if (resource == 0x0824BDD0u && y < 35)
        return {8 + (x + 16) % 8, y};
    if (resource == 0x0824BDD0u && y < 84)
        return {(x + 15) % 3, 39 + y % 3};
    if (resource == 0x0824BA40u && y >= shore) {
        if (depth < 6 && y < shore + 3)
            return {x < 0 ? 0 : 17, 69 + y - shore};
        if (depth >= 6 && y < shore + 2)
            return {depth == 6 ? (x < 0 ? 13 : 4) : 5 + (x + 16) % 4, 73 + y - shore};
        return {4 + (x + 16) % 16, 75 + (y - 60) % 8};
    }
    return {-1, -1};
}

// The school ends at column 39. Carry the grass past the building,
// leaving its corners visible, and continue the front garden wall.
constexpr SourceTile campus_source(std::uint32_t resource, int x, int y) {
    if (y < 0 || y >= 30 || x < -15 || x >= 55 || (x >= 0 && x < 40))
        return {-1, -1};
    const int phase = (x + 16) % 8;
    if (resource == 0x08271878u) return {phase, y % 4};
    if (resource == 0x08271520u && y >= 24) return {phase, y};
    return {-1, -1};
}

// East District forest. The playable width excludes the padding in the
// last chunk. Keep each donor inside its own resource and layer.
constexpr SourceTile district_source(std::uint32_t resource, int x, int y) {
    if (x < -15 || y < 0) return {-1, -1};
    const auto phase = [](int v, int n) { return (v % n + n) % n; };
    const auto outside = [=](int w, int h) {
        return y < h && (x < 0 || (x >= w && x < w + 15));
    };
    // Two rows of crowns interlock at a five-tile offset.
    const int crown = phase(x + (y / 5 % 2 ? 0 : 5), 10);
    switch (resource) {
    case 0x08286CFCu:
        if (outside(60, 40) && (x >= 60 || y >= 7))
            return {50 + crown, 35 + y % 5};
        break;
    case 0x082873C8u:
        if (outside(60, 40)) {
            if (x < 0 && y < 8) return {0, y};
            return {52 + phase(x, 8), 36 + y % 4};
        }
        break;
    case 0x082862E4u:
        // Finish the west-facing opening with a complete crown, including
        // its transparent corners, instead of cutting along a tile column.
        if (x >= -5 && x < 0 && y >= 20 && y < 30)
            return {x + 5, y - 10};
        if (x >= -5 && x < 0 && y >= 30 && y < 33)
            return {x + 10, y};
        if (outside(40, 40)) return {30 + crown, 35 + y % 5};
        break;
    case 0x08286728u:
        if (x >= -5 && x < 0 && y >= 20 && y < 30)
            return {x + 5, y - 10};
        if (x >= -5 && x < 0 && y >= 30 && y < 33)
            return {x + 10, y};
        if (outside(40, 40)) return {32 + phase(x, 8), 36 + y % 4};
        break;
    case 0x08284F9Cu:
        if (x >= 40 && outside(40, 60))
            return {35 + x % 5, 15 + phase(y + (x % 10 < 5 ? 0 : 5), 10)};
        break;
    case 0x08285A10u:
        if (outside(40, 60)) {
            if (x < 0 && y >= 12) return {phase(x, 3), 12 + y % 4};
            return {29 + phase(x, 8), 7 + y % 4};
        }
        break;
    case 0x08283830u:
        if (outside(30, 60)) return {20 + crown, 55 + y % 5};
        break;
    case 0x08283D90u:
        if (outside(30, 60)) return {22 + phase(x, 8), 56 + y % 4};
        break;
    }
    return {-1, -1};
}

// Resolve only the blank margin of a known field. The caller still checks
// the authored chunk, tile transparency and layer before using this source.
constexpr SourceTile training_source(std::uint32_t resource, int x, int y) {
    if (x < -15 || y < 0) return {-1, -1};
    auto phase_of = [](int v, int period) { return (v % period + period) % period; };
    switch (resource) {
    // Other World training field: only the first 41 columns of the
    // two-chunk map are painted. Continue the southern woodland in
    // staggered rows. Finish the west trail under a whole tree crown.
    case 0x08292C88u:
        if ((x < 0 || (x >= 41 && x < 56)) && y < 43) {
            if (x >= -13 && x < 0 && y >= 12 && y <= 20)
                return SourceTile(x + 13, y + 10);
            const int phase = ((y + 9) / 5) % 2 ? 5 : 0;
            return SourceTile(phase_of(x + phase, 10),
                          36 + phase_of(y - 36, 5));
        }
        break;
    case 0x082932D0u:
        // Carry the diagonal dirt edge beneath the last canopy.
        if (x >= -7 && x < 0 && y >= 11 && y <= 19)
            return SourceTile(x + 7, y + 4);
        if ((x < 0 || (x >= 41 && x < 56)) && y < 43)
            return SourceTile(24 + phase_of(x, 8), 36 + phase_of(y, 4));
        break;
    // East District 439. Carry the staggered tree belt west by one
    // half-crown per row. The intact southern edge of the same tree
    // appears at columns 34..43 of the north grove.
    case 0x08287AACu:
        if (x < 0 && y < 41) {
            const int stagger = phase_of(x, 10) < 5 ? 0 : 5;
            return SourceTile(phase_of(x, 5), 11 + phase_of(y - 11 + stagger, 10));
        }
        if (x < 0 && y < 45)
            return SourceTile(34 + phase_of(x + 5, 10), y - 41);
        break;
    // Continue the eastern shore with foam from the same water layer.
    // The headland projects one tile farther east on rows 25 through 36.
    case 0x082882FCu:
        if (x >= 60 && x < 75 && y >= 12 && y < 60) {
            if (y < 14) return SourceTile(5 + phase_of(x - 60, 4), 54 + y - 12);
            if (x == 60 && y >= 25 && y <= 36) return SourceTile(58, 40);
            if (x == 60 && y == 37) return SourceTile(58, 42);
            return SourceTile(50 + phase_of(x, 8), 51 + y % 4);
        }
        break;
    case 0x08288CB8u:
        if (x >= 60 && x < 75 && y < 60)
            return SourceTile(phase_of(x, 8), y % 4);
        if (x < 0 && y < 60) {
            if (y >= 43 && y < 48 && phase_of(x, 10) >= 5)
                return SourceTile(phase_of(x, 5), y - 5);
            return SourceTile(phase_of(x, 8), y % 4);
        }
        break;
    // The following two arenas have different tile sets and different
    // painted widths. Continue the canopy above the same layer of grass.
    // In the second field a complete crown spans two staggered rows.
    case 0x0829213Cu:
        if ((x < 0 || (x >= 47 && x < 62)) && y < 34) {
            const int tx = phase_of(x + ((y / 5) % 2) * 5, 10);
            const int ty = y % 5;
            if (ty == 3 && tx >= 8) return SourceTile(tx - 5, tx == 8 ? 8 : 28);
            if (ty == 4 && tx >= 6) return SourceTile(tx - 5, 9);
            return SourceTile(tx, ty);
        }
        break;
    case 0x08292680u:
        if ((x < 0 || (x >= 47 && x < 62)) && y < 34)
            return SourceTile(16 + phase_of(x, 8), y % 4);
        break;
    // The third field has a dense southern tree belt, with an unbroken
    // ten-column span in rows 33..37. Preserve the exit at column 40.
    case 0x08291750u:
        if ((x < 0 || (x >= 41 && x < 56)) && y < 38) {
            const int phase = ((y + 2) / 5) % 2 ? 0 : 5;
            return SourceTile(phase_of(x + phase, 10), 33 + phase_of(y - 33, 5));
        }
        break;
    case 0x08291B38u:
        if ((x < 0 || (x >= 41 && x < 56)) && y < 38)
            return SourceTile(16 + phase_of(x, 8), y % 4);
        break;
    }
    return {-1, -1};
}

// Only a verified strip of continuous terrain may cross an unknown boundary.
// A missing chunk is not an empty tile. Require the blank prefix to reach
// the resource edge and the same period on three adjacent rows.
template<class ReadTile>
bool continue_strip(int x, int y, int width, int height, ReadTile read,
                    std::uint16_t* out) {
    if (width < 32 || y < 1 || y + 1 >= height ||
        x < -15 || x >= width + 15 || (x >= 32 && x < width - 32))
        return false;
    const bool left = x < width / 2;
    const int distance = left ? x : width - 1 - x;
    auto sample = [&](int position, int row, std::uint16_t& tile) {
        return read(left ? position : width - 1 - position, row, &tile);
    };
    int edge = 0;
    for (; edge < 32; ++edge) {
        std::uint16_t tile;
        if (!sample(edge, y, tile)) return false;
        if (tile) break;
    }
    if (edge >= 32 || distance >= edge || edge - distance > 15) return false;
    for (int dy : {-1, 1}) {
        for (int i = 0; i < edge; ++i) {
            std::uint16_t tile;
            if (!sample(i, y + dy, tile) || tile) return false;
        }
    }
    for (int period = 1; period <= 8 && edge + 3 * period <= width; ++period) {
        bool ok = true;
        const int length = period < 4 ? 12 : 3 * period;
        if (edge + length > width) break;
        for (int dy = -1; dy <= 1 && ok; ++dy) {
            for (int i = 0; i < length - period; ++i) {
                std::uint16_t a, b;
                if (!sample(edge + i, y + dy, a) || !a ||
                    !sample(edge + i + period, y + dy, b) || a != b) {
                    ok = false;
                    break;
                }
            }
        }
        if (ok) {
            const int phase = ((distance - edge) % period + period) % period;
            return sample(edge + phase, y, *out);
        }
    }
    return false;
}

} // namespace buus_fury::scenery
