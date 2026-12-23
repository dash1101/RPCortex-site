# Share your package

There are two ways. You can hand somebody the file, or put it in the list that every board reads.

## Hand over the file

The file `build/yourpackage.app` works on every Pico. The other person installs it like this:

```computer
rpc install yourpackage.app
```

Or on the board, from a file that is already there:

```board
sudo pkg install /usb/yourpackage.app
```

## Put it in the list

The list is the [RPCortex-repo](https://github.com/dash1101/RPCortex-repo) repository on GitHub. Its folder `repo-v2` is for version 2.

1. Build your package.
2. Copy `build/armv6m/yourpackage.app` to `repo-v2/packages/`.
3. Copy `build/armv8m/yourpackage.app` to `repo-v2/packages/armv8m/`.
4. Add a description and your name to `repo-v2/meta.json`.
5. Make the list again:

   ```computer
   cd RPCortex-repo/repo-v2
   ./make_index.py
   ```

6. Open a pull request with the files you added and the new `index.json`.

`make_index.py` checks your package the same way the build does. It looks for a folder called `RPCortex-v2` beside `RPCortex-repo`. If yours has another name,
add `--pkgcheck` and the path to `tools/pkgcheck.py`.

Read [CONTRIBUTING.md](https://github.com/dash1101/RPCortex-repo/blob/main/CONTRIBUTING.md) before you start. It says what the license means for what
you send in.

## A list of your own

A board can read more than one list:

```board
pkg repo
sudo pkg repo add https://example.com/index.json
```

[The repository's README](https://github.com/dash1101/RPCortex-repo/blob/main/repo-v2/README.md) describes the file.
