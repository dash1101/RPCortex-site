# The first start

The first time it starts, RPCortex asks five things. You can change all of them later.

1. **A password for `root`.** This is the main account. Don't lose it: you need it to install and change things.
2. **Your name.** You can skip this.
3. **A name for the board.** It is `vela` if you leave it blank.
4. **Wi-Fi.** Say yes, pick your network and type its password. Also say yes when it asks to reconnect at every start. A board
   without Wi-Fi skips this step.
5. **Your time zone**, in whole hours from UTC. New York in winter is `-5`.

Then log in as `root`, with your new password. You can't see the password while you type it. That is normal.

## You are in

This is the **prompt**. It shows your account, the board's name, and the folder you are in:

```output
root@vela:/>
```

Type these one at a time, and press Enter after each:

```board
help
sysinfo
ls
```

`help` lists what you can do. `sysinfo` describes the board. `ls` shows the files in this folder.

## Install something

A **Pico** or a **Pico 2** has no Wi-Fi, so it [uses your computer's internet](no-wifi.md) for this. Set that up first.

This installs a small example and runs it:

```board
pkg update
sudo pkg install greet
greet
```

`pkg update` fetches the list of packages. `sudo` means "I am allowed to change this board", so it asks for your password.

## See if there is a newer version

```board
update check
```

[Update, and go back](update.md) explains the rest.

## Where to go next

- [Type commands](shell.md) shows the keys that save you time.
- [Files and folders](files.md) shows how to look around.
- [Join Wi-Fi](wifi.md), if you skipped it.
