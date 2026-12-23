# Memory

These boards have very little memory. RPCortex is careful with it, but you can still run out.

## How much is left

```board
meminfo
```

Look at the line **Largest block**. It matters more than the total. A program needs one free piece that is big enough. Many small pieces don't
help.

## Get some back

```board
freeup
apps
```

`freeup` lets go of packages that nobody uses. They load again when you need them. `apps` shows which packages are in memory now.

If that is not enough, stop a [service](background.md) you don't need, or restart the board.

## Swap: memory on the storage

The board can put memory that it does not need right now on its storage. This is called **swap**. The automatic kind is on already. It
moves tabs you are not looking at, for example.

```board
swap
swap auto
```

`swap` shows how much is in use. `swap auto` shows what was moved, and why not more.

A few packages ask for more memory than the board has. You can give them a bigger swap file:

```board
sudo swap on
sudo swap off
```

Without a size it takes 256 KB in `/swap`. It comes back at every start until you turn it off.

> Swap does not make every program fit. Most of what a program needs must stay in real memory.

Storage wears out a little with each write. If you use swap a lot, a [memory card](memory-card.md#use-it-for-swap) is a better place.
