# Your first package

A package is a small C++ program that adds a command to the board. You write it on a computer, build it there, and send it over.

This page makes a command called `hi`. You need a little C or C++, and a Linux computer. On Windows, use
[WSL](https://learn.microsoft.com/windows/wsl/install).

## 1. Get the tools

You need the ARM compiler and a copy of the RPCortex repository. On Debian or Ubuntu:

```computer
sudo apt install gcc-arm-none-eabi libnewlib-arm-none-eabi python3 git
git clone https://github.com/dash1101/RPCortex
```

You also need [the rpc command](rpc-command.md), to send the package to the board.

## 2. Write it

Make a folder called `hi`, next to the `RPCortex` folder. Put this in `hi/hi.cpp`:

```cpp
#include "rpc_app.h"

RPC_APP_VER_FLAGS("hi", "1.0", RPC_APP_F_ON_DEMAND);

static int hi(int argc, char **argv) {
    fw_printf("Hi, %s!\n", argc > 1 ? argv[1] : "you");
    return 0;
}

extern "C" int app_main(int arg) {
    (void)arg;
    rpc_register_command("hi", "say hi", hi);
    return 0;
}
```

- `RPC_APP_VER_FLAGS` gives the package its name and version. `RPC_APP_F_ON_DEMAND` means that it takes memory only while it runs.
- `app_main` runs when the package loads. It adds the command.
- `hi` is the command itself. It gets the words you typed, like `main` in any C program. Returning 0 means that it worked.

## 3. Build it

```computer
python3 RPCortex/tools/pkgbuild.py hi
```

It builds the package for every Pico at once, and checks it. The file to use is `hi/build/hi.app`.

## 4. Put it on the board

With the board plugged in:

```computer
rpc install hi/build/hi.app
rpc exec "hi Sam"
```

`rpc install` asks for the password you chose on the board, because it changes the system. The second line runs the new command:

```output
Hi, Sam!
```

That is a finished package. Type `hi` at the board's own prompt, too.

## Change it

Edit the file, then build and install again. The new one takes the place of the old one.

Next: [make it do more](package-hardware.md), or read [the rules](package-rules.md) first.
