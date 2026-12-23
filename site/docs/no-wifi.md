# Use your computer's internet

A Pico and a Pico 2 have no Wi-Fi. They can use the connection of the computer they are plugged into.

You don't have to set anything up. You only need [RPC Studio](studio.md) or the [rpc command](rpc-command.md) connected to the board.

## With the rpc command

Open the board's terminal this way instead of PuTTY:

```computer
rpc term
```

Now commands that need the internet just work:

```board
pkg update
sudo pkg install greet
update check
wget https://example.com/list.txt
```

`rpc` shows every address it fetches. Ctrl and `]` leaves.

One command works too, without the terminal:

```computer
rpc exec "sudo pkg install greet"
```

## In the browser or the desktop app

In RPC Studio, use **Packages** and **Firmware**. They fetch what the board needs. A command from **Run** can go online too.

## All the time

With `rpc term`, the board is online only for the commands you type. A [service](background.md) gets nothing. For that, leave this running:

```computer
rpc bridge
```

It gives every board that is plugged in a connection. `rpc bridge --install` starts it every time you log in to the computer.

## What the board can reach

- Only addresses that start with `http` or `https`, when you use `rpc term`.
- Not your computer itself.
- `rpc --bridge-allow example.com term` allows only the addresses you name.
- `rpc --no-bridge term` allows nothing.

> The ESP32-S3 can't do this yet. It has Wi-Fi of its own.
