# What needs sudo

There are three kinds of commands. Some are free for everyone. Some need an **admin** account, like `root`. And some change the system, so they also need
**sudo** and your password.

On the board, `sudo -l` prints a short form of this list.

| Command | Free for everyone | Admin | Admin with sudo |
|---|---|---|---|
| `pkg` | | `list`, `search`, `info`, `update`, `repo` | `install`, `remove`, `upgrade`, `repo add`, `repo remove`, `certs install` |
| `update` | | `check`, `rollback`, `system`, `channel` | `install`, `from-file`, `rollback --now`, `system install`, `channel` with a name |
| `features` | the list, `available` | | `add`, `remove`, `cancel` |
| `driver` | `list`, `info` | `scan` | `install`, `remove`, `use` |
| `ssh` | the client, `server status`, `server fingerprint` | | `server on`, `off`, `port`, `rekey` |
| `startup`, `task`, `service` | | `list` | everything else |
| `network` | | `status` | `off`, and `on` at the USB cable |
| `bt` | | `scan`, `advertise`, `link list`, `link revoke` | `link on`, `link off` |
| `swap` | the status, `test`, `auto` | | `on`, `off`, `auto on`, `auto off` |
| `autonomy` | | `status` | `on`, `off` |
| `alias`, `unalias` | the list | | making or removing one |
| `mkacct` | | an ordinary account | with `--admin` |
| `passwd` | your own | | somebody else's |
| `usermod`, `rmuser` | | | always |
| `stock` | `list` | | bringing one back |
| `run` | a script | | a package, on a Pico, Pico W or ESP32-S3 |
| `date` | reading it | `set` | |
| `ntp` | `show`, `server` | `sync`, `server` with a name | |
| `safeboot` | | a plain restart | with a command |
| `reg` | | reading, and most settings | settings that decide who gets in or what runs |
| `regreset`, `factoryreset`, `failboot`, `memfrag` | | | always |

Commands that are not here need no `sudo`.

## Files

- Anyone can read most of `/os` and `/etc`. **Changing** anything there needs `sudo`.
- The account file and the board's keys need `sudo` even to read.
- You can't look into another person's `.ssh` folder, or change anything in their home.

## Where nobody can type a password

- What runs at start, as a service or on a timer already runs with sudo.
- A command in the background can't ask. It works if you used `sudo` in the last 5 minutes, and is refused if not.

[PERMISSIONS.md on GitHub](https://github.com/dash1101/RPCortex/blob/main/PERMISSIONS.md) has the reasons behind this.
