/* The game's pointer follows the computer's (package broken-sword.mouse). The game reads a PlayStation Mouse each frame and adds its moves
 * to a position it keeps in half screen units; here the moves stay zero (the computer's pointer is not captured) and the position is written
 * just before the game reads it, only when the computer's pointer moved: a pad in the other port keeps working. */
#include <stdint.h>
#include "cpu_state.h"
#include "mod_plugins.h"

#define FN_READ_MOUSE 0x80031A90u      /* (port, out): adds the mouse's moves to the port's position and gives it */
#define REPORT 0x8006744Cu             /* per port: the controller's report */
#define PLACE_X 0x80067454u            /* per port, half screen units: the game's screen is 640x480 */
#define PLACE_Y 0x8006745Cu

static void before_read(struct CPUState* cpu, uint32_t address)
{
    (void)address;
    const uint32_t port = cpu->gpr[4];
    if (port > 1u) return;
    const uint32_t report = psx_mod_read_word(REPORT + 4u * port);
    if (psx_mod_read_byte(report) != 0u || psx_mod_read_byte(report + 1u) != 0x12u) return;   /* no mouse in this port */
    float x, y;
    if (!psx_mod_host_pointer(&x, &y)) return;
    psx_mod_write_word(PLACE_X + 4u * port, (uint32_t)(x * 319.5f));
    psx_mod_write_word(PLACE_Y + 4u * port, (uint32_t)(y * 239.5f));
    psx_mod_counter_add("broken-sword.pointer", 1);
}

static void activate(void) { psx_mod_set_pointer_follow(1); }

PSX_MOD_CONSTRUCTOR(brokensword_register_mouse)
{
    (void)psx_mod_register_activation_plugin("broken-sword.mouse", activate);
    (void)psx_mod_register_function_entry_plugin("broken-sword.mouse", FN_READ_MOUSE, before_read);
}
