# Pins, files and the web

These are the calls you will use most. They all start with `fw_`. The full list, with a note on each, is in
[`rpc_app.h`](https://github.com/dash1101/RPCortex/blob/main/os/include/rpc_app.h).

## Blink an LED

Connect an LED to GPIO 15, with a resistor of about 330 ohm, and to GND.

```cpp
#include "rpc_app.h"

RPC_APP_VER_FLAGS("blink", "1.0", RPC_APP_F_ON_DEMAND);

static int blink(int argc, char **argv) {
    (void)argc; (void)argv;
    const unsigned pin = 15;
    if (!fw_gpio_usable(pin)) { fw_printf("GPIO 15 is not free on this board.\n"); return 1; }
    fw_gpio_init(pin, FW_PIN_OUT);
    while (!fw_task_should_stop()) {
        fw_gpio_put(pin, 1);
        fw_task_sleep_ms(500);
        fw_gpio_put(pin, 0);
        fw_task_sleep_ms(500);
    }
    return 0;
}

extern "C" int app_main(int arg) {
    (void)arg;
    rpc_register_command("blink", "blink an LED on GPIO 15 until Ctrl+C", blink);
    return 0;
}
```

`fw_task_should_stop` is how Ctrl+C reaches your program. Ask it in every loop.

## The calls by subject

| Subject | Calls |
|---|---|
| Print and ask | `fw_printf`, `fw_line_read`, `fw_progress` |
| Time | `fw_millis`, `fw_task_sleep_ms`, `fw_time_get` |
| Memory | `fw_malloc`, `fw_free` |
| Files | `fw_file_read`, `fw_file_write`, `fw_file_append`, `fw_file_size`, `fw_dir_entry` |
| Settings | `fw_reg_get`, `fw_reg_set` |
| Pins | `fw_gpio_init`, `fw_gpio_put`, `fw_gpio_get`, `fw_gpio_pull`, `fw_adc_read`, `fw_pwm_*` |
| Parts on a bus | `fw_i2c_*`, `fw_spi_*`, `fw_uart_*`, `fw_pio_*` |
| The web | `fw_http_get`, `fw_http_request`, `fw_http_download` |
| Connections | `fw_tcp_*`, `fw_udp_*`, `fw_net_connected` |
| In the background | `fw_task_spawn`, `fw_task_kill` |
| Other commands | `fw_shell_run` |
| Messages between packages | `fw_bus_pub`, `fw_bus_sub`, `fw_bus_recv` |
| A full screen | `fw_tui_*`. See [Full screen programs](package-screens.md) |

A call that fails returns a negative number or zero. Check it. A program that doesn't check behaves strangely, and that is hard to find.

## Keep a setting

A setting stays after a restart. Its name should start with `Apps.` and the name of your package:

```cpp
fw_reg_set("Apps.Hi.Name", "Sam");

char name[32];
if (fw_reg_get("Apps.Hi.Name", name, sizeof(name))) fw_printf("Hi, %s!\n", name);
```

## Run another command

```cpp
static char out[512];
if (fw_shell_run("df", out, sizeof(out)) == 0) fw_printf("%s", out);
```

It runs with the rights of the person who started your package. It can run the system's own commands, but not one from another package.

## Good examples to read

Every package in the list has its source in the RPCortex repository, in `os/apps`. Start with `greet`, then `calc`, then `httpd`.
