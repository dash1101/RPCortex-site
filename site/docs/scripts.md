# Write a script

A script is a text file with commands in it, one on each line. The name ends in `.rps`.

## Your first script

```board
edit hello.rps
```

Type this, press Ctrl+S to save and Ctrl+X to leave:

```file
# Lines that start with # are notes for you.
prompt name What is your name?
echo Hello $name
set n 3
while gt $n 0
  echo Counting down: $n
  dec n
end
```

Now run it:

```board
./hello.rps
```

Every line that is not one of the words below runs as if you typed it.

## Remember something

| Line | What it does |
|---|---|
| `set name value` | Keeps a value |
| `$name` | Puts it into a line |
| `inc n` | Adds 1 |
| `dec n` | Takes 1 away |
| `prompt name Question?` | Asks, and keeps the answer |
| `capture name command` | Runs a command and keeps what it prints |

## Make a choice

```file
if exists /usb/list.txt
  echo The list is here.
else
  echo No list yet.
end
```

| Test | True when |
|---|---|
| `eq a b`, `ne a b` | They are the same, or not |
| `gt a b`, `lt a b` | a is greater, or less |
| `ge a b`, `le a b` | The same, but equal counts too |
| `contains a b` | b is somewhere in a |
| `exists path` | The file or folder is there |
| `empty a` | There is nothing in it |
| `not` and a test | The opposite |

Any other command works as a test too. It counts as true when the command worked:

```file
if ping example.com 1
  echo We are online.
end
```

## Repeat

`while` and a test repeats the lines until `end`. `break` leaves the loop, and `continue` goes to the next round. `stop` ends the
whole script.

## Stop a script

Press Ctrl+C.

## Good to know

- A script can be 8 KB at most.
- To run it at every start, add it to the [startup list](background.md#at-every-start). Keep that script in `/etc`. The board does not
  pass on `sudo` to a script that an ordinary account could change.
- `runurl` downloads a script and runs it. Only use it with addresses you trust.
