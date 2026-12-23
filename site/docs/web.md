# Download things and use the web

These work over Wi-Fi. On a board without Wi-Fi they [go through your computer](no-wifi.md).

## Save a file

```board
wget https://example.com/list.txt
wget https://example.com/list.txt /home/root/list.txt
```

## Show a page or talk to a service

```board
curl https://example.com
curl -I https://example.com
curl https://example.com/api -X POST -d hello
```

`-I` shows only the headers. `-X` and `-d` send something. `-o` and a name saves the answer to a file.

The board checks that a secure (`https`) address is really who it says it is.

## Run a script from the internet

```board
runurl https://example.com/setup.rps
```

It asks first. Say yes only if you know who wrote the script.

## Read web pages

`comet` is a small web reader. It shows pages as text.

```board
sudo pkg install comet
comet example.com
comet search raspberry pi pico
comet wiki Raspberry Pi
```

On the page, the up and down arrows go from link to link, Enter opens one, the left arrow goes back, and `q` leaves.

- On a **Pico W**, secure pages do not open over Wi-Fi, because the memory runs out. They do open through your computer.
- `comet ask` talks to Claude, an AI. It needs your own key from Anthropic. `comet ask key` saves it.

## Make a small website

`httpd` turns the board into a web server. Put your pages in a folder, with one called `index.html`:

```board
sudo pkg install httpd
mkdir /home/root/web
edit /home/root/web/index.html
httpd site /home/root/web
```

It prints an address. Open that in a browser on the same network. Ctrl+C stops it.

To keep it running while you do something else:

```board
httpd bg site /home/root/web
httpd status
httpd stop
```

> `httpd` without `site` shows **every file on the board** to anyone on your network, without a password. Only do that on a network you
> trust.
