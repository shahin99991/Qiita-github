import { readFileSync } from "node:fs";

const LIMIT = 50;
const { trajectory } = JSON.parse(
  readFileSync(process.env.EVALUATE_GRADER_INPUT, "utf-8"),
);

const header = /^\s*(?:feat|fix|docs|refactor|test|chore)(?:\([^)]*\))?!?: (.+?)\s*$/m;
const description = header.exec(trajectory.output ?? "")?.[1];
// Array.from で数えると、絵文字などのサロゲートペアも 1 文字になる
const length = description ? Array.from(description).length : 0;
const passed = length > 0 && length <= LIMIT;

process.stdout.write(
  JSON.stringify({
    name: "subject-within-50-chars",
    kind: "code",
    passed,
    score: passed ? 1 : 0,
    evidence: description
      ? `description は ${length} 文字（上限 ${LIMIT}）: ${description}`
      : "Conventional Commits の 1 行目が見つかりません",
  }),
);
