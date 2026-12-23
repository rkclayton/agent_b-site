title: Run Agent_b on Linux
desc: Start the experimental Linux build and open it from your PC over SSH.
on: Linux
keys: ubuntu debian server headless ssh tunnel amd64 arm64 tar checksum
related: choose-a-model, pair-a-phone, connectors

The Linux build is experimental. It has no window of its own. You run it on a Linux computer and open it in a browser.

## Download

Get the archive for your processor and the checksum file, and keep them in the same folder.

- [amd64 (most PCs and servers)](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-amd64.tar.gz)
- [arm64](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-arm64.tar.gz)
- [Checksums](https://github.com/rkclayton/agent_b/releases/latest/download/agentb-linux-SHA256SUMS)

## Start it

On the Linux computer, set `arch` to `amd64` or `arm64` and run:

```
arch=amd64
archive=agentb-linux-$arch.tar.gz
grep "  $archive\$" agentb-linux-SHA256SUMS | sha256sum --check --strict - &&
  tar -xzf "$archive" && chmod +x agentb && ./agentb
```

## Open it from your PC

1. On your PC, run this and leave it open. Replace `USER@HOST` with your sign-in for the Linux computer.

```
ssh -N -L 8790:127.0.0.1:8790 USER@HOST
```

2. Copy the whole address Agent_b printed on the Linux computer, including the part after `#`, into your browser. Keep that address private.
3. Connect to a model in Setup.

## What is different from Windows

- Settings → Credentials cannot store keys or sign-ins, because that store uses Windows encryption. This includes Google and Microsoft sign-in.
- There are no desktop notifications, built-in model install or Kokoro voice.
- Anonymous diagnostics are unavailable.

## Stop and update

Press **Ctrl+C** on the Linux computer to stop. To update, download the new archive and run the same steps.
