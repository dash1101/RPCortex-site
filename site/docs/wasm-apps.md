# WebAssembly apps

This is the other way to write a program. You build **one file**, and it runs on a Pico, a Pico 2, a Pico 2 W and an ESP32-S3. You can use
C or Rust.

| | A package | A WebAssembly app |
|---|---|---|
| Runs on | The four Picos | Every board except the Pico W |
| Speed | Full speed | About 50 times slower for plain counting |
| Size | Up to the free memory | 32 KB |
| If it goes wrong | It depends on the chip | It can't touch the system, on any board |

Choose it for small tools, for the ESP32-S3, or for code you don't fully trust.

## In C

Unpack [wasi-sdk](https://github.com/WebAssembly/wasi-sdk/releases) somewhere, and get a copy of the RPCortex repository. This is a whole app:

```cpp
#include "rpc.h"

RPC_APP("hey", "1.0", "say hey from WebAssembly");

RPC_MAIN {
    rpc_print("hey\n");
    return 0;
}
```

Build it, with the path to your wasi-sdk:

```computer
export WASI_SDK_PATH=~/wasi-sdk
RPCortex/wasm-sdk/c/build.sh hey.c -o hey.wasm
```

## In Rust

```computer
rustup target add wasm32-unknown-unknown
RPCortex/wasm-sdk/rust/build.sh RPCortex/wasm-sdk/rust/examples/hello -o hello-rs.wasm
```

Copy `examples/hello` and start from there.

## Put it on the board

The Picos need the runtime first. The ESP32-S3 has it built in.

```board
sudo pkg install wasm
```

Send the file to the board:

```computer
rpc put hey.wasm /tmp/
```

Install it at the board's own prompt. After that it is a command like any other:

```board
sudo pkg install /tmp/hey.wasm
hey
```

On an ESP32-S3, `rpc install hey.wasm` does both steps at once. A Pico has too little free memory for that.

To run a file without installing it, and see how much memory it takes:

```board
wasm run -v /home/root/hey.wasm
```

## What an app can do

It can print, ask, read and write files, draw a full screen, fetch a web page, keep its own settings, and use the pins. There is no `printf` and no
`malloc`. [The WebAssembly guide on GitHub](https://github.com/dash1101/RPCortex/blob/main/wasm-sdk/README.md) lists what comes with it, and
[`rpc.h`](https://github.com/dash1101/RPCortex/blob/main/wasm-sdk/c/rpc.h) has every call.
