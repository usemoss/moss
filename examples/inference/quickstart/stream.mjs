import OpenAI from 'openai'

const { MOSS_PROJECT_ID, MOSS_PROJECT_KEY } = process.env
if (!MOSS_PROJECT_ID || !MOSS_PROJECT_KEY) {
  console.error('Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY')
  process.exit(1)
}

const client = new OpenAI({
  baseURL: 'https://inference.moss.dev/v1',
  apiKey: `${MOSS_PROJECT_ID}:${MOSS_PROJECT_KEY}`,
})

try {
  const stream = await client.responses.create({
    model: 'moss/fastlane-1',
    instructions: 'You are the support agent for Acme.',
    input: 'Write a one-sentence greeting for a customer.',
    stream: true,
  })
  for await (const event of stream) {
    if (event.type === 'response.output_text.delta') process.stdout.write(event.delta)
    if (event.type === 'response.failed') throw new Error(event.response.error?.message)
  }
  console.log()
} catch (error) {
  console.error(`Request failed: ${error.message}`)
  process.exit(1)
}
