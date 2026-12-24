#pragma once

#include "runtime.h"

// Spanish for the strings this game adds to the in-game menu. The shared menu
// strings live in recomp-ui (launcher_i18n.cpp). Keys must match main.cpp;
// tools/test_ui_text.py checks that none is missing. UTF-8.
namespace buus_fury {

inline constexpr gbarecomp::UiText kUiTextEs[] = {
    {"Characters", "Personajes"},

    {"Fast text (x3)", "Texto rápido (x3)"},
    {"Dialogue prints about three times as fast as the original pace.",
     "Los diálogos se escriben unas tres veces más rápido."},

    {"Damage taken x2 (hard)", "Daño recibido x2 (difícil)"},
    {"Hard mode: every hit costs twice as much HP. Heals are unchanged.",
     "Cada golpe quita el doble de vida. Las curas no cambian."},
    {"Damage taken x0.5 (easy)", "Daño recibido a la mitad (fácil)"},
    {"Easy mode: every hit costs half as much HP. Heals are unchanged.",
     "Cada golpe quita la mitad de vida. Las curas no cambian."},
    {"Slow XP curve (Hard Way)", "Experiencia lenta (difícil)"},
    {"Every experience gain counts half, closer to the Hard Way rebalance.",
     "Ganas la mitad de experiencia, como en el reequilibrio Hard Way."},
    {"EXP x2 (all)", "Experiencia x2"},
    {"Every experience gain counts double for all characters.",
     "Todos los personajes ganan el doble de experiencia."},
    {"EXP x4 (all)", "Experiencia x4"},
    {"Every experience gain counts four times for all characters.",
     "Todos los personajes ganan cuatro veces más experiencia."},
    {"Zenie x2", "Zenies x2"},
    {"Every Zenie you earn counts double. Spending and losses are unchanged.",
     "Ganas el doble de dinero. Lo que gastas no cambia."},
    {"Zenie x4", "Zenies x4"},
    {"Every Zenie you earn counts four times. Spending and losses are unchanged.",
     "Ganas cuatro veces más dinero. Lo que gastas no cambia."},

    {"Max Zenie", "Zenies al máximo"},
    {"Sets your money to 99,999,999. Stays once you save.",
     "Pone tu dinero en 99.999.999. Se queda al guardar."},
    {"Infinite HP (all)", "Vida infinita"},
    {"Keeps every character's HP and max HP at 9999. Stays once you save.",
     "Mantiene la vida de todos y su máximo en 9999. Se queda al guardar."},
    {"Infinite EP (all)", "Energía infinita"},
    {"Keeps every character's EP and max EP at 9999. Stays once you save.",
     "Mantiene la energía de todos y su máximo en 9999. Se queda al guardar."},
    {"Max EXP (all)", "Experiencia al máximo"},
    {"Sets every character's EXP to its maximum. Stays once you save.",
     "Pone la experiencia de todos al máximo. Se queda al guardar."},
    {"Infinite fusion time", "Fusión sin límite de tiempo"},
    {"Holds the fusion timer so a fusion never runs out.",
     "Detiene el reloj de la fusión para que no se acabe."},
    {"All Dragon Balls found", "Todas las Bolas de Dragón"},
    {"Marks every Dragon Ball as collected. Turn it off and save after the "
     "Dragon Ball quest so the story keeps progressing.",
     "Marca todas las bolas como encontradas. Apágalo y guarda tras esa "
     "misión para que la historia siga."},
    {"Walk Anywhere (test tool)", "Atravesar paredes (pruebas)"},
    {"Lets the character walk through walls. You can get stuck: save first.",
     "El personaje atraviesa las paredes. Puedes quedarte atascado: guarda antes."},
    {"All story characters at save pads", "Todos los personajes al guardar"},
    {"Goku, Gohan, Goten, Trunks and Vegeta can be picked from any save pad "
     "(Switch Characters). Stays unlocked once you save.",
     "Elige a Goku, Gohan, Goten, Trunks o Vegeta en cualquier punto de "
     "guardado. Se queda al guardar."},
    {"Gohan: Great Saiyaman form (unused)", "Gohan: Gran Saiyaman (sin usar)"},
    {"Swaps Gohan's Super Saiyan for the unfinished Great Saiyaman form left "
     "in the game. If you save with it, use the next row to undo it.",
     "Cambia el Super Saiyan de Gohan por una forma inacabada del juego. Si "
     "guardas con ella, usa la fila siguiente para deshacerlo."},
    {"Gohan: restore Super Saiyan", "Gohan: recuperar Super Saiyan"},
    {"Puts Super Saiyan back in Gohan's skills (undoes the Great Saiyaman "
     "swap). Turn it off again afterwards.",
     "Devuelve el Super Saiyan a Gohan. Apágalo después de usarlo."},

    {"Zenie", "Zenies"},
    {"Your money. Stays once you save.", "Tu dinero. Se queda al guardar."},
    {"HP (slot 1)", "Vida"},
    {"Current HP of the first character. Stays once you save.",
     "Vida actual del primer personaje. Se queda al guardar."},
    {"Max HP (slot 1)", "Vida máxima"},
    {"Maximum HP of the first character. Stays once you save.",
     "Vida máxima del primer personaje. Se queda al guardar."},
    {"EP (slot 1)", "Energía"},
    {"Current EP of the first character. Stays once you save.",
     "Energía actual del primer personaje. Se queda al guardar."},
    {"Max EP (slot 1)", "Energía máxima"},
    {"Maximum EP of the first character. Stays once you save.",
     "Energía máxima del primer personaje. Se queda al guardar."},
    {"EXP (slot 1)", "Experiencia"},
    {"Experience of the first character. Stays once you save.",
     "Experiencia del primer personaje. Se queda al guardar."},
    {"Attack (slot 1)", "Ataque"},
    {"Attack/strength of the first character. Stays once you save.",
     "Fuerza del primer personaje. Se queda al guardar."},
    {"Dragon Balls", "Bolas de Dragón"},
    {"Dragon Ball flags (all found = 65535). Can stop the story: save a copy first.",
     "Marcas de las bolas (todas = 65535). Puede bloquear la historia: guarda "
     "antes una copia."},

    // Mods page of the launcher (mods/preloaded manifests)
    {"Buu's Fury Progress Cheats", "Trucos de progreso"},
    {"Max stats (all characters)", "Atributos al máximo (todos)"},
    {"Set all eight character records to the maximum-stat values. This changes saved progress.",
     "Pone al máximo los atributos de los ocho personajes. Cambia la partida guardada."},
    {"All inventory items", "Todos los objetos"},
    {"Grant inventory items. Items already saved remain owned after this is turned off.",
     "Da los objetos del inventario. Los que se guarden se quedan aunque lo apagues."},
    {"All exhibits", "Todas las piezas del museo"},
    {"Grant exhibit entries. Exhibits already saved remain owned after this is turned off.",
     "Da las piezas de exposición. Las que se guarden se quedan aunque lo apagues."},
    {"Buu's Fury Adaptive Widescreen", "Pantalla ancha adaptable"},
    {"Adaptive Widescreen", "Pantalla ancha"},
    {"Expand the logical view from native 3:2 up to 3:1, including the overworld and HUD.",
     "Amplía la vista desde 3:2 hasta 3:1, con el mapa y los marcadores."},
    {"Gameplay Diagnostics", "Diagnóstico de partida"},
    {"Record Gameplay", "Registrar la partida"},
    {"Save a bounded rolling record of inputs and game state for troubleshooting. "
     "Turn this off to stop recording. Your choice is remembered.",
     "Guarda un registro corto de controles y estado para investigar fallos. "
     "Se queda en tu equipo. Apágalo si no lo quieres."},
};

}  // namespace buus_fury
