# Back up and restore

## Everything, onto your computer

You need [the rpc command](rpc-command.md).

```computer
rpc backup board.zip
```

This saves your files and the lists of what runs by itself. It leaves out the system. To save more:

| Add | You also get |
|---|---|
| `--with-packages` | The packages that are installed |
| `--with-system` | Settings, saved Wi-Fi networks, accounts and keys. It asks for your password |

```computer
rpc backup board.zip --with-packages --with-system
```

> A backup with `--with-system` can be used to get into your board. Keep it as safe as the board itself.

## Put it back

See what would happen first. Then do it:

```computer
rpc restore board.zip --dry-run
rpc restore board.zip
```

It asks before it replaces settings and accounts. After that the board restarts.

## Only the settings, on the board

The `backup` package keeps copies of your settings and accounts on the board itself. That is handy before you try something:

```board
sudo pkg install backup
sudo backup create before
backup list
sudo backup restore before -y
```

`restore` ends with a restart. This does not save your files.
