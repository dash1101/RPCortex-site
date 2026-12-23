# Copy files to and from a computer

There are three ways. The first needs nothing extra on your computer.

## As a USB drive

This works on all four Picos.

1. On the board, type:

   ```board
   download
   ```

2. A drive called `RPCORTEX` appears on your computer.
3. Drag files onto it, or copy files off it.
4. When you are done, press any key in the terminal.

The files you added are now in the folder `/usb` on the board. The other way round, what is in `/usb` shows up on the drive. If you
delete a file on the drive, it goes from `/usb` too.

You can also name the files you want on the drive:

```board
download /home/root/list.txt
```

On a **Pico 2** or **Pico 2 W** it may ask first. The drive uses the same space as the older version that is kept to
[go back to](update.md#go-back). Say yes if you don't need that copy.

## In RPC Studio

[RPC Studio](https://rpc.phylaxlabs.app/tool) has a **Files** screen in your browser. It shows the board's folders and copies both ways. Every
file is checked after the copy.

## With the rpc command

If you have [the rpc command](rpc-command.md) on your computer:

```computer
rpc put list.txt /home/root/
rpc get /home/root/list.txt
```

Add `-r` for a whole folder:

```computer
rpc put -r website /home/root/website
```

This is also the way for an ESP32-S3, which has no USB drive.

## From the internet

`wget` downloads a file straight to the board. See [Download things](web.md).
