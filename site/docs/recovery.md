# When it will not start

First unplug the board, wait a few seconds, and plug it in again. That alone helps more often than you would think.

## What the board does by itself

A start counts as failed if the board never gets to the prompt. Then it tries to help itself:

| Failed starts in a row | What it tries next |
|---|---|
| 2 | It starts with nothing extra: no packages, no services, no startup commands |
| 3 or more | It goes back to the older version, if one is kept |

It does not delete files that it can still read. Only if the storage itself is broken and can't be opened at all, it makes a new, empty one.

If you get a prompt after the first step, something you added is the reason. Take away the last thing you put in:

```board
startup list
service list
pkg list
```

`sudo startup remove 1`, `sudo service remove 1` and `pkgdisable` with a name take one away. Then type `reboot`.

## Start with nothing extra, by hand

If you do have a prompt, but the board misbehaves:

```board
safeboot
```

This restarts it once without packages, services and startup commands. The next restart is a normal one.

## Steps from mild to strong

| Type | What it does | What you lose |
|---|---|---|
| `safeboot` | Starts with nothing extra, once | Nothing |
| `fscheck` | Checks the system's files | Nothing |
| `fscheck --fix` | Puts back what is missing | Nothing |
| `sudo update rollback --now` | Goes back to the older version | Nothing |
| `sudo regreset --yes` | Puts every setting back | Settings and saved Wi-Fi |
| `sudo factoryreset` | Starts over | Files, accounts, settings and packages |

Before the last two, [make a backup](backup.md) if you still can.

## No prompt at all

Install RPCortex again. Hold **BOOTSEL**, plug the board in, and [drag the file onto the drive](install.md). This always works, because that part of the chip can't
break. Your files stay.

If it still does not start, the problem may be in the files on the board. [Forgot the password](forgot-password.md#erase-everything) shows how to erase
everything.
