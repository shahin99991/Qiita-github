// 2つの decision model の比較と、上限・タイムアウトのエラーを確かめる
// 使い方: node limits.mjs issue-ambig.txt
import { CopilotClient, decisionErrorKind } from "@github/copilot-sdk";
import { readFileSync } from "node:fs";

const text = readFileSync(process.argv[2], "utf8");
const client = new CopilotClient();
await client.start();

const questions = [
  { kind: "boolean", name: "needsEscalation", instructions: "Does this issue need urgent escalation to the on-call engineer?" },
  {
    kind: "choice",
    name: "category",
    instructions: "Which category fits this issue best?",
    options: [
      { value: "bug", description: "Something is broken" },
      { value: "feature", description: "A request for new functionality" },
      { value: "needs-info", description: "Not enough information to tell" },
    ],
  },
];

try {
  for (const model of ["gpt-6-luna-decisions", "microsoft-decision-1-1"]) {
    const r = await client.decisions.ask({ model, context: { kind: "text", text }, questions });
    const [esc, cat] = r.answers;
    const probs = cat.probabilities.map((x) => `${x.value}:${x.probability}`).join(" ");
    console.log(`${model} ${r.latencyMs}ms needsEscalation=${esc.probability} category=${cat.value} [${probs}] confidence=${cat.confidence}`);
  }

  // 33問 → maxQuestions 超過
  const many = Array.from({ length: 33 }, (_, i) => ({ kind: "boolean", name: `q${i}`, instructions: `Is this a bug? #${i}` }));
  try {
    await client.decisions.ask({ context: { kind: "text", text }, questions: many });
  } catch (e) {
    console.log("33問 ->", decisionErrorKind(e), JSON.stringify(e.data?.violations));
  }

  // 下限の 250ms だとタイムアウトしうる
  try {
    await client.decisions.ask({ context: { kind: "text", text }, questions, timeoutMs: 250 });
    console.log("timeoutMs=250 -> ok");
  } catch (e) {
    console.log("timeoutMs=250 ->", decisionErrorKind(e));
  }
} finally {
  await client.stop();
}
