# Join Wi-Fi

This is for the **Pico 2 W**, the **Pico W** and the **ESP32-S3**. The other boards can
[use your computer's internet](no-wifi.md).

## Join a network

```board
wifi scan
wifi connect
```

`wifi scan` lists the networks nearby. `wifi connect` lets you pick one and asks for its password. You can also type the name.
Spaces are fine:

```board
wifi connect my home network
```

The board remembers the network. See if you are online:

```board
wifi status
ping example.com
```

## Join by itself at every start

```board
wifi auto on
```

## Look after your networks

| Type | What it does |
|---|---|
| `wifi list` | Shows the saved networks |
| `wifi add cabin` | Saves a network without joining it |
| `wifi forget cabin` | Removes one |
| `wifi disconnect` | Leaves the network |
| `wifi off`, `wifi on` | Turns the radio off or on |

Saved passwords are locked with a key that belongs to this one board. Copying the settings file to another board does not give them away.

## Which address does it have?

`wifi status` shows it. You need it to [log in over the network](ssh.md). `lanscan` finds the other devices on the same network.

To give the board a fixed address:

```board
net static 192.168.1.50 255.255.255.0 192.168.1.1
net dhcp
```

The three numbers are the address, the mask and your router. `net dhcp` goes back to an address from the router.

## Turn every network off

```board
sudo network off
```

This stops Wi-Fi, Bluetooth, logins over the network, and the computer's internet over USB. It stays off after a restart. Only someone at the
board's own USB cable can turn it back on, with `sudo network on`.

`radio off` is the smaller switch. It stops only Wi-Fi and Bluetooth.

## It does not work?

- The board only sees **2.4 GHz** networks. A network that is only on 5 GHz does not show up.
- **Wrong password:** type `wifi forget` and the name, then join again.
- Move closer to the router, and scan again.
