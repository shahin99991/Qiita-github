// 使い方: node triage.mjs issue.txt
import { CopilotClient, decisionErrorKind } from "@github/copilot-sdk";
import { readFileSync } from "node:fs";

const issue = readFileSync(process.argv[2], "utf8");
const client = new CopilotClient();
await client.start();

try {
  // 使える decision model と、その上限を実行時に取る（ID を決め打ちしない）
  const models = await client.decisions.listModels();
  console.log(models.map((m) => `${m.id} maxQuestions=${m.limits.maxQuestions}`));

  const res = await client.decisions.ask({
    context: { kind: "text", text: issue },
    questions: [
      {
        kind: "boolean",
        name: "needsEscalation",
        instructions: "Does this issue need urgent escalation to the on-call engineer?",
      },
      {
        kind: "boolean",
        name: "touchesAuth",
        instructions: "Is this issue related to authentication or login?",
      },
      {
        kind: "choice",
        name: "category",
        instructions: "Which category fits this issue best?",
        options: [
          { value: "bug", description: "Something is broken" },
          { value: "feature", description: "A request for new functionality" },
          { value: "docs", description: "Documentation fix" },
        ],
      },
      {
        kind: "score",
        name: "severity",
        instructions: "How severe is the impact on users?",
        levels: [
          { label: "low", description: "Minor or cosmetic, no user impact" },
          { label: "medium", description: "Some users affected, workaround exists" },
          { label: "high", description: "Many users blocked, no workaround" },
        ],
      },
    ],
  });

  console.log(`model=${res.model} latency=${res.latencyMs}ms outputTokens=${res.usage?.outputTokens}`);

  for (const a of res.answers) {
    if (a.kind === "refused") {
      console.log(`${a.name}: refused`); // 「no」とは別物として扱う
    } else if (a.kind === "boolean") {
      console.log(`${a.name}: p(yes)=${a.probability}`);
    } else {
      const probs = a.probabilities.map((p) => `${p.value ?? p.label}:${p.probability}`).join(" ");
      console.log(`${a.name}: ${a.kind === "score" ? a.level : a.value} tied=${a.tied === true} [${probs}]`);
    }
  }
} catch (e) {
  // rateLimited / timeout / unavailable など。失敗しても既存の運用に落とす
  console.error("decision failed:", decisionErrorKind(e) ?? e);
  process.exitCode = 1;
} finally {
  await client.stop();
}
