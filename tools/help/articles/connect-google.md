title: Connect your Google account
desc: Make your own Google sign-in, paste it into Agent_b, and use Gmail, Calendar or Drive from a chat.
on: Windows, Linux
keys: gmail calendar drive oauth client id client secret google cloud console scopes email test user desktop app
related: keys-and-sign-ins, connectors, permissions

Agent_b does not come with a Google sign-in of its own. You make one in Google's console and only you hold it. It takes some clicking, but you do it once and there is no code to write.

## What you need

- Agent_b v1.88 or later. See [how to update](/help/update-or-uninstall/).
- The Google account you want to connect.
- Two things you will copy along the way: a **Client ID** and a **Client secret**.

With a work or school account, your organization's administrator may have to allow access first.

## 1. Make a project

A project is Google's name for a folder that holds your settings.

1. Open [Google Cloud console](https://console.cloud.google.com/projectcreate) and sign in.
2. Type a **Project name**, such as `My Agent_b`.
3. Select **Create**, then make sure that project is the one selected at the top of the page.

## 2. Turn on the services you want

Open each service you want to use and select **Enable**.

- [Gmail](https://console.cloud.google.com/apis/enableflow;apiid=gmail.googleapis.com)
- [Google Calendar](https://console.cloud.google.com/apis/enableflow;apiid=calendar-json.googleapis.com)
- [Google Drive](https://console.cloud.google.com/apis/enableflow;apiid=drive.googleapis.com)

Check that your new project is still the selected one each time.

## 3. Describe your sign-in

1. Open [Google Auth platform](https://console.cloud.google.com/auth/overview) and select **Get started**.
2. Enter an **App name**, such as `My Agent_b`, choose your address as **User support email**, and select **Next**.
3. Under **Audience**, choose **External** and select **Next**.
4. Enter your email address as the contact and select **Next**.
5. Agree to Google's user data policy, then select **Continue** and **Create**.

"External" does not open your account to anyone. The next step lists who may sign in.

## 4. Add yourself as a test user

1. Open [Audience](https://console.cloud.google.com/auth/audience).
2. Leave the publishing status on **Testing**.
3. Under **Test users**, select **Add users**, enter the Google address you want to connect, and select **Save**.

## 5. Make the Client ID and secret

1. Open [Clients](https://console.cloud.google.com/auth/clients) and select **Create client**.
2. For **Application type**, choose **Desktop app**.
3. Give it any name and select **Create**.
4. Copy the **Client ID** and the **Client secret** before you close the window.

> Google shows the full secret only once. If you lose it, make a new client and use that one.

Treat the secret like a password. Paste it into Agent_b's Settings only, never into a chat.

## 6. Add it to Agent_b

!shot google-form

1. In Agent_b, open **File → Settings → Keys and sign-ins** and select **Add a key or sign-in**.
2. For **Type**, choose **Sign in with an account (Microsoft, Google)**. For **Provider**, choose **Google**.
3. Enter a **Name** you will recognize, such as `google`.
4. Paste the **Client ID** and **Client secret**.
5. For **Gmail**, **Calendar** and **Drive**, choose **Read only**, **Full** or **Off**. **Full** also lets Agent_b change things. Pick only services you turned on in step 2.
6. Select **Sign in with browser**.

One sign-in can cover all three services. Leave **Scopes** under **Advanced** empty unless you need another Google service.

## 7. Sign in

!shot google-signed-in

1. Choose the account you added as a test user.
2. Google may warn that the app is unverified. That is expected, because you made it. Check that it shows the app name you typed, then continue.
3. Allow the permissions you asked for.
4. When the page says you can close it, return to Agent_b. The **Status** column should read **Signed in**.

## Check that it works

Start a chat and ask for something small:

> Use my Google sign-in to list the next three events on my calendar.

Agent_b attaches the sign-in to the request. The model never sees your password, secret or access token.

## If something goes wrong

### It worked last week and now says Sign-in needed

Google ends a sign-in after seven days while your project is in **Testing**. Select **Sign in with browser** again. Your saved Client ID and secret stay in place.

### Google says you do not have access

Open [Audience](https://console.cloud.google.com/auth/audience) and check that the exact address you are signing in with is under **Test users**.

### The browser finished but Agent_b still says Sign-in needed

Read the message under the list in **Keys and sign-ins**, then select **Sign in with browser** again.

### A request is refused after you signed in

Check that you enabled that service in step 2, in the same project as your client. Then select **Edit** and check that the service is not **Off**. A request that changes something needs **Full**.

## Disconnect

In **Settings → Keys and sign-ins**, **Sign out** asks Google to cancel the sign-in and clears it from this PC. **Switch account** replaces it with another account. **Remove** deletes the saved sign-in.
