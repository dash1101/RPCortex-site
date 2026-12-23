# Type commands

You type a command and press Enter. The board answers. This place is called the **shell**.

You can follow along in your browser, in [the simulator](https://rpc.phylaxlabs.app/try). The examples on this page work there too.

## Ask for help

| Type | You get |
|---|---|
| `help` | The topics |
| `help files` | The commands of one topic |
| `help wifi` | Everything about one command |
| `help paging` | A search, because no command has that name |
| `help -a` | Every command |

On a Pico and a Pico W the help is shorter, to save room. [Every command](commands.md) has the long version.

## Keys that save time

| Key | What it does |
|---|---|
| Tab | Finishes the command or file name for you |
| Up, Down | Brings back what you typed before |
| Ctrl+C | Stops what is running, or clears the line |
| Ctrl+A, Ctrl+E | Jumps to the start or the end of the line |
| Ctrl+W | Deletes the word before the cursor |
| Ctrl+U | Deletes everything before the cursor |

`history` lists what you typed. The board keeps the last 16 lines, until it restarts.

## Read the answers

A short mark at the start of a line tells you what kind of message it is:

| Mark | Meaning |
|---|---|
| `[:]` | Working on it |
| `[@]` | It worked |
| `[?]` | Good to know |
| `[!]` | It did not work |

## Put commands together

| Type | What happens |
|---|---|
| `a ; b` | Runs a, then b |
| `a && b` | Runs b only if a worked |
| `a || b` | Runs b only if a did not work |
| `a | b` | Gives the output of a to b |
| `a > file` | Writes the output of a into a file |
| `a >> file` | Adds it to the end of the file |

For example, this shows only the lines of the log that have the word `error`:

```board
logdump | grep error
```

Messages with a mark, like `[!]`, still go to your screen. They are not written into the file.

## Names with spaces

Put quotes around them:

```board
cat "my notes.txt"
```

## Your own short names

An **alias** is a short name for a longer command. It works for every account on the board, so it needs `sudo`:

```board
sudo alias up=update check
up
sudo unalias up
```
