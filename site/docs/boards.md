# Pick a board

Five boards run RPCortex. If you are buying one, get the **Pico 2 W**.

| Board | Wi-Fi | Memory | Room for files | Good for |
|---|---|---|---|---|
| **Pico 2 W** | yes | 520 KB | 1792 KB | Everything. Tested the most. |
| Pico 2 | no | 520 KB | 2816 KB | The same, through a cable |
| Pico W | yes | 264 KB | 384 KB | Small jobs on Wi-Fi |
| Pico | no | 264 KB | 1280 KB | Small jobs through a cable |
| ESP32-S3 | yes | 512 KB and 8 MB more | 8 MB | Lots of files and WebAssembly apps |

## Raspberry Pi Pico 2 W

It has the radio, the most memory of the four Picos, and a chip that keeps packages apart. If a package crashes, you lose
that command and not the board.

## Raspberry Pi Pico 2

The same chip without a radio. It can still download packages and updates, by
[using your computer's internet](no-wifi.md).

## Raspberry Pi Pico and Pico W

These are the first Picos, with half the memory. They work, with some limits:

- Packages are not kept apart from the system. A bad one can stop the whole board.
- Tabs and the add-on radio commands are not in the standard version.
- The Pico W has the least room. WebAssembly apps don't run on it, and it is
  [updated from a computer](update.md#pico-w), not over Wi-Fi.

## ESP32-S3

It must be the kind with **16 MB of flash and 8 MB of PSRAM**, often sold as **N16R8**. This is the newest port, and some
things are missing:

- It only runs [WebAssembly packages](packages.md#the-esp32-s3). There are fewer of those.
- There is no Bluetooth, memory card, USB drive or USB keyboard yet.
- It can't use your computer's internet.

## The full list

[What each board has](board-features.md) compares them line by line.

Next: [install it on a Pico](install.md), or [on an ESP32-S3](install-esp32.md).
