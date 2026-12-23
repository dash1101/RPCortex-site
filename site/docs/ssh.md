# Log in over the network

**SSH** lets you use the board from another computer, without a cable. It is protected by a password or a key, and nobody can read along.

The **Pico 2 W**, **Pico W** and **ESP32-S3** can do this by themselves. For the other two there is
[a way through a computer](#a-board-without-wi-fi).

## Turn it on

It is off until you say so:

```board
sudo ssh server on
wifi status
```

The first command also prints a **fingerprint**, a long line that starts with `SHA256:`. Keep it on your screen. The second shows
the board's address.

## Log in

On a computer on the same network, with your board's address:

```computer
ssh root@192.168.1.40
```

The first time, your computer shows a fingerprint and asks if you trust it. It should be the same one. Then type your password.

Now you have the board's prompt. `logout` ends it. You can also run one command and come straight back:

```computer
ssh root@192.168.1.40 'df'
```

Two people can be logged in at once. An account without a password, like `guest`, can't log in this way.

## sudo over the network

`sudo` asks for the password again in every login. If you send a single command, add `-t`, so it can ask:

```computer
ssh -t root@192.168.1.40 'sudo pkg install greet'
```

## Log in without a password

A **key** is a file on your computer that takes the place of the password. If you don't have one yet, `ssh-keygen` makes it. Then put the public half on the
board, for example with [the rpc command](rpc-command.md):

```computer
rpc put ~/.ssh/id_ed25519.pub /tmp/key.pub
```

```board
mkdir /home/root/.ssh
cat /tmp/key.pub >> /home/root/.ssh/authorized_keys
```

Use the name of your own account instead of `root`, if you have another. Ed25519, ECDSA and RSA keys all work.

## More about the server

| Type | What it does |
|---|---|
| `ssh server status` | Is it on, and who is logged in |
| `ssh server fingerprint` | Show the fingerprint again |
| `sudo ssh server port 2222` | Use another port, from the next time it starts |
| `sudo ssh server off` | Turn it off |

It turns on again at every start, until you turn it off.

## From the board to another computer

```board
ssh sam@192.168.1.10
```

Ctrl and `]` ends the connection. `ssh keygen` makes a key for the board, and prints the line to put on the other computer.

This direction is tested on a computer, not on a board yet.

## A board without Wi-Fi

A Pico or a Pico 2 can use the network of the computer it is plugged into. That computer needs an SSH server and
[RPC Studio](rpc-command.md). Add one line to `~/.ssh/authorized_keys` on it, with your board's serial number and your own key in the right places:

```file
command="rpc gateway your-board-serial",restrict,pty ssh-ed25519 AAAA... sam@laptop
```

`rpc ports` shows the serial number. Now anyone who logs in with that key gets the board, and nothing else on that computer:

```computer
ssh -t sam@that-computer
```

The board still asks for its own name and password.

## What it can't do

- Copy files with `scp` or `sftp`. Use [RPC Studio](studio-wireless.md) for that.
- Forward ports, or pass your keys on.

The technical side is in [SSH.md on GitHub](https://github.com/dash1101/RPCortex/blob/main/SSH.md). Nobody outside the project has reviewed the code, so
use it on networks you trust.
