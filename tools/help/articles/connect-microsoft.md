title: Connect a Microsoft account
desc: Sign in once so Agent_b can call Microsoft Graph and Azure for you.
on: Windows, Linux
keys: office 365 outlook entra azure graph tenant device code work account
related: keys-and-sign-ins, connectors, connect-google

Unlike Google, Microsoft needs no setup of your own to begin. What you can reach depends on your account and your organization.

## Sign in

!shot microsoft-form

1. Open **File → Settings → Keys and sign-ins** and select **Add a key or sign-in**.
2. For **Type**, choose **Sign in with an account (Microsoft, Google)**. **Provider** is already **Microsoft**.
3. Keep the suggested name and address, `https://graph.microsoft.com`.
4. Select **Sign in with browser** and finish in the browser.

The **Status** column should read **Signed in**. The built-in sign-in is confirmed for Microsoft Graph and Azure management. Exchange Online is not confirmed and may need its own sign-in.

## Sign in with a code instead

Select **Use a device code** in the sign-in's row. Open the link and enter the code shown.

## Use your organization's own app

If your administrator gives you a tenant, client ID and scopes, enter them under **Microsoft application details**. The app must be a public client that allows `http://localhost`. It does not use a client secret.

For help with that app registration, send your administrator to the [developer notes](https://github.com/rkclayton/agent_b/blob/main/docs/entra.md).

## If something goes wrong

- **A chat shows Credential needed.** Open the form from the card and sign in. The same request then continues.
- **Your organization blocks the sign-in.** Its policy decides what the app may do. Ask your administrator.
- **Wrong account.** Select **Switch account**.

**Sign out** clears the saved sign-in from this PC.
