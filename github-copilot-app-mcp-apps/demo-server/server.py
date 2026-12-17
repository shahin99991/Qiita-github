"""Copilot app で MCP Apps を試すための最小サーバー（週ごとのコミット数チャート）。"""

import random

from fastmcp import FastMCP
from fastmcp.apps import AppConfig, ResourceCSP
from fastmcp.tools import ToolResult

VIEW_URI = "ui://commit-chart/view.html"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

mcp = FastMCP("Commit Chart")


@mcp.tool(
    app=AppConfig(resource_uri=VIEW_URI),
    annotations={"readOnlyHint": True},
)
def weekly_commits(seed: int | None = None) -> ToolResult:
    """Show the number of commits per weekday as an interactive bar chart.

    The numbers are dummy data. Pass a different seed to get a different week.
    """
    rng = random.Random(seed)
    counts = [rng.randint(0, 12) for _ in DAYS]
    days = [{"day": d, "commits": c} for d, c in zip(DAYS, counts)]
    busiest = max(days, key=lambda x: x["commits"])
    summary = (
        f"Total {sum(counts)} commits this week (dummy data). "
        f"Busiest day: {busiest['day']} ({busiest['commits']})."
    )
    return ToolResult(content=summary, structured_content={"days": days})


@mcp.resource(
    VIEW_URI,
    app=AppConfig(csp=ResourceCSP(resource_domains=["https://unpkg.com"])),
)
def commit_chart_view() -> str:
    """Interactive bar chart for weekly_commits."""
    return VIEW_HTML


VIEW_HTML = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<style>
  body { font-family: system-ui, sans-serif; margin: 12px; }
  svg { width: 100%; max-width: 480px; height: auto; }
  rect.bar { fill: #6e5ce6; cursor: pointer; }
  rect.bar:hover { fill: #8f82f0; }
  text { fill: currentColor; font-size: 12px; }
  button { margin-right: 8px; padding: 6px 10px; }
  #status { margin-top: 8px; min-height: 1.4em; }
</style>
</head>
<body>
  <svg id="chart" viewBox="0 0 420 220" role="img" aria-label="Commits per weekday"></svg>
  <div>
    <button id="refresh">別の週を読み込む</button>
    <button id="ask">この週を Copilot に分析してもらう</button>
  </div>
  <div id="status"></div>

<script type="module">
  import { App } from "https://unpkg.com/@modelcontextprotocol/ext-apps@2.0.4/app-with-deps";

  const app = new App({ name: "Commit Chart", version: "1.0.0" });
  const status = document.getElementById("status");
  let days = [];

  const SVG_NS = "http://www.w3.org/2000/svg";
  function el(name, attrs, text) {
    const node = document.createElementNS(SVG_NS, name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
    if (text !== undefined) node.textContent = text;
    return node;
  }

  // サーバーから届いた値は、innerHTML ではなく textContent / setAttribute で入れる
  function render() {
    const max = Math.max(1, ...days.map((d) => d.commits));
    const svg = document.getElementById("chart");
    svg.replaceChildren();
    days.forEach((d, i) => {
      const h = (d.commits / max) * 160;
      const x = 20 + i * 56;
      const bar = el("rect", { class: "bar", x, y: 180 - h, width: 40, height: h, rx: 4 });
      bar.addEventListener("click", () => {
        status.textContent = `${d.day}: ${d.commits} commits`;
      });
      svg.append(
        bar,
        el("text", { x: x + 20, y: 172 - h, "text-anchor": "middle" }, String(d.commits)),
        el("text", { x: x + 20, y: 200, "text-anchor": "middle" }, d.day),
      );
    });
  }

  app.addEventListener("toolresult", ({ structuredContent }) => {
    days = structuredContent?.days ?? [];
    render();
  });

  document.getElementById("refresh").addEventListener("click", async () => {
    const result = await app.callServerTool({
      name: "weekly_commits",
      arguments: { seed: Math.floor(Math.random() * 1000) },
    });
    days = result.structuredContent?.days ?? days;
    render();
    status.textContent = "サーバーから新しいデータを取得しました";
  });

  document.getElementById("ask").addEventListener("click", async () => {
    const text = days.map((d) => `${d.day}:${d.commits}`).join(", ");
    const res = await app.sendMessage({
      role: "user",
      content: [{ type: "text", text: `この週のコミット数（${text}）から、傾向を一言で教えて` }],
    });
    status.textContent = res.isError ? "ホストに拒否されました" : "Copilot に送りました";
  });

  await app.connect();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    mcp.run(show_banner=False)
