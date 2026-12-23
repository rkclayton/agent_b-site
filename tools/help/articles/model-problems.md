title: Fix model problems
desc: What to do when a model does not answer, refuses your key or runs out of room.
on: Windows, Linux
keys: error offline unreachable api key 401 429 quota rate limit slow context full cut off empty reply timeout
related: add-a-model, choose-a-model, app-will-not-start

Find the message you see. **Details** beside an error shows the server's own words.

## Nothing answered at that address

1. Check that the model's server is running.
2. Check the address and the port number.
3. If the server is on another computer, check that this one can reach it.
4. Select **Try again**, or **Test** in **Settings → Agents & models**.

## The model isn't answering

The server stopped or cannot be reached. Start it again, then send your message again. If another model is ready, the chat may offer to switch.

## The server asks for an API key, or refused the key

Paste the key again, without spaces at either end. In Setup, use the key field on the failed check. Later, use the **Key** field in **Settings → Agents & models**. If it still fails, make a new key with your provider.

## No model is loaded on that server

The server answered but offers no model, or not the one you named. Load a model there, then select **Try again**. **Detect** in Settings lists what the server offers.

## Quota or rate limit

Your provider refused the request because of a limit on your account. Check your usage or billing with the provider, or wait and try again.

## The model server was busy

Another chat is using it. Agent_b waits up to ten minutes and tries again. Let the other chat finish, or stop it.

## The reply was cut off

The model ran out of room for its answer. Ask it to continue, or ask for a shorter answer.

## This chat is too long for the model

Agent_b shortens older messages by itself, but this chat no longer fits. Start a new chat and paste in what matters. A model with a larger context helps with long work.

## Agent_b repeated the same step

It stopped because it was not getting anywhere. Say what is wrong, give it the missing detail, or try a stronger model.

## Replies are slow

A model on your own PC depends on its memory and graphics card. Try a smaller model, or lower **Thinking** in the bottom bar.
