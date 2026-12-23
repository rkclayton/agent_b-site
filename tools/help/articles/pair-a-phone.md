title: Pair your phone with your PC
desc: Scan a code to link an Android phone or iPhone, then check that both screens match.
on: Windows, Linux, Android, iPhone
keys: qr code scan link mobile app fingerprint unpair devices relay direct
related: use-your-phone, phone-problems, notifications

The phone app talks to Agent_b on your computer. The computer does the work, so it has to be on with Agent_b running.

> The phone apps are still in development. **Settings → Devices** links to the Android test page on Google Play. See [Mobile](/mobile/) for what they do.

## Pair

!shot pair-pc

1. On the computer, open **File → Settings → Devices**.
2. Select **Pair a phone**. A QR code appears and stays until you pair or cancel.
3. In the phone app, choose **Pair a device** and scan the code.
4. Compare the **Fingerprint** on both screens.
5. If they are the same, select **They match**.

If the fingerprints differ, cancel and start again.

!shot android-drawer

The pairing survives restarts and updates.

## Check that it works

The **Connection** line on the computer should say the phone is connected. It adds `lan`, `direct` or `relay`.

- **Lan** means both are on the same network. If **Local network** says **Blocked by Windows**, select **Allow** once.
- **Direct** means the two devices reached each other over the internet.
- **Relay** means messages pass through Agent_b's server. They are encrypted and the server cannot read them. File transfers wait for a direct connection. The relay needs Agent_b Pro.

## Optional account

**Devices → Account** can sign you in with an emailed code. You can then approve devices and see relay use. You do not need an account to pair with a QR code.

## Unpair or replace a phone

On the Free plan, pairing a new phone replaces the paired one. The pairing page says so first.

Select **Unpair** beside the phone in **Settings → Devices**.
