# Connect other parts

> Unplug the board before you change a wire. Most parts want **3.3 V**. Five volts can break the board.

## Try a pin

The `hwkit` package has small tools for pins and parts:

```board
sudo pkg install hwkit
gpio list
gpio write 15 1
gpio read 14
gpio temp
```

`gpio list` shows which pins belong to the board itself. Leave those alone. `gpio write 15 1` turns GPIO 15 on, and `0` turns it off. `gpio temp` reads the
temperature of the chip.

## Find out what is connected

Many parts use two wires, called SDA and SCL. This looks for them on GPIO 4 and 5:

```board
driver scan i2c 4 5
```

It names what it finds. It only looks, and installs nothing. On a standard version without `driver`, use `i2cscan 0 4 5`.

{{status:desk|An empty pair of wires has been scanned on a real board. No part has been on them yet.}}

## A temperature sensor

For a DHT11 on GPIO 15. For a DHT22, type 22 instead of 11:

```board
dht 15 11
```

## Colored LEDs

A strip of 8 WS2812 LEDs on GPIO 15. The last three numbers are red, green and blue:

```board
ws2812 set 15 8 40 0 0
ws2812 off 15 8
```

## Card readers and radios

The standard versions for the **Pico 2** and **Pico 2 W** have commands for these:

| Part | Command | Pins it uses |
|---|---|---|
| PN532 card reader | `nfc read 10 0 1` | You type them: seconds, SDA, SCL |
| iButton key reader | `ibutton read 15` | You type it. Needs a 4.7k resistor to 3V3 |
| CC1101 radio | `subghz status` | SCK 18, MOSI 19, MISO 16, CS 17, GDO0 20 |
| SX1276 LoRa radio | `lora status` | SCK 18, MOSI 19, MISO 16, CS 21, RST 12 |

{{status:desk}}

- Set the little switches on a PN532 to **I2C**.
- Never turn on a radio without its antenna.
- Which frequencies you may send on depends on your country.
- `subghz` only repeats simple remotes with a fixed code. Use it on your own.

For a handheld device with all of these and a screen, see the [Phylax D1](https://phylaxlabs.app/d1).
