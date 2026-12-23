title: Save keys and sign-ins
desc: Store a web API key or account sign-in so Agent_b can use it without the model seeing it.
on: Windows, Linux
keys: credentials password api key token bearer basic header secret vault login ssh
related: connect-google, connect-microsoft, connectors, permissions

Keep secrets in **Settings → Keys and sign-ins**, not in chats. Agent_b uses each one by name and sends it only to the address you allow. The model never sees it.

## Save a web API key

!shot credential-key

1. Open **File → Settings → Keys and sign-ins** and select **Add a key or sign-in**.
2. For **Type**, choose **Paste a key from a website**.
3. Enter a **Name**. Under **Websites it works on**, enter the service's addresses, one per line, such as `https://api.example.com`.
4. Paste the **Key**.
5. If the service does not use a standard key, change **How the site expects it** under **Advanced**. You can choose **Username and password** or **Custom header**.
6. Select **Save**.

Addresses must start with `https://`. Each address can belong to one saved key or sign-in.

A key for your model's server goes in **Settings → Agents & models**, not here.

## Save an account sign-in

- [Connect your Google account](/help/connect-google/)
- [Connect a Microsoft account](/help/connect-microsoft/)

## Ask before each use

Turn on **Ask before using a stored login** in **Settings → Permissions**. You can also set how many hours an approval lasts.

## Change or remove one

Use **Edit** or **Remove** in its row. Saved values cannot be shown again, so enter a new one to replace it.

## SSH

Agent_b lists the hosts in your SSH config and uses your key sign-in. It does not store SSH passwords.

## How they are protected

On Windows, secrets are encrypted for your Windows user. Other users of the PC cannot read them, but a program running as you could ask Windows to decrypt them.

On Linux, secrets are kept in files that only your account can open. They are not encrypted.
