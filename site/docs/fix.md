# Something is wrong

Find what you see, and try the steps in order.

## The computer does not see the board

1. **Try another cable.** Many cables only charge. This is the most common reason.
2. Plug it straight into the computer, not into a hub.
3. Hold **BOOTSEL** while you plug it in. If a drive appears, the board is fine, and you can [install RPCortex again](install.md). Your files
   stay.

## The terminal is empty

- Press Enter.
- Close PuTTY, `screen`, RPC Studio, and anything else that may use the board. Only one program can.
- Check the port and the speed, 115200.
- On Linux, **permission denied** means you are [not in the right group](terminal.md#on-linux).

## A command is refused

| The board says | What to do |
|---|---|
| `changes the system. Run it with sudo` | Put `sudo` in front |
| `sudo needs a terminal to ask for the password` | Use `ssh -t` instead of `ssh` |
| `sudo needs a password and this job has no terminal` | Type `sudo -v` first, then try again |
| `is not a command or executable file` | Check the spelling, or [install the package](packages.md) it belongs to |

If your account may not use `sudo` at all, log in as `root`.

## Wi-Fi does not connect

- Your network has to be on **2.4 GHz**. The board can't see 5 GHz.
- Type the password again: `wifi forget` and the name, then `wifi connect`.
- `radio status` and `network status` tell you if somebody turned the networks off.

## The board has Wi-Fi, but can't download

1. `ping example.com` shows if names and the internet work.
2. **Set the clock**: `ntp sync`. Secure addresses fail if the date is wrong.
3. **Free some memory**: `freeup`, then try again. A secure connection needs a good piece of it.

On a Pico and a Pico 2, the board [uses your computer](no-wifi.md). RPC Studio or `rpc term` has to be connected.

## A package does not install

- **Checksum mismatch**: your list is old. Type `pkg update`, and try again.
- **Not enough memory**: restart the board, and install it before you start anything else.
- **It is running right now**: stop it first, with `kill` or `sudo service remove`.
- **It needs a newer version**: [update the board](update.md) first.

## An update does not install

- **No room**: `df` shows how full the board is. Delete something, or [install it from the computer](install.md).
- **It has no list yet**: you are on the stable channel, and 2.0 is not out. Type `sudo update channel rolling`.
- **On a Pico W**, updates [always come from the computer](update.md#pico-w).

## The board restarts by itself

After the restart, the board tells you if it crashed, and in which command. To see more:

```board
diag
logdump
```

If it happens with parts connected, take them off and add them back one by one. A weak power supply is a common reason.

## It says that memory is low

[Memory](memory.md) has the steps. Mostly it helps to stop a service or to restart.

## It does not start any more

See [When it will not start](recovery.md).

## Ask for help

Copy these three first. They answer most questions:

```board
ver
diag
logdump
```

Then ask on [Discord](https://discord.gg/hcEWwSNDBa), or [report a problem](https://github.com/dash1101/RPCortex/issues/new/choose). A security problem
goes [by private message](https://github.com/dash1101/RPCortex/blob/main/SECURITY.md) instead.
