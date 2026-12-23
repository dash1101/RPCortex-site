# Write a driver

A driver is a package that serves one kind of part, so other programs don't have to know which part it is. Start with
[your first package](write-a-package.md) if you have not made one.

So far, only **displays** have a place in the system where drivers plug in. The other kinds (sensor, input, radio, storage) have a name, but nothing uses
them yet.

## How it works

1. A program draws a picture in memory and calls `fw_display_show`.
2. The system hands the picture to the driver.
3. The driver sends it to the screen.

The driver runs in the background and waits for the next picture.

## Say that it is a driver

```cpp
RPC_APP_VER_FLAGS("myscreen", "1.0", RPC_APP_F_DRIVER | RPC_APP_DRIVER_CLASS(RPC_DRIVER_DISPLAY));
```

## The command

A driver has one command with its own name. It takes `start` and `stop`. After `start` there can be options, written as `name=value`. This is what the system runs
when somebody types:

```board
sudo driver use display myscreen sda=4 scl=5
```

## The loop

`start` sets up the screen and starts a task. That task does this:

- `fw_display_attach` tells the system that a display is here, and how big it is.
- `fw_display_wait` waits for something to do. It returns 1 when there is a picture, or a change such as the contrast.
- `fw_display_detach` says goodbye.

If the task ends, the system notices by itself.

A picture can be up to 128 by 64 dots, in one color. Each byte is a column of 8 dots.

## A real one

Read `oled` in the RPCortex repository, in `os/apps/oled`. It is a complete driver for three kinds of screen.
[DRIVERS.md](https://github.com/dash1101/RPCortex/blob/main/docs/DRIVERS.md) explains the design.

To share it, add `"kind": "driver"` and `"class": "display"` to its entry in `meta.json`. See [Share your package](publish-a-package.md).
