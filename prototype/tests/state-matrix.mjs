import { readFileSync } from "node:fs";
const source = readFileSync(new URL("../app.js", import.meta.url), "utf8");
const shell = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const highRisk = ["awaiting", "reviews", "artifacts", "growth", "records"];
for (const route of highRisk) {
  if (!source.includes(`else if (page === "${route}")`)) throw new Error(`missing route ${route}`);
}
if (!source.includes("location.search.includes(\"state=unknown\") || state.unknown")) throw new Error("unknown must override page render");
if (!source.includes("data-testid=\"snapshot-banner\"")) throw new Error("snapshot banner missing");
if (!source.includes("显示的是 ${timeText} 的快照")) throw new Error("snapshot time missing");
if (!source.includes("重新连接（模拟）")) throw new Error("reconnect missing");
if (!shell.includes('id="main" tabindex="-1"')) throw new Error("main tabindex missing");
if (!source.includes("这会超出本期范围，需另行排期")) throw new Error("out of scope message missing");
if (!source.includes("awaitingCount: 3")) throw new Error("out of scope must not reduce count");
if (!source.includes("const acceptance = canAccept(artifact, reviews)")) throw new Error("acceptance must derive from review data");
for (const condition of ["artifactVersion === targetArtifact.version", "artifactHash === targetArtifact.hash", "hashReviews.length < 2", "reviewer === targetArtifact.author", "!targetArtifact.evidenceRecordId"]) {
  if (!source.includes(condition)) throw new Error(`acceptance condition missing: ${condition}`);
}
console.log("PASS state matrix invariants");
