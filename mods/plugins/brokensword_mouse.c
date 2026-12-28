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
#define BUTTONS 0x0Cu                  /* report byte 3: the two mouse buttons, 0 = pressed */

/* The game looks at the buttons once per game frame, the report changes at every VBlank: a short click (a tap on a trackpad) can fall
 * between two looks. A press seen at a VBlank is kept and written into the report for the game's next look, then taken back at the next
 * VBlank (which comes before the console rewrites the report): the plugin never reads its own press as a new one. */
static uint8_t pressed[2];                 /* report bits (1 = pressed) seen since the game's last look */
static uint8_t added[2], before[2];        /* the bits this plugin wrote into the report, and the byte it found there */

static uint32_t mouse_report(uint32_t port)
{
    const uint32_t report = psx_mod_read_word(REPORT + 4u * port);
    return report && psx_mod_read_byte(report) == 0u && psx_mod_read_byte(report + 1u) == 0x12u ? report : 0u;
}

static void each_vblank(void)
{
    for (uint32_t port = 0; port < 2u; ++port) {
        const uint32_t report = mouse_report(port);
        if (!report) { pressed[port] = added[port] = 0; continue; }
        const uint8_t now = psx_mod_read_byte(report + 3u);
        if (added[port] && now == (uint8_t)(before[port] & ~added[port])) psx_mod_write_byte(report + 3u, before[port]);
        else pressed[port] |= (uint8_t)(~now & BUTTONS);
        added[port] = 0;
    }
}

static void before_read(struct CPUState* cpu, uint32_t address)
{
    (void)address;
    const uint32_t port = cpu->gpr[4];
    if (port > 1u) return;
    const uint32_t report = mouse_report(port);
    if (!report) return;   /* no mouse in this port */
    const uint8_t now = psx_mod_read_byte(report + 3u);
    if (now & pressed[port]) {   /* a press that the report no longer shows */
        before[port] = now;
        added[port] = (uint8_t)(now & pressed[port]);
        psx_mod_write_byte(report + 3u, (uint8_t)(now & ~added[port]));
    }
    pressed[port] = 0;
    float x, y;
    if (!psx_mod_host_pointer(&x, &y)) return;
    psx_mod_write_word(PLACE_X + 4u * port, (uint32_t)(x * 319.5f));
    psx_mod_write_word(PLACE_Y + 4u * port, (uint32_t)(y * 239.5f));
    psx_mod_counter_add("broken-sword.pointer", 1);
}

static void activate(void) { pressed[0] = pressed[1] = added[0] = added[1] = 0; psx_mod_set_pointer_follow(1); }

PSX_MOD_CONSTRUCTOR(brokensword_register_mouse)
{
    (void)psx_mod_register_activation_plugin("broken-sword.mouse", activate);
    (void)psx_mod_register_vblank_plugin("broken-sword.mouse", each_vblank);
    (void)psx_mod_register_function_entry_plugin("broken-sword.mouse", FN_READ_MOUSE, before_read);
}
