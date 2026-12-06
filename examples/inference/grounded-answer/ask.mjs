import OpenAI from 'openai'

const INDEX = 'moss-inference-demo-faq'
const QUESTIONS = ['How long does delivery to Canada take?', 'Do you offer gift wrapping?']

const { MOSS_PROJECT_ID, MOSS_PROJECT_KEY } = process.env
if (!MOSS_PROJECT_ID || !MOSS_PROJECT_KEY) {
  console.error('Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY')
  process.exit(1)
}

const headers = { 'X-Moss-Indexes': INDEX }
if (process.argv.includes('--no-cache')) headers['X-Moss-Cache'] = 'off'

const client = new OpenAI({
  baseURL: 'https://inference.moss.dev/v1',
  apiKey: `${MOSS_PROJECT_ID}:${MOSS_PROJECT_KEY}`,
  defaultHeaders: headers,
})

for (const question of QUESTIONS) {
  try {
    const response = await client.responses.create({
      model: 'moss/fastlane-1',
      instructions:
        "You are the support agent for Acme. Answer only from the facts provided. If they do not contain the answer, say you don't have that information.",
      input: question,
    })
    console.log(`Q: ${question}\nA: ${response.output_text}\n`)
  } catch (error) {
    console.error(`Request failed: ${error.message}`)
    process.exit(1)
  }
}
