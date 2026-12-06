import { createOpenAICompatible } from '@ai-sdk/openai-compatible'
import { isStepCount, streamText, tool } from 'ai'
import { z } from 'zod'

const { MOSS_PROJECT_ID, MOSS_PROJECT_KEY } = process.env
if (!MOSS_PROJECT_ID || !MOSS_PROJECT_KEY) {
  console.error('Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY')
  process.exit(1)
}

const moss = createOpenAICompatible({
  name: 'moss',
  baseURL: 'https://inference.moss.dev/v1',
  apiKey: `${MOSS_PROJECT_ID}:${MOSS_PROJECT_KEY}`,
  headers: { 'X-Moss-Indexes': 'moss-inference-demo-faq' },
})

const lookupOrder = tool({
  description: 'Look up the status of an Acme order by its id.',
  inputSchema: z.object({ order_id: z.string() }),
  execute: async ({ order_id }) => ({ order_id, status: 'shipped', carrier: 'UPS', eta: '2026-01-15' }),
})

async function ask(question) {
  console.log(`Q: ${question}`)
  const result = streamText({
    model: moss('moss/fastlane-1'),
    instructions:
      "You are the support agent for Acme. Answer only from the facts provided or from tool results. If they do not contain the answer, say you don't have that information.",
    prompt: question,
    tools: { lookup_order: lookupOrder },
    stopWhen: isStepCount(3),
    onError: () => {},
  })
  let answering = false
  for await (const part of result.fullStream) {
    if (part.type === 'text-delta') {
      if (!answering) process.stdout.write('A: ')
      answering = true
      process.stdout.write(part.text)
    } else if (part.type === 'tool-call') {
      console.log(`[tool call] ${part.toolName}(${JSON.stringify(part.input)})`)
    } else if (part.type === 'tool-result') {
      console.log(`[tool result] ${JSON.stringify(part.output)}`)
    } else if (part.type === 'error') {
      throw part.error
    }
  }
  console.log('\n')
}

try {
  await ask('How long does delivery to Canada take?')
  await ask('Where is my order A1001?')
} catch (error) {
  console.error(`Request failed: ${error.message}`)
  process.exit(1)
}
