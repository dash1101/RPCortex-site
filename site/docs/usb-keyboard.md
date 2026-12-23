# Type like a keyboard

The board can act as a USB keyboard, and type into the computer it is plugged into. This works on the four Picos.

> Only do this on computers that are yours, or where you have permission.

## Type something

Click into a text window on your computer first. The board types there, not in its own terminal. This waits 5 seconds, so you have time to
click:

```board
sleep 5 ; hid type Hello from the board
```

One key, or a few together:

```board
sleep 5 ; hid key GUI r
hid key CTRL ALT DELETE
```

`GUI` is the Windows key, or Command on a Mac.

## Play a script

A script for this is called a **payload**. It uses DuckyScript, a simple list of lines. Make a folder and a file:

```board
mkdir /badusb
edit /badusb/hello.txt
```

```file
REM A small test
DELAY 2000
STRING Hello from the board
ENTER
```

```board
badusb hello.txt
```

Ctrl+C stops it. A payload can be 8 KB at most.

## Good to know

- The keyboard does nothing until you ask for it.
- It can't work at the same time as the [USB drive](copy-files.md#as-a-usb-drive).
- The letters come out right for a US keyboard layout.
- `usbmode` shows what the USB port is doing.
