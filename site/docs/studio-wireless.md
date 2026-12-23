# Without a cable

Once your computer or browser knows the board, you can use RPC Studio without the cable. This is for a **Pico 2 W** and a **Pico W**.

| | Over Wi-Fi | Over Bluetooth |
|---|---|---|
| Works in | The desktop app and the Android app | The browser |
| How far | Anywhere on your home network | In the same room |

The terminal needs the cable, or [a login over the network](ssh.md). Everything else works.

## Over Wi-Fi

The board has to be on Wi-Fi.

**With the cable, once:**

1. Connect the board in the desktop app, and open **Device**.
2. Choose **Pair this computer for Wi-Fi**. It turns on the board's login over the network, so it asks for your password.
3. From now on, choose **Connect over Wi-Fi** on the **Connect** screen.

**Without any cable:**

1. On the board, type `sudo ssh server on`. It prints a fingerprint.
2. In the desktop app, open **Connect** and choose **Find boards on this network**.
3. Choose **Pair** beside your board. Check that the fingerprint is the same. Then type your account and password.

The Android app pairs over the cable, on its device screen.

## Over Bluetooth

This works in Chrome, Edge and Opera, on Windows, a Mac, ChromeOS and Android. Firefox and Safari can't do it. On Linux you may have to turn on
`chrome://flags/#enable-web-bluetooth` first.

1. Connect with the cable, and open **Device**.
2. Choose **Pair this browser**. It asks for your password.
3. Choose **Turn the Bluetooth link on**. You only do this once.
4. Unplug the cable. On **Connect**, choose **Connect over Bluetooth**.

## Forget a computer or a browser

If you lose a laptop, take away its key. For Bluetooth:

```board
bt link list
bt link revoke <id>
```

`bt link list` shows the names and the ids. For Wi-Fi, take its line out of the file `authorized_keys` in the folder `.ssh` of your home:

```board
edit /home/root/.ssh/authorized_keys
```
