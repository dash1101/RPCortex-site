# Settings

## The settings screen

```board
settings
```

Use the arrows to move and Enter to change something. `q` saves and leaves.

| Setting | What it does |
|---|---|
| Device name | The name in the prompt |
| Owner | Your name, shown by `sysinfo` |
| UTC offset | Your time zone in whole hours |
| WiFi autoconnect | Join a saved network at every start |
| Keep rollback | Keep the old version when you update, on a Pico |
| Auto paging | Let the board move unused memory to storage |
| Colour | Colors in the terminal |
| Idle logout | Log out after this many minutes. 0 is off |

`settings` is a small package that comes with the system. If the board says that it is missing, this brings it back:

```board
sudo update system install settings
```

## The clock

The board forgets the time when it loses power. With Wi-Fi it sets the clock by itself after it starts.

By hand:

```board
date
date set 2026-12-24 18:30:00
ntp sync
```

`ntp sync` gets the time from the internet. If only the hour is wrong, change **UTC offset** in `settings`.

## One setting at a time

Every setting has a name, such as `System.Device_ID`. You can read or change one directly:

```board
env System
reg get System.Device_ID
reg set System.Device_ID kitchen
```

`env` lists them all. Add a word like `System` to see one part.

## Put every setting back

```board
sudo regreset --yes
```

This also forgets your saved Wi-Fi networks. Your files, accounts and packages stay.

## Suggestions

`tips` looks at the board and tells you what it would change. `tips dismiss` and the name in brackets hides one.
