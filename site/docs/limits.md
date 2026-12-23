# Known limits

What does not work yet, or not as you might expect. This is the list for `{release}`.

## On some boards

- **Pico W**: it has the least memory. WebAssembly apps don't run on it. With somebody logged in over the network, a larger package may not start. `comet` can't open secure
  pages over Wi-Fi.
- **Pico and Pico W**: packages are not fenced off from the system. The help is shorter. Tabs are not in the standard version.
- **ESP32-S3**: only WebAssembly packages. No Bluetooth, memory card, USB drive, USB keyboard, clock speed or sleep commands yet. It can't use your computer's
  internet.

## On every board

- Text from one command to the next (`|`) is limited: 16 KB on a Pico 2 and Pico 2 W, and between 2 and 7 KB on a Pico and Pico W. The board tells you when it cut something
  off.
- A line you type can be 255 characters.
- A script can be 8 KB.
- A program that never pauses is asked to stop after 3 seconds, and is ended after 6.
- The memory card can only be read.
- The board forgets the time without power.

## When it is full

- The **Phylax D1** software and `tailnet` together fill a Pico 2 W. There is not always room for a third package.
- With `tailnet` running, `comet` has no room to open a page. `comet search` and `comet wiki` still work.
- `sudo features add` needs room for the whole download, about 1 MB on a Pico 2 W. If there is none, install that version
  [from the computer](features.md).

## Not tried with real parts yet

Bluetooth speakers, the memory card, small screens, and the add-on readers and radios. The software for them is written and tested on a computer.

## Logins over the network

If you log in every few minutes for hours, a few logins fail. Try again. The board itself keeps running.

The full list is in [the release notes](https://rpc.phylaxlabs.app/releases/).
