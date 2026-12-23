# Open a terminal

The board talks to you as text, over the USB cable. A **terminal** is the window where you read that text and type back.

## In your browser

[RPC Studio](https://rpc.phylaxlabs.app/tool) works in Chrome, Edge and Opera on a computer. There is nothing to install. Open it, connect,
pick your board from the list, and choose **Terminal**.

## On Windows

1. Install [PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/).
2. Open **Device Manager** and look under **Ports (COM & LPT)**. Your board is called something like `COM4`.
3. In PuTTY choose **Serial**. Type your port, and `115200` as the speed. Press **Open**.

## On a Mac

The port is called `/dev/cu.usbmodem` and a number. This finds it and opens it:

```computer
ls /dev/cu.usbmodem*
screen /dev/cu.usbmodem1101 115200
```

To leave `screen`, press Ctrl+A, then K, then Y.

## On Linux

```computer
ls /dev/ttyACM*
screen /dev/ttyACM0 115200
```

If it says **permission denied**, add yourself to the group that may use serial ports. Then log out and in again:

```computer
sudo usermod -aG dialout $USER
```

On Arch the group is called `uucp`.

## You see nothing?

- Press Enter. The board may be waiting for you.
- Close every other program that uses the board. Only one can have the port.
- Unplug the board, plug it in again, and open the terminal again.

Next: [the first start](first-start.md).
