// Optional local text pack for the MinGW player. The runtime has already
// authenticated and mapped its original cartridge before runtime_init.
#include "gba_bus.h"
#include "sha1.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <vector>

extern "C" void __real_runtime_init(void*);

namespace {
using Bytes = std::vector<std::uint8_t>;

std::uint32_t word(const Bytes& data, std::size_t offset) {
    std::uint32_t v;
    std::memcpy(&v, data.data()+offset, sizeof v);
    return v;
}

bool apply_text(gba::GbaBus& bus, const std::filesystem::path& path) {
    if (bus.rom_size() != 10514228 ||
        gba::sha1(bus.rom_ptr(),bus.rom_size()).hex() != "ee667f656f6c3a128b9d59c657b3686e58b23eb5")
        return false;
    std::ifstream input(path, std::ios::binary | std::ios::ate);
    if (!input || input.tellg() < 8 || input.tellg() > 1048576) return false;
    Bytes pack(static_cast<std::size_t>(input.tellg()));
    input.seekg(0);
    if (!input.read(reinterpret_cast<char*>(pack.data()), pack.size()) ||
        std::memcmp(pack.data(),"BFE1",4))
        return false;
    // Keep v5 and v6 for deterministic playback of previously recorded routes.
    const auto hash = gba::sha1(pack.data(),pack.size()).hex();
    const bool aliases = hash == "c1903b481ef8a0ba5b9a54d3f97ccf1c17defe2d" ||
                         hash == "921f4103ea3097ede722404cc53197960ca6a32c";
    if (!aliases && hash != "afc0b4227a67ec4d0164b0e00a93066db841cc80" &&
        hash != "f94926cf67922f3a8f8279f1ce8b12427472cc1c")
        return false;
    const auto count = word(pack,4);
    if (count != (aliases ? 4304u : 4206u) || pack.size() <= 8+count*8) return false;
    // Keep storage alive for the lifetime of the bus. No changes to either file.
    static Bytes localized;
    Bytes copy(bus.rom_ptr(),bus.rom_ptr()+bus.rom_size());
    copy.insert(copy.end(),pack.begin()+8+count*8,pack.end());
    for (unsigned i=0; i<count; ++i) {
        const auto offset = word(pack,8+i*8);
        const auto value = word(pack,12+i*8);
        const bool descriptor = offset >= 0x77c544 && offset < 0x79b6c4;
        const bool pointer = (offset >= 0x6bce8 && offset < 0x6d4e0) ||
                             (offset >= 0x7b5b64 && offset < 0x7b5b80);
        if ((offset&3) || (!descriptor && !pointer)) return false;
        if (pointer && (value < 0x08000000+bus.rom_size() || value >= 0x08000000+copy.size()))
            return false;
        std::memcpy(copy.data()+offset, &value, sizeof value);
    }
    localized.swap(copy);
    bus.set_rom(localized.data(),localized.size());
    return true;
}
}

extern "C" void __wrap_runtime_init(void* handle) {
    const auto* path = _wgetenv(L"BF_SPAIN_TEXT");
    if (path && *path) {
        if (!apply_text(*static_cast<gba::GbaBus*>(handle),path)) {
            std::fprintf(stderr,"[buus-fury] Invalid local Spanish resource or base image\n");
            std::exit(EXIT_FAILURE);
        }
        std::fprintf(stderr,"[buus-fury] locale=es-ES entries=4200\n");
    }
    __real_runtime_init(handle);
}
