# Use a memory card

A microSD card gives the board a lot of room for files. The board can **read** the card. It can't write to it.

{{status:desk|The software is tested on a computer with card images. No real card has been read on a board yet.}}

This works on the four Picos, not on the ESP32-S3.

## Wire it up

You need a microSD module with an SPI connection.

| On the module | On the Pico |
|---|---|
| GND | GND |
| VCC | 3V3, or VBUS (5 V) if the module asks for 5 V |
| CS | GPIO 9 |
| SCK | GPIO 18 |
| MOSI | GPIO 19 |
| MISO | GPIO 16 |

Other pins? Tell the board, in the order CS, SCK, MOSI, MISO:

```board
sd pins 17 18 19 16
```

It refuses pins that can't work.

## Use it

The card has to be **FAT32**. Cards over 64 GB often come as exFAT, and need to be formatted again.

```board
sd mount
sd status
ls /sd
cp /sd/list.txt /home/root/list.txt
```

Before you pull the card out:

```board
sd unmount
```

## Use it for swap

[Swap](memory.md) is memory on the storage, and a card is a good place for it. The board can't make the file itself, so make it on your computer. This makes one of
4 MB on Linux or a Mac, in the folder of the card:

```computer
dd if=/dev/zero of=swap.bin bs=1024 count=4096
```

Then, on the board:

```board
sudo swap on /sd/swap.bin
```

This one file is the only thing the board writes to on a card.

## It does not work?

- `sd info` shows the pins and what went wrong. **Bad CRC** means the wires, not the card.
- Use short wires.
