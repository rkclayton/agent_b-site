title: Run Agent_b on Linux
desc: Install the experimental desktop app, or run it on a server and open it over SSH.
on: Linux
keys: ubuntu debian deb desktop package apt server headless ssh tunnel amd64 arm64 tar checksum
related: choose-a-model, pair-a-phone, keys-and-sign-ins

The Linux build is experimental. Use the desktop app on a computer with a screen. Use the headless version on a server.

Most PCs and servers are `amd64`. Computers with an ARM processor are `arm64`.

## Desktop app

It is made for Ubuntu 24.04 and compatible Debian-based systems.

1. Download the package for your processor: [amd64](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-desktop-amd64.deb) or [arm64](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-desktop-arm64.deb). You can check it against the [checksums](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-desktop-SHA256SUMS).
2. In the download folder, run this. For ARM, change `amd64` to `arm64`.

```
sudo apt install ./agentb-desktop-amd64.deb
```

3. Open it from the application menu.
4. In Setup, install a model on this computer or connect to a server. An installed model runs on the processor, not the graphics card.

To open Agent_b when you sign in to Linux, turn that on in **Settings → About**.

If you also run the headless version with the same data, stop that first.

## Server or headless

Get the archive for your processor and the checksum file, and keep them in the same folder.

- [amd64](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-amd64.tar.gz)
- [arm64](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-arm64.tar.gz)
- [Checksums](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-SHA256SUMS)

On the Linux computer, set `arch` to `amd64` or `arm64` and run:

```
arch=amd64
archive=agentb-linux-$arch.tar.gz
grep "  $archive\$" agentb-linux-SHA256SUMS | sha256sum --check --strict - &&
  tar -xzf "$archive" && chmod +x agentb && ./agentb
```

### Open it from your PC

1. On your PC, run this and leave it open. Replace `USER@HOST` with your sign-in for the Linux computer.

```
ssh -N -L 8790:127.0.0.1:8790 USER@HOST
```

2. Copy the whole address Agent_b printed on the Linux computer, including the part after `#`, into your browser. Keep that address private.
3. Connect to a model in Setup.

### Sign in to an account

Keys and sign-ins work on Linux too. When you sign in with a browser, Settings shows the link and a port number. Forward that port over SSH in the same way, then open the link on your PC. For Microsoft, you can use a device code instead.

### Use the browser tools

Install Chromium, Chrome or Edge on the Linux computer. It does not need a screen.

## What is different from Windows

- The permission choices are **Ask** and **Skip permissions**. Contained mode is not available.
- Saved keys are protected by file permissions, not encryption.

## Update

For the desktop app, download and install the new package. For the headless version, press **Ctrl+C** to stop it, then download the new archive and run the same steps.
