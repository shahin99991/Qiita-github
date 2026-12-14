// score の levels に description を付けないと、どうなるか（スクリーンショット用）
// 使い方: node invalid-level.mjs issue-urgent.txt
import { CopilotClient } from "@github/copilot-sdk";
import { readFileSync } from "node:fs";

const text = readFileSync(process.argv[2], "utf8");
const client = new CopilotClient();
await client.start();

try {
  await client.decisions.ask({
    context: { kind: "text", text },
    questions: [
      {
        kind: "score",
        name: "severity",
        instructions: "How severe is the impact on users?",
        levels: [{ label: "low" }, { label: "medium" }, { label: "high" }], // description がない
      },
    ],
  });
} catch (e) {
  console.error(e.message);
  console.error(JSON.stringify(e.data));
} finally {
  await client.stop();
}
