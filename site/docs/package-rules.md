# The rules for packages

Most of these are things that people trip over.

## Memory

- **Keep big things out of functions.** The stack is small. Put a buffer of a few hundred bytes or more outside, as `static`.
- `fw_malloc` gives you 12 KB in all, and only until your command ends. Need more? Add `RPC_APP_HEAP_KB(40)` to the flags, and check what
  you get.
- **Your package is unloaded when nobody uses it.** What you keep in a `static` variable is gone then. Save it in a setting or a file.

## No standard library

- Use `fw_printf` instead of `printf`, and `fw_malloc` instead of `malloc` or `new`.
- `snprintf`, `memcpy`, `strlen` and other common string functions are there. `atoi` and `sprintf` are not.

## Loops

- Ask `fw_task_should_stop()` in every loop. Otherwise nobody can stop your program.
- Sleep with `fw_task_sleep_ms` when you wait. Other programs need the time.
- A program that calls nothing for 3 seconds is asked to stop. After 6 it is ended.

## Hardware

- Use only the `fw_` calls. The build refuses a package that writes to the chip directly.
- Ask `fw_gpio_usable` before you take a pin. Some belong to the board.

## sudo

- A package never asks for a password. If it runs a command that needs `sudo`, start the package with `sudo`.
- The same goes for writing to `/os` and `/etc`.

## What happens when a package goes wrong

On a **Pico 2** and **Pico 2 W**, each package runs in its own fenced area. The chip stops it when it reaches outside. You get a message with the name
of the package, and the board carries on.

On a **Pico** and **Pico W** there is no fence. A bad pointer can stop the whole board. Test on a Pico 2 first, if you can.

## Which version of RPCortex does it need?

The build writes that into the package. The current package API is **1.38**. An older board refuses a package that was built for a newer one, and says
why. Packages built for an older 1.x keep working.

## More

[PACKAGES.md on GitHub](https://github.com/dash1101/RPCortex/blob/main/PACKAGES.md) has the full reference: how loading works, what the build checks, and why.
