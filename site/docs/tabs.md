# Several shells at once

`tabs` puts several shells into one terminal, like tabs in a browser.

```board
tabs
```

A bar at the bottom shows your tabs, the time, and how busy the board is.

This works on the **Pico 2**, **Pico 2 W** and **ESP32-S3**. The standard version for the Pico and Pico W does not have it.

## The keys

Press **Ctrl+B** first, let go, and then press the next key.

| Key | What it does |
|---|---|
| Ctrl+B, then `c` | Open a new tab |
| Ctrl+B, then `n` or `p` | Next or previous tab |
| Ctrl+B, then `x` | Close this tab |
| Ctrl+B, then `,` | Give this tab a name |
| Ctrl+B, then `[` | Scroll back. `q` returns |
| Ctrl+B, then `d` | Close every tab and leave |
| Ctrl+B, then `?` | Show every key |

These work without Ctrl+B:

- **Alt** and a number goes to that tab.
- The **mouse wheel** scrolls back. A **click** on the bar picks a tab.
- To select text with the mouse, hold **Shift**.

## If Ctrl+B is taken

Some programs on your computer use Ctrl+B themselves. You can choose another letter:

```board
reg set Tabs.Prefix a
```

Then it is Ctrl+A. `settings` has this too, with the other choices for the bar.
