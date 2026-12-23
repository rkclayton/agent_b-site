title: Choose a model in Setup
desc: Install a model on your PC or connect to a server, then let Setup check it.
on: Windows, Linux
keys: setup wizard local llm llama.cpp ollama openai compatible api key endpoint context size
related: add-a-model, model-problems, first-chat

A model is the part that reads your messages and writes the answers. Agent_b works with a model on your own computer or one on a server.

!shot setup

## Install a model on this PC

Windows only. Setup suggests a model based on your computer's memory.

1. Under **Install on this computer**, select **Install**.
2. Wait for the download. You can cancel it.
3. If a Microsoft component is missing, select **Install it**. Windows asks for permission.

Prompts then go to the model on your PC. Read [Local AI](/local/) for what still uses the network.

## Use a model you already have

If Setup finds models on your PC, it shows **Use an installed model**. Pick one and select **Use**.

## Connect to a server

Use this for a provider's API or a model on another computer. The server must be OpenAI-compatible.

1. Paste its address under **Connect to a server**. An address without `http://` is fine.
2. If you have a key or a model name, open **More options** and enter them.
3. Select **Connect**.

The server receives your prompts and whatever the chat adds to them, such as attachments.

On Linux, install the model on the Linux computer yourself, then connect to its server here.

## Let Setup check it

Setup checks the **Server**, **Model**, **Context size** and a **Test message**. If the server offers several models, pick one from the list. Context size is how much the model can read at once. Keep the suggested number if you are unsure.

Select **Next**, then **Finish**. The last page also has the switch for [anonymous diagnostics](/help/privacy-and-diagnostics/).

## Skip it for now

Close Setup with the ×. You can add a model later in **Settings → Agents & models → Add model**.

If a check fails, see [Fix model problems](/help/model-problems/).
