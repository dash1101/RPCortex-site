# Files and folders

Folders are separated by `/`. The top folder is just `/`. Big and small letters matter: `Notes.txt` and `notes.txt` are two
different files.

## Look around

```board
ls
cd /etc
pwd
cd
```

`ls` lists the folder you are in. `cd /etc` goes to another folder. `pwd` tells you where you are. `cd` on its own takes you
home.

`tree` shows a folder and everything inside it. `df` shows how much room is left.

## Make, copy, move and delete

| To do this | Type |
|---|---|
| Make a folder | `mkdir notes` |
| Copy a file | `cp list.txt copy.txt` |
| Move or rename | `mv copy.txt notes/old.txt` |
| Delete a file | `rm old.txt` |
| Delete every `.txt` file here | `rm *.txt` |
| Delete a folder with everything in it | `rm -r notes` |

> There is no trash can. What you delete is gone.

## Read a file

```board
cat list.txt
head list.txt 5
tail list.txt 5
```

`cat` prints the whole file. `head` and `tail` print the first or last lines.

## Edit a file

```board
edit list.txt
```

If the file does not exist, the editor makes it. `nano`, `vi` and `vim` open the same editor.

| Key | What it does |
|---|---|
| Ctrl+S | Save |
| Ctrl+X | Leave. If you changed something, press it twice to throw the change away |
| Arrows, Page Up, Page Down | Move |
| Home, End | Start or end of the line |

## Search

```board
find notes
grep milk list.txt
```

`find` looks for files by name. `grep` looks for text inside a file.

## Where things are

| Folder | What is in it |
|---|---|
| `/home` | One folder for each account. Keep your files here. |
| `/usb` | Files on their way to or from a computer |
| `/tmp` | Scratch space. It is emptied at every start. |
| `/etc` | What runs at start, in the background and on a timer |
| `/os` | The system: settings, accounts and packages |
| `/sd` | A [memory card](memory-card.md), when there is one |

Changing anything in `/etc` or `/os` needs [sudo](accounts.md).
