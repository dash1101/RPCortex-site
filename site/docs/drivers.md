# Connect a small screen

RPCortex can show things on a small OLED screen. A **driver** does the work. It is a package that knows one kind of part.

{{status:board|A 128 by 64 OLED screen has worked with this driver on a Pico W. The three kinds of chip have not all been tried.}}

## What you need

- An OLED screen with 128 by 64 dots and four pins (I2C). The chip on it should be an **SSD1306**, **SSD1309** or **SH1106**.
- A version of RPCortex with screen support. The standard one does not have it. [Add the feature](features.md) called `drivers` first.

## Wire it up

| On the screen | On the Pico |
|---|---|
| GND | GND |
| VCC | 3V3 |
| SDA | GPIO 4 |
| SCL | GPIO 5 |

> Building a **Phylax D1**? It has its own screen software, and other pins. On a Pico 2 W its screen is on GPIO 0 and 1. Use the
> [Phylax guides](https://phylaxlabs.app/docs/).

## Turn it on

```board
sudo driver install oled
oled test
```

`oled test` shows a picture three times, once for each kind of chip. Remember which one looks right. If that was the SSD1306:

```board
sudo driver use display oled kind=ssd1306 sda=4 scl=5
display test
```

It starts by itself from now on. `sudo driver use display none` stops that.

## Show something

This shows what the board prints, when no program uses the screen:

```board
display console on
```

`display contrast 80` changes the brightness, from 0 to 255. `display off` and `display on` do what they say.

## What can drive a screen

Only screens have a driver so far. `driver list` shows what you have and what the list offers. More kinds of parts are planned: sensors, knobs, radios.

[Connect other parts](connect-a-part.md) shows what works without a driver.
