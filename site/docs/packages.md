# Install packages

A **package** is a program that adds commands to the board. They come from the RPCortex repository, a list on the internet.

## Find one and install it

```board
pkg update
pkg search
sudo pkg install calc
calc 3 * (4 + 2)
```

`pkg update` fetches the newest list. `pkg search` shows it. Add a word to look for something. The new command works right away, with no
restart.

You can also browse them on [the packages page](https://rpc.phylaxlabs.app/packages).

## Look after them

| Type | What it does |
|---|---|
| `pkg list` | What is installed |
| `pkg info calc` | More about one, and what it needs |
| `sudo pkg upgrade` | Newer versions of everything |
| `sudo pkg remove calc` | Take one off |

## What to try first

| Package | What you get |
|---|---|
| `calc` | A calculator that also converts numbers |
| `htop` | A full screen view of what is running |
| `fileexp` | A file browser. Type `files` |
| `comet` | [The web as text](web.md#read-web-pages) |
| `httpd` | [A small web server](web.md#make-a-small-website) |
| `gzip` | `gzip`, `gunzip` and `tar`, to pack files |
| `backup` | Keeps copies of the board's settings |
| `hwkit` | [Tools for parts](connect-a-part.md): pins, sensors, LEDs |
| `speedtest` | How fast your connection is |

## Which boards run what

The board checks this for you, before it downloads anything. `pkg search` marks a package that does not fit.

- The four Picos run nearly all of them.
- `tailnet` needs a Pico 2 W. `phylaxd1` is made for the Pico 2 W too.
- Some need a newer version of RPCortex. `pkg info` says so.

### The ESP32-S3

It runs **WebAssembly** packages. Nine or so of the packages in the list come in that form, such as `greet`, `calc`, `gzip`, `backup` and
`tuidemo`. `pkg search` marks the others `[not for this board]`.

A package with more than one command works a little differently there. You type the name of the package first: `gzip tar tzf files.tar.gz`.

## No room in memory?

If a package is too big for the memory that is free right now, the board keeps it and installs it at the next restart. `pkg list` shows
that it is waiting.

## Install a file

You can install a package from a file as well, if somebody gives you one:

```board
sudo pkg install /usb/hello.app
```

> Only install packages from people you trust. On a Pico and a Pico W, a package can do anything the system can.

## One of them stops the board

`pkgdisable calc` keeps it from loading at the next start. `pkgenable calc` allows it again. If you can't reach the prompt, see
[When it will not start](recovery.md).

## Write your own

[Your first package](write-a-package.md) starts from a dozen lines.
