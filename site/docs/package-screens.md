# Full screen programs

A package can take over the whole terminal, with lists, boxes and colors. The header `rpc_tui.h` has the pieces ready.

## Pick from a list

```cpp
#include "rpc_app.h"
#include "rpc_tui.h"

RPC_APP_VER_FLAGS("pick", "1.0", RPC_APP_F_ON_DEMAND);

static const char *const kFruit[] = { "Apple", "Banana", "Cherry" };

static int pick(int argc, char **argv) {
    (void)argc; (void)argv;
    fw_tui_begin();
    int n = rt_menu("Pick one", kFruit, 3, 0);
    fw_tui_end();
    if (n >= 0) fw_printf("You picked %s.\n", kFruit[n]);
    return 0;
}

extern "C" int app_main(int arg) {
    (void)arg;
    rpc_register_command("pick", "pick a fruit", pick);
    return 0;
}
```

`fw_tui_begin` takes the screen, and `fw_tui_end` gives it back. Always use both.

## What is in rpc_tui.h

| Piece | What it does |
|---|---|
| `rt_menu` | Pick one of a few things |
| `rt_confirm` | Yes or No. No is chosen first |
| `rt_prompt` | Ask for a line of text |
| `rt_message` | Show a note with OK |
| `RtList` | A long list that scrolls |
| `RtInput` | A place to type, in a screen of your own |
| `rt_progress` | A progress bar |
| `rt_hints` | The line at the bottom that names the keys |

`tuidemo` uses all of them in about 150 lines. Read it in `os/apps/tuidemo`, or run it:

```board
sudo pkg install tuidemo
tuidemo
```

## A small display instead

A package can also draw on a [display that is connected to the board](drivers.md). You draw a picture in memory with `fw_fb_*`, and hand it over with
`fw_display_show`. The driver puts it on the screen. Your program doesn't have to know which screen that is.

`os/apps/tunes` is a whole program made this way.
