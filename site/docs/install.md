# Install it on a Pico

This takes about five minutes. It works the same for all four Picos.

> If the board already has RPCortex version 1 or another program, copy your files off first. Version 2 replaces everything.

## The easy way

1. Open [Get RPCortex](https://rpc.phylaxlabs.app/get). Choose version 2 and your board, and download the file. Its name ends in
   `.uf2`.
2. Hold down the **BOOTSEL** button on the board while you plug it into your computer. Then let go.
3. A small drive appears on your computer. It is called `RP2350` on a Pico 2, or `RPI-RP2` on a Pico.
4. Drag the `.uf2` file onto that drive.
5. The drive goes away and the board restarts. That is normal.

Next: [open a terminal](terminal.md).

## Choose the right file

The page picks the standard file for you. If you download from the
[releases page](https://github.com/dash1101/RPCortex/releases) yourself, take the plain one for your board:

| Board | File |
|---|---|
| Pico 2 W | `rpcortex-<version>-pico2_w.uf2` |
| Pico 2 | `rpcortex-<version>-pico2.uf2` |
| Pico W | `rpcortex-<version>-pico_w.uf2` |
| Pico | `rpcortex-<version>-pico.uf2` |

The other files leave something out or add something. [Add or remove features](features.md) explains their names.

## From the browser

The [browser flasher](https://rpc.phylaxlabs.app/flash) can write the file for you, in Chrome, Edge or Opera on a computer. If it does
not work for you, dragging the file always does.

## If it did not work

- **No drive appears.** Try another cable first. Then unplug the board, hold BOOTSEL, plug it in, and count to two before you
  let go.
- **The drive comes back.** The file was for another board. Check its name.
- **More help** is in [Something is wrong](fix.md).
