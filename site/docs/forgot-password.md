# Forgot the password

You can only fix this with the board in your hands. It can't be done over the network.

## You still get to a prompt

Maybe the board logs in by itself, or you know the password of another account with admin rights.

1. Restart with nothing extra:

   ```board
   safeboot
   ```

2. At the board's own USB terminal, `sudo` does not ask for a password now. Set a new one:

   ```board
   sudo usermod root passwd
   ```

3. Type `reboot`.

## You can't log in at all

Then the accounts can only go together with everything else on the board.

> This erases **all files, accounts and settings**.

### Erase everything

On a Pico, the simplest way is a small file from Raspberry Pi that empties the whole board:

1. Download [flash_nuke.uf2](https://datasheets.raspberrypi.com/soft/flash_nuke.uf2).
2. Hold **BOOTSEL** and plug the board in. Drag the file onto the drive.
3. The board restarts, and the drive comes back. Now [install RPCortex](install.md) as if it were new.

On an ESP32-S3:

```computer
esptool --chip esp32s3 erase-flash
```

Then [install it again](install-esp32.md).

## Why it works this way

Anyone who holds the board can put other software on it. A lock on the password would not protect you, but it could lock you out for good.
