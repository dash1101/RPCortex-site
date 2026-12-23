# RPC Studio

RPC Studio is the program for your computer. It shows the board's files, packages, updates and terminal in one place.

{{image:studio|RPC Studio in the browser, with a pretend board}}

## Which one do I need?

| Version | Good for | Needs |
|---|---|---|
| [In the browser](https://rpc.phylaxlabs.app/tool) | Most people. Nothing to install | Chrome, Edge or Opera on a computer |
| Desktop app | Using the board over Wi-Fi | Windows, macOS or Linux |
| Android app | A phone or a tablet | Android 8 or newer |
| `rpc` command | Scripts, and people who like the terminal | Windows, macOS or Linux |

You can [look around without a board](https://rpc.phylaxlabs.app/studio/?demo).

## Connect

1. Plug the board in with a USB cable.
2. Close other programs that use it, such as PuTTY. Only one can talk to the board.
3. Open RPC Studio and choose **Connect**, then pick your board.
4. If the board asks for a login, type your account and password.

RPC Studio can do what your account can do. When something needs `sudo`, it asks for your password.

## What is in it

| Screen | What you do there |
|---|---|
| Home | See the board at a glance |
| Terminal | Type commands |
| Files | Look through folders, and copy files both ways |
| Run | Run one command and see what comes back |
| Packages | Install, update and remove |
| Firmware | Update RPCortex |
| Device | See details, and pair for use without a cable |
| Settings | Colors, and which account to log in with |

## Install the desktop app

Get it from [the download page](https://github.com/dash1101/rpcortex-studio/releases/latest):

- **Windows**: the file that ends in `windows-x64-setup.exe`
- **Mac**: the file that ends in `macos-arm64.dmg`
- **Linux**: the `.deb` or the `.AppImage`

Windows and macOS warn you the first time, because the app is not signed by them yet.

On **Linux** your account has to be in the `dialout` group. [Open a terminal](terminal.md#on-linux) shows how.

## On Android

Download `rpcortex-studio-android.apk` from the same page. Then plug the board into the phone's USB-C port. The phone powers it, and offers to open
the app.
