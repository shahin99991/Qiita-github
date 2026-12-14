// 同じ質問を、言い回し・まとめ方・モデルを変えて投げ比べる
// 使い方: node wording-batch.mjs issue-ambig.txt
import { CopilotClient } from "@github/copilot-sdk";
import { readFileSync } from "node:fs";

const text = readFileSync(process.argv[2], "utf8");
const client = new CopilotClient();
await client.start();

const bool = (name, instructions) => ({ kind: "boolean", name, instructions });
const esc = bool("esc", "Does this issue need urgent escalation to the on-call engineer?");
const auth = bool("auth", "Is this issue related to authentication or login?");
const category = {
  kind: "choice",
  name: "category",
  instructions: "Which category fits this issue best?",
  options: [
    { value: "bug", description: "Something is broken" },
    { value: "feature", description: "A request for new functionality" },
    { value: "needs-info", description: "Not enough information to tell" },
  ],
};

const MODELS = ["gpt-6-luna-decisions", "microsoft-decision-1-1"];
const p = (answers, name) => Number(answers.find((a) => a.name === name).probability.toFixed(3));

try {
  console.log("--- 同じ入力・同じ質問を5回");
  for (const model of MODELS) {
    const runs = [];
    for (let i = 0; i < 5; i++) {
      const r = await client.decisions.ask({ model, context: { kind: "text", text }, questions: [esc] });
      runs.push(`${p(r.answers, "esc")} (${r.latencyMs}ms)`);
    }
    console.log(model.padEnd(24), runs.join("  "));
  }

  console.log("--- 言い回しだけ変える（microsoft-decision-1-1、1問だけ）");
  for (const instructions of [
    "Does this issue need urgent escalation?",
    "Is this issue urgent?",
    "Should an on-call engineer be paged for this issue right now?",
  ]) {
    const r = await client.decisions.ask({
      model: "microsoft-decision-1-1",
      context: { kind: "text", text },
      questions: [bool("q", instructions)],
    });
    console.log(String(p(r.answers, "q")).padEnd(7), instructions);
  }

  console.log("--- 同じ esc を、1問だけ／他の質問と一緒に");
  for (const model of MODELS) {
    for (const [label, questions] of [
      ["esc だけ", [esc]],
      ["esc + category", [esc, category]],
      ["esc + auth + category", [esc, auth, category]],
    ]) {
      const r = await client.decisions.ask({ model, context: { kind: "text", text }, questions });
      console.log(model.padEnd(24), label.padEnd(22), p(r.answers, "esc"));
    }
  }
} finally {
  await client.stop();
}
