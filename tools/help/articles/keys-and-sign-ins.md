title: Save keys and sign-ins
desc: Store a web API key or account sign-in so Agent_b can use it without the model seeing it.
on: Windows
keys: credentials password api key token bearer basic header secret vault login ssh
related: connect-google, connect-microsoft, connectors, permissions

Keep secrets in **Settings → Credentials**, not in chats. Agent_b uses each one by name and sends it only to the address you allow. The model never sees it.

## Save a web API key

!shot credential-key

1. Open **File → Settings → Credentials** and select **Add credential**.
2. For **Use**, choose **Web API key**.
3. Enter a **Name** and the service's **Addresses**, one per line, such as `https://api.example.com`.
4. Choose the **Scheme** the service asks for. Many use **Bearer**. **HTTP Basic** takes a username and password. **Custom header** also asks for the header's name.
5. Enter the key and select **Save**.

Addresses must start with `https://`. Each address can belong to one credential.

A key for your model's server goes in **Settings → Agents & models**, not here.

## Save an account sign-in

- [Connect your Google account](/help/connect-google/)
- [Connect a Microsoft account](/help/connect-microsoft/)

## Ask before each use

Turn on **Ask before using a stored login** in **Settings → Permissions**. You can also set how many hours an approval lasts.

## Change or remove one

Use **Edit** or **Remove** in the credential's row. Saved values cannot be shown again, so enter a new one to replace it.

## SSH

Agent_b lists the hosts in your SSH config and uses your key sign-in. It does not store SSH passwords.

## How they are protected

Secrets are encrypted for your Windows user. Other users of the PC cannot read them, but a program running as you could ask Windows to decrypt them. The Linux build cannot store credentials.
