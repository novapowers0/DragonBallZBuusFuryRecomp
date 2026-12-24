#pragma once

#include <cstdint>
#include <vector>

// Outfits: another look for a playable character, drawn only. The form, the
// stats and the save never know about it.
namespace buus_fury::outfits {

enum Character { Goku, Gohan, Goten, Trunks, Vegeta, kCharacters };

// Append the recoloured drawings after the cartridge image in memory. Always
// done, whatever is chosen, so a save state never points at missing graphics.
void extend_rom(std::vector<std::uint8_t>& rom);

int choice(int character);
void set_choice(int character, int value);  // 0 = original
int choice_count(int character);

// For every 32-bit value the game reads: true when it is the drawing of a
// playable character and the chosen outfit uses another one.
bool sprite_read(std::uint32_t value, std::uint32_t* out_value);

}  // namespace buus_fury::outfits
