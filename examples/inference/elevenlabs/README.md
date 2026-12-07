# Use Moss Inference in ElevenLabs Agents

[ElevenLabs Agents](https://elevenlabs.io/app/agents/agents) handles the speech and calls Moss Inference as a Custom LLM. You need an ElevenLabs account and your Moss project id and key ([setup](../README.md#prerequisites)). There is no server to host and no code to run.

## Set it up in the dashboard

1. In [Agents](https://elevenlabs.io/app/agents/agents), open your agent, or press **New agent > Blank Agent**, name it and press **Create Agent**.
2. On the **Agent** page, click the model under **LLM**. In the panel that opens, click the model again and pick **Custom LLM**.
3. Set:
   - **Server URL**: keep `Chat Completions` and enter `https://inference.moss.dev/v1`. ElevenLabs adds `/chat/completions`.
   - **Model ID**: `moss/fastlane-1`
   - **API Key**: under **Secret**, open the dropdown and press **Create new secret**. Name it `moss-inference`, paste `<project_id>:<project_key>` into **Value** and press **Add secret**. Check that the dropdown now shows `moss-inference`.
4. Press **Test Connection**. It should say "Connection successful".
5. Close the panel, then press **Publish** and **Publish** again to confirm.

The other LLM settings can stay at their defaults.

## Answer from your own data

Moss searches your index on every turn when the request has an `X-Moss-Indexes` header. For the demo index used here, run `uv run seed.py` in [grounded-answer](../grounded-answer) with the same Moss project.

1. Open the **LLM** panel again. Under **Request headers**, press **Add header**.
2. Keep the type `Value` and set:
   - **Header name**: `X-Moss-Indexes`
   - **Value**: `moss-inference-demo-faq`
3. Press **Add header**, close the panel and publish again.

In the **Preview** panel on the right, type this question, or press the phone button and ask it aloud:

```text
You:   How long does delivery to Canada take?
Agent: Standard delivery to Canada takes 5-7 business days.
```

Without the header, the agent says it doesn't have enough information and asks which store you mean.

If a chat ends with "custom_llm generation failed", open it in [Conversations](https://elevenlabs.io/app/agents/history) and check the model id, the secret and the index name.
