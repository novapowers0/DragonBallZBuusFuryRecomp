#pragma once

#include <cstddef>
#include <cstdint>

// The cartridge's graphics containers: {u32 kind, u32 size, data}. Kind 0 is
// raw; kinds 1 and 2 are the variable-bit LZ stream the game's own routine
// (0x03000040 in IWRAM) unpacks.
namespace buus_fury {

inline std::uint32_t rom_u32(const std::uint8_t* rom, std::size_t rom_size, std::size_t at) {
    if (at + 4u > rom_size) return 0;
    return rom[at] | rom[at + 1] << 8 | rom[at + 2] << 16 |
        static_cast<std::uint32_t>(rom[at + 3]) << 24;
}

class GraphicsBitReader {
public:
    GraphicsBitReader(const std::uint8_t* rom, std::size_t size, std::size_t at)
        : rom_(rom), size_(size), at_(at) {}

    std::uint32_t bits(unsigned count) {
        std::uint32_t value = 0;
        while (count--) {
            if (remaining_ == 0) {
                if (at_ + 4u > size_) { ok_ = false; return value; }
                word_ = rom_u32(rom_, size_, at_);
                at_ += 4u;
                remaining_ = 32;
            }
            value = value << 1 | word_ >> 31;
            word_ <<= 1;
            --remaining_;
        }
        return value;
    }
    std::uint32_t gamma() {
        std::uint32_t value = 1;
        do value = value << 1 | bits(1);
        while (bits(1) != 0 && ok_);
        return value;
    }
    bool ok() const { return ok_; }

private:
    const std::uint8_t* rom_;
    std::size_t size_, at_;
    std::uint32_t word_ = 0;
    unsigned remaining_ = 0;
    bool ok_ = true;
};

// Unpack the container at ROM offset `at`, whose size must be `out_size`.
inline bool decode_graphics(const std::uint8_t* rom, std::size_t rom_size, std::size_t at,
                            std::uint8_t* out, std::size_t out_size) {
    if (at + 8u > rom_size || rom_u32(rom, rom_size, at + 4u) != out_size) return false;
    const std::uint32_t kind = rom_u32(rom, rom_size, at);
    if (kind == 0) {
        if (at + 8u + out_size > rom_size) return false;
        for (std::size_t i = 0; i < out_size; ++i) out[i] = rom[at + 8u + i];
        return true;
    }
    if (kind > 2) return false;

    GraphicsBitReader in(rom, rom_size, at + 8u);
    std::size_t n = 0;
    unsigned distance_bits = 8, literal_bits = kind;
    std::uint32_t literal_base = 0, last_distance = 1;
    const auto put = [&](std::uint32_t value) {
        if (n >= out_size) return false;
        out[n++] = static_cast<std::uint8_t>(value);
        return true;
    };
    const auto copy = [&](std::uint32_t distance, std::uint32_t length) {
        if (distance == 0 || distance > n || length > out_size - n) return false;
        for (; length; --length, ++n) out[n] = out[n - distance];
        return true;
    };
    // Every turn reads at least one bit, so a damaged stream ends at the ROM's end.
    while (in.ok()) {
        if (in.bits(1)) {
            if (!put(in.bits(literal_bits) + literal_base)) return false;
        } else if (in.bits(1)) {
            const std::uint32_t code = in.gamma();
            std::uint32_t length;
            if (code == 2) {
                length = in.gamma();
            } else {
                if (code < 3 || distance_bits > 24) return false;
                last_distance = in.bits(distance_bits) + ((code - 3) << distance_bits);
                length = in.gamma();
                if (last_distance >= 0x10000) length += 3;
                else if (last_distance >= 0x37FF) length += 2;
                else if (last_distance >= 0x027F) length += 1;
                else if (last_distance <= 0x007F) length += 4;
            }
            if (!copy(last_distance, length)) return false;
        } else if (!in.bits(1)) {
            if (const std::uint32_t distance = in.bits(7)) {
                last_distance = distance;
                if (!copy(distance, in.bits(2) + 2)) return false;
            } else {
                const unsigned code = in.bits(2);
                if (code == 0) return in.ok() && n == out_size;
                distance_bits = in.bits(code + 3);
            }
        } else if (const int back = static_cast<int>(in.bits(4)) - 1; back == 0) {
            if (!put(0)) return false;
        } else if (back > 0) {
            if (!copy(static_cast<std::uint32_t>(back), 1)) return false;
        } else if (in.bits(1)) {
            do {
                for (int i = 0; i < 256; ++i)
                    if (!put(in.bits(8))) return false;
            } while (in.bits(1) && in.ok());
        } else {
            literal_bits = 7 + in.bits(1);
            literal_base = literal_bits == 7 ? in.bits(8) : 0;
        }
    }
    return false;
}

}  // namespace buus_fury
