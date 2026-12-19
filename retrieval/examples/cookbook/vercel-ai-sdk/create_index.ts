import 'dotenv/config';
import { MossClient } from '@moss-js/moss';
import { sampleDocs } from './seed_data.js';
import { requireEnv } from './utils.js';

async function seed() {
  const client = new MossClient(
    requireEnv('MOSS_PROJECT_ID'),
    requireEnv('MOSS_PROJECT_KEY'),
  );
  const indexName = requireEnv('MOSS_INDEX_NAME');

  const indexes = await client.listIndexes();
  if (indexes.some((index) => index.name === indexName)) {
    console.log(`Index "${indexName}" already exists, leaving it as is.`);
    return;
  }

  console.log(
    `Creating index "${indexName}" with ${sampleDocs.length} sample documents...`,
  );
  await client.createIndex(indexName, sampleDocs);
  console.log('Done! You can now run "npm start" to query this index.');
}

seed().catch((err) => {
  console.error(err);
  process.exit(1);
});
