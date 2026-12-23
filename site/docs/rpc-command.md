# The rpc command

`rpc` does everything RPC Studio does, from your computer's own terminal. That makes it good for scripts.

## Install it

With Python 3.8 or newer:

```computer
pip install git+https://github.com/dash1101/rpcortex-studio
rpc info
```

Without Python, download the single file for your system from
[the download page](https://github.com/dash1101/rpcortex-studio/releases/latest). It is called `rpcortex-studio-`, with your system behind it. Type that
name where these guides say `rpc`.

With one board plugged in, `rpc` finds it by itself. With more than one, it asks. You can also say which:

```computer
rpc ports
rpc --port COM5 info
```

## Everyday commands

| You want to | Type |
|---|---|
| Open the board's terminal | `rpc term` |
| Run one command | `rpc exec "df"` |
| Send a file | `rpc put list.txt /home/root/` |
| Get a file | `rpc get /home/root/list.txt` |
| Send a whole folder | `rpc put -r web /home/root/web` |
| List a folder | `rpc ls /home/root` |
| Install a package | `rpc install calc` |
| See the log | `rpc log` |
| Restart the board, and wait for it | `rpc reboot --wait` |
| Save everything | `rpc backup board.zip` |
| Put on a new version | `rpc flash file.uf2` |

Ctrl and `]` leaves the terminal. `rpc` and a command with `--help` explains that command, for example `rpc put --help`.

`rpc install calc` downloads the package on your computer, so the board doesn't need the internet.

## A full screen in the terminal

```computer
rpc tui
```

This has the files, packages, updates, the log and a terminal on one screen. The numbers 1 to 6 switch between them, `?` shows the keys, and `q` leaves. On Windows,
type `pip install windows-curses` once before.

## More than one board

```computer
rpc devices
rpc connect 2
```

`rpc devices` lists the boards on your USB ports and your network, and the ones it remembers. `rpc connect` opens one of them by its number.

## In a script

`rpc exec` ends with the same result as the command on the board: 0 when it worked. It can't ask for a password then, so give it one:

```computer
RPC_PASSWORD=yourpassword rpc exec "sudo pkg upgrade"
rpc exec --timeout 10 "sysinfo"
```

For Python there is a library. [The README on GitHub](https://github.com/dash1101/rpcortex-studio#as-a-library) shows it.
