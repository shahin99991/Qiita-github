// 使える decision model と、その上限を表示する
// 使い方: node list-models.mjs
import { CopilotClient } from "@github/copilot-sdk";

const client = new CopilotClient();
await client.start();

try {
  console.log(JSON.stringify(await client.decisions.listModels(), null, 2));
} finally {
  await client.stop();
}
