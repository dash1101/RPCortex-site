# What RPCortex is

RPCortex is an operating system for small, cheap boards like the Raspberry Pi Pico. You plug the board into a
computer, open a terminal, and type commands to it. It has files, user accounts, Wi-Fi, and programs you can install.

There is no Linux inside. RPCortex runs straight on the chip, so it starts in seconds.

## What you can do with it

- **Keep files on the board** and edit them right there.
- **Join Wi-Fi**, download things, and set the clock from the internet.
- **Install packages.** A package is a program that adds new commands.
- **Write scripts** that run when the board starts, or every few minutes.
- **Log in from another computer** over the network.
- **Connect parts**, such as a small screen, a memory card or a sensor.

What works depends on the board. [Pick a board](boards.md) shows the differences.

## What you need

- One of the [supported boards](boards.md). The Raspberry Pi **Pico 2 W** is the one to start with.
- A USB cable that carries data. Some cables only charge.
- A computer with Windows, macOS or Linux.

You don't need to know how to program.

## Try it first

You can [try RPCortex in your browser](https://rpc.phylaxlabs.app/try) without a board. It is the real system, running in
the page. Parts that need hardware tell you so.

## Four words you will see

- **Flash** is the board's storage. **Flashing** means writing a new system onto it.
- **Shell** is the place where you type commands.
- **Package** is a program you install.
- **sudo** goes in front of a command that changes the system. It asks for your password.

There are more in [Words you will see](words.md).

## Version 1 and version 2

These guides are for **version 2**, called Vela II. It is a release candidate: nearly finished, and safe to use on a
spare board. Version 1 is the older system, written in MicroPython. It still works and has [its own pages](older-versions.md).

Next: [pick a board](boards.md).
