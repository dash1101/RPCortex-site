# Run things by themselves

The board can run something in the background, at every start, or every few minutes.

## In the background

```board
bg sleep 30
ps
kill 3
```

`bg` starts a command and gives you the prompt back. `ps` lists what is running, with a number for each. `kill` and that number
stops one.

`top` shows the same list and keeps it up to date. Press Ctrl+C to leave.

## Which one do I want?

| You want | Use |
|---|---|
| Something short, once at every start | `startup` |
| Something that keeps running, like a web server | `service` |
| Something every few minutes | `task` |
| To watch a command while you sit there | `watch` |

The first three need `sudo`. They also run with sudo already, so they never stop to ask for a password.

## At every start

```board
sudo startup add echo Good morning
startup list
sudo startup remove 1
```

Commands run in order, one after the other. A command that never ends holds up the others. Use a service for that.

## Something that keeps running

```board
sudo service add httpd site /home/root/web
reboot
service status
```

It starts with the board. If it fails, the board starts it again. `sudo service remove 1` takes the first one off the list.

## Every few minutes

The number is in seconds. This sets the clock every hour:

```board
sudo task add 3600 ntp sync
sudo task start
```

`sudo task start` turns the timer on until the next restart. To have it on after every start, add it to the startup list:

```board
sudo startup add task start
```

## Watch something

```board
watch -n 5 meminfo
```

This runs `meminfo` again every 5 seconds, until you press Ctrl+C.

## If a start command causes trouble

`safeboot` restarts the board with none of these. Then you can remove the one that is wrong. See
[When it will not start](recovery.md).
