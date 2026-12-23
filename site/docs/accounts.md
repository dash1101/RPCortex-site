# Accounts and sudo

After the first start there are two accounts:

- **`root`** can do everything. It has the password you chose.
- **`guest`** has no password. It can look around, but it can't change the system.

## What sudo is for

Some commands change the board itself: installing a package, updating, or choosing what runs at start. Put `sudo` in front of
them. It asks for **your** password, even if you are `root`.

```board
sudo pkg install greet
```

Why ask, when you are logged in already? A board that is left on a desk stays logged in. The password shows that it is really
you.

- The password counts for **5 minutes**. Each use starts the time again.
- `sudo -k` forgets it right away.
- `sudo -l` lists everything that needs it.

If you forget `sudo`, the board tells you what to type:

```output
[!] 'pkg install' changes the system. Run it with sudo: sudo pkg install greet
```

[What needs sudo](needs-sudo.md) has the whole list.

## Add an account

```board
mkacct sam
users
```

That makes an ordinary account. This makes one that can use `sudo`:

```board
sudo mkacct alex --admin
```

## Change a password

```board
passwd
sudo passwd sam
```

The first changes your own. The second changes somebody else's.

## Give or take away rights

```board
sudo usermod sam admin on
sudo usermod sam admin off
sudo rmuser sam
```

`rmuser` removes the account.

## Start without a login

A board in a box may not have anyone to log in. This makes it start straight into an account:

```board
sudo autonomy on root
sudo autonomy off
```

> Anyone who can touch the board can then use that account. They still need the password for `sudo`.

Forgot your password? There is [a way back in](forgot-password.md).
