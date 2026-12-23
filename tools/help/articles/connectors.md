title: Add a connector
desc: Give a service a name, an address and limits so Agent_b can call it reliably.
on: Windows, Linux
keys: mcp server http api service integration tools allowed methods gmail read only
related: keys-and-sign-ins, connect-google, permissions

A connector names a service Agent_b can use. It can also limit what Agent_b may do there. You do not need one for every service. If you saved a key or sign-in for an address, Agent_b can call that address directly.

## Ask Agent_b to add it

1. Save the key or sign-in first, if the service needs one. See [Save keys and sign-ins](/help/keys-and-sign-ins/).
2. In a chat, describe the service and give its address.
3. Check the card. It shows what will be saved.
4. Approve it.

## Add it yourself

!shot connectors

1. Open **File → Settings → Keys and sign-ins** and find **Connectors**.
2. Select **Add** and enter a **Name**.
3. For **Kind**, choose **Connector (MCP)** for an MCP server or **Web API**.
4. Enter the **Address** and choose what it **Signs in with**, or **None**.
5. For a web API, list the allowed **HTTP methods** under **Advanced**, separated by commas.
6. Select **Save**.

The address of the saved key or sign-in must match the connector's address exactly.

## Example: Gmail that can only read

After you [connect Google](/help/connect-google/), add a connector with these values.

| Field | Value |
| --- | --- |
| Name | `gmail` |
| Kind | Web API |
| Address | `https://gmail.googleapis.com` |
| Signs in with | The Google sign-in you saved |
| HTTP methods | `GET` |
| Extra request headers | `X-Confirmation` |

With only `GET` allowed, this connector cannot send, change or delete mail. The included **ledger** skill uses it to find purchases and bills.

## If a call is refused

- **Refused by the allowed methods rule.** The connector does not list that method. Add it only if you want to allow it.
- **The key or sign-in was not attached.** The request went to a different address than the one saved.
