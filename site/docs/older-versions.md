# Version 1 and older

Version 1, called **Vela**, is the older RPCortex, written in MicroPython. It still works, and it is still here. New features go into version 2.

## Guides for the older versions

- [Version 1.0, Vela](v1.html). The last MicroPython version.
- [Version 0.9.1, Pulsar](v0.9.1.html)
- [Version 0.8.1, Nebula](v0.8.1.html)

## Tools for version 1

- [Install it](https://rpc.phylaxlabs.app/install) from your browser
- [Update it](https://rpc.phylaxlabs.app/update)
- [Packages](https://rpc.phylaxlabs.app/packages)
- [Write a package for version 1](https://rpc.phylaxlabs.app/PackageDev-v1), in Python

## Moving to version 2

Version 2 looks almost the same when you use it. Underneath, everything is new.

| | Version 1 | Version 2 |
|---|---|---|
| Written in | MicroPython | C++ |
| You install | MicroPython, then many files | One file |
| Packages | Python, `.pkg` | `.app` and `.wasm` |
| Boards | Pico 2, Pico 2 W and ESP32-S3 | Four Picos and the ESP32-S3 |

**Your files don't come along.** Installing version 2 erases the board. Copy what you want to keep to your computer first.

- **Scripts** (`.rps`) work the same.
- **Packages** from version 1 don't run. Most of them have a version 2 in [the list](packages.md).
- A package that you wrote yourself has to be [written again](write-a-package.md) in C++, C or Rust.

[Why RPCortex changed](https://rpc.phylaxlabs.app/switch) tells the story.
