# Install it on an ESP32-S3

An ESP32-S3 has no drive to drag a file onto. You write the file with a small program on your computer.

> The board needs **16 MB of flash and 8 MB of PSRAM** (N16R8). Writing the file erases what is on the board now.

## 1. Get the file

Open the [releases page](https://github.com/dash1101/RPCortex/releases) and download the file that ends in
`-esp32s3.factory.bin`.

There is also a file that ends in `-esp32s3.bin`, without "factory". That one is only for updates. The board does not start
from it.

## 2. Write it with RPC Studio

The `rpc` command from [RPC Studio](rpc-command.md) saves a copy of the board first, then writes the file. It needs `esptool`,
which you install once:

```computer
pip install esptool
rpc ports
rpc --port <port> esp flash <file>
```

`rpc ports` shows the name of the port. On Windows it looks like `COM5`, and on Linux like `/dev/ttyACM0`.

## Or write it with esptool

```computer
esptool --chip esp32s3 --after watchdog-reset write-flash 0 <file>
```

This way does not save a copy of what was there.

## 3. Open a terminal

Many of these boards have two USB ports. Both work. Set the speed to 115200 and go on with
[open a terminal](terminal.md).

After this you don't need the computer for updates. The board can [update itself](update.md) over Wi-Fi.
