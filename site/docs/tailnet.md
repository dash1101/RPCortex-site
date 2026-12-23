# Join a Tailscale network

**Tailscale** connects your own devices to each other, wherever they are. The `tailnet` package puts a **Pico 2 W** on that network. Then you can
log in to it from anywhere, without opening your home network to the world.

It also works with Headscale. It does not run on the other boards.

## Set it up

1. Install it:

   ```board
   sudo pkg install tailnet
   ```

2. Make an **auth key** in Tailscale's admin page, under **Settings**, **Keys**. Copy it.
3. Join, with your key:

   ```board
   sudo tailnet up --authkey tskey-auth-...
   ```

4. Look at your new address. It starts with `100.`:

   ```board
   tailnet status
   ```

Turn on [the SSH server](ssh.md), and log in to that address from any of your devices.

## Join at every start

```board
sudo service add tailnet run
```

## Other commands

| Type | What it does |
|---|---|
| `tailnet status` | Is it connected, and to whom |
| `tailnet ip` | Only the address |
| `tailnet ping laptop` | Can it reach that device |
| `sudo tailnet down` | Leave, until you start it again |
| `sudo tailnet logout` | Leave and forget the keys |

For your own server, add `--login-server` and its address to `tailnet up`. `--hostname` sets the name that others see.

## Good to know

- It needs a lot of memory. Next to the [Phylax D1](https://phylaxlabs.app/docs/) software, there is little room for anything else.
- With MagicDNS on, you can use names instead of addresses. `ping laptop` works from the board.
- The board can't be an exit node, and it can't share your home network with the others.
