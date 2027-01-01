title: Fix phone problems
desc: Get pairing, connection and file transfers working between your phone and PC.
on: Windows, Android, iPhone
keys: qr not scanning disconnected relay direct broker unreachable fingerprint transfer stuck offline
related: pair-a-phone, use-your-phone, notifications

Start on the PC at **File → Settings → Account & devices** and read the **Connection** line.

| It says | What to do |
| --- | --- |
| Not paired | [Pair the phone](/help/pair-a-phone/) |
| Paired, broker unreachable | The PC cannot reach Agent_b's connection server. Check its internet connection, firewall or VPN. |
| Paired, holding, phone not connected | The PC is ready. Open the app on your phone and check its internet connection. |
| Paired, phone connected | The link is working |

## The code will not pair

1. Select **Cancel**, then **Pair a phone** for a new code.
2. Scan with the Agent_b phone app. The normal camera app only opens a [page that tells you to use the app](/pair).

## The fingerprints do not match

Do not confirm. Cancel and pair again.

## Chat works but files do not move

Files wait for a local or direct connection, and the **Connection** line says `relay`. Some networks do not allow a direct one. Try both devices on the same Wi-Fi. On the PC, check that **Local network** in **Settings → Account & devices** says **On**. If it says **Blocked by Windows**, select **Allow**.

## The phone cannot open a folder

Access lasts one hour. Grant it again under **Phone access** on the PC.

## Notifications do not arrive

Select **Send test** beside **Phone** in **Settings → Notifications**. See [Get notifications](/help/notifications/).

## Still stuck

Open **Pairing log** in **Settings → Account & devices** for the exact reason. As a last step, select **Unpair** and pair again.
