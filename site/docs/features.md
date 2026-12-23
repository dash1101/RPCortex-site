# Add or remove features

A **feature** is a part of the system, such as Bluetooth or tabs. Small boards don't have room for all of them. So there are a few versions
for each board, and you can switch.

## See what you have

```board
features
features available
```

`features` lists each one, whether it is in, and how much room it takes. `features available` shows which other versions there are for your
board.

## Switch, on a Pico 2 or Pico 2 W

This gives a Pico 2 W the [screen support](drivers.md):

```board
sudo features add drivers
reboot
```

The board finds the version that has it, downloads it and checks it. It installs at the restart. Your files and settings stay.
Changed your mind before the restart? Type `sudo features cancel`.

Something else may have to go to make room. `features available` shows what each version adds (`+`) and leaves out (`-`).

## Switch, on a Pico or Pico W

These boards can't switch by themselves. Download another file from the [releases page](https://github.com/dash1101/RPCortex/releases)
and [install it](install.md) over the old one. Your files stay.

| File name has | What is different |
|---|---|
| `pico_w-nobt` | No Bluetooth. More free memory |
| `pico_w-btc-nosd` | Can find Bluetooth speakers, but not play to them. No memory card |
| `pico-nosd-drv` | Screen support. No memory card |
| `pico2_w-nobt` | No Bluetooth. More free memory |
| `pico2_w-nobtc` | Bluetooth for RPC Studio, but not for speakers |
| `pico2_w-nobta-drv` | Screen support. No Bluetooth audio |
| `pico2-noperiph-drv` | Screen support. No NFC, iButton or add-on radio commands |

A file without any of these is the standard version.

## Go back to the standard version

```board
sudo update install --variant standard
```

On a Pico W, install the standard file instead.

## Build your own

You can leave out or add exactly what you like, on a Linux computer. The
[build guide on GitHub](https://github.com/dash1101/RPCortex#building-from-source) shows how.
