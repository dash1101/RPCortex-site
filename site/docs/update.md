# Update, and go back

## Is there a newer version?

```board
update check
```

This only looks. It changes nothing.

## Install it

```board
sudo update install
```

It downloads the new version, checks it, and asks before it writes. Then the board restarts. Your files, settings, accounts and packages
stay.

> Leave the power on until the board is back.

This works over Wi-Fi on a **Pico 2 W** and an **ESP32-S3**. A **Pico** and a **Pico 2** have no Wi-Fi, so they
[use your computer's internet](no-wifi.md).

## Pico W

The storage of a Pico W is too small to hold a new version. Update it from a computer. Your files stay.

The old way always works: [hold BOOTSEL and drag the new file](install.md) onto the board. Or use
[the rpc command](rpc-command.md):

```computer
rpc flash rpcortex-<version>-pico_w.uf2
```

## Go back

If the new version gives you trouble, you can return to the one before it.

```board
update rollback
sudo update rollback --now
```

The first shows what is kept. The second goes back to it and restarts.

| Board | What is kept |
|---|---|
| Pico 2, Pico 2 W, ESP32-S3 | The old version, by itself |
| Pico | Only if you turn on **Keep rollback** in `settings`, and there is room |
| Pico W | Nothing. Flash the older file instead |

If the new version keeps failing to start, a board that kept the old one [goes back to it by itself](recovery.md#what-the-board-does-by-itself). On a Pico, that only
works if the new version gets far enough to notice. If not, [install it again](install.md) from the computer.

## Which versions you are offered

There are two lists, called **channels**:

- **stable** has finished versions only. The first one will be 2.0.
- **rolling** has every version, test versions too.

```board
update channel
sudo update channel stable
sudo update channel rolling
```

Until 2.0 is out, the stable list is empty. Stay on rolling if you want the fixes now.

## What a version number means

In `{release}` the last number, before the word, counts up with every version. A word like `rc2.1` means that it is not final yet. `ver`
shows what your board runs.

## Commands that come with an update

`top`, `fetch` and `settings` are small packages that belong to the system. They update along with it. If one is missing:

```board
update system
sudo update system install
```
