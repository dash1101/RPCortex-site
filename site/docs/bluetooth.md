# Bluetooth

The **Pico 2 W** and the **Pico W** have Bluetooth. The ESP32-S3 has the radio, but RPCortex does not use it yet.

## See what is nearby

```board
bt scan
```

## Use the board without a cable

A browser can reach the board over Bluetooth, once you have paired the two.
[Without a cable](studio-wireless.md#over-bluetooth) shows how.

## Play music to a speaker

{{status:desk|The software is written and tested on a computer. It has not played to a real speaker yet.}}

This needs a **Pico 2 W** with the standard version.

1. Put the speaker in pairing mode.
2. Find it, and note its address:

   ```board
   bt scan classic
   ```

3. Connect and play:

   ```board
   btaudio connect AA:BB:CC:DD:EE:FF
   btaudio play /sd/song.wav
   btaudio volume 60
   btaudio stop
   ```

The file has to be a 16-bit WAV at 44.1 kHz.

The `tunes` package is a small player for the same thing, with a list of songs. See `tunes list` after
`sudo pkg install tunes`.

## Turn it off

`radio off` turns off Bluetooth and Wi-Fi together. `radio on` brings them back.
