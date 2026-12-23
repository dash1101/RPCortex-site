# What each board has

This is about the standard version for each board. [Add or remove features](features.md) shows how to change it.

| | Pico 2 W | Pico 2 | Pico W | Pico | ESP32-S3 |
|---|---|---|---|---|---|
| Chip | RP2350 | RP2350 | RP2040 | RP2040 | ESP32-S3 |
| Memory | 520 KB | 520 KB | 264 KB | 264 KB | 512 KB + 8 MB |
| Flash | 4 MB | 4 MB | 2 MB | 2 MB | 16 MB |
| Room for files | 1792 KB | 2816 KB | 384 KB | 1280 KB | 8 MB |
| Wi-Fi | yes | no | yes | no | yes |
| Uses your computer's internet | yes | yes | yes | yes | not yet |
| Log in over the network | yes | through a computer | yes | through a computer | yes |
| Bluetooth for RPC Studio | yes | no | yes | no | not yet |
| Bluetooth speaker | yes | no | special version | no | no |
| Packages | yes | yes | yes | yes | WebAssembly only |
| WebAssembly apps | yes | yes | no | yes | yes |
| Fenced packages | yes | yes | no | no | no |
| Tailscale | yes | no | no | no | no |
| Tabs | yes | yes | build your own | build your own | yes |
| Screen support | special version | special version | build your own | special version | not yet |
| NFC, iButton and radio commands | yes | yes | build your own | build your own | not yet |
| Memory card | yes | yes | yes | yes | not yet |
| USB drive and USB keyboard | yes | yes | yes | yes | not yet |
| Updates | over Wi-Fi | through a computer | from a computer | through a computer | over Wi-Fi |
| Keeps the old version | yes | yes | no | if you turn it on | yes |

**Special version** means there is a [ready-made file](features.md) for it. **Build your own** means you can
[build it from source](https://github.com/dash1101/RPCortex#building-from-source).

All five have run this release. The Pico 2 W has been tested the most.
