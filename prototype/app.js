const pages = [
  { path: "projects", label: "项目", priority: "P0" },
  { path: "chat", label: "对话", priority: "P0" },
  { path: "awaiting", label: "等待拍板", priority: "P0" },
  { path: "overview", label: "概览", priority: "P0" },
  { path: "growth", label: "成长树", priority: "P0" },
  { path: "artifacts", label: "产物", priority: "P1" },
  { path: "records", label: "记录", priority: "P0" },
  { path: "setup", label: "配置", priority: "P1" },
  { path: "team", label: "团队", priority: "P1" },
  { path: "reviews", label: "评审", priority: "P0" }
];
const projectId = "demo-project";
const now = new Date();
const snapshotTime = new Date(now.getTime() - 3 * 60000);
const timeText = snapshotTime.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });

const state = {
  route: "#/projects",
  projectTitle: "周期性报告助手（mock 数据）",
  sent: false,
  awaitingCount: 3,
  candidate: "accepted",
  accepted: false,
  outOfScopeAnswered: false,
  rejected: false,
  unknown: false
};

const reviews = [
  { id: "review-1", reviewer: "质量评审员", artifactVersion: "v1", artifactHash: "sha256:mock", evidenceRecordId: "rec-2" },
  { id: "review-2", reviewer: "交付评审员", artifactVersion: "v1", artifactHash: "sha256:mock", evidenceRecordId: "rec-2" }
];
const artifact = {
  id: "art-1",
  version: "v1",
  hash: "sha256:mock",
  author: "报告 Agent",
  evidenceRecordId: "rec-2"
};

const main = document.querySelector("#main");
const navList = document.querySelector("#nav-list");
const menuButton = document.querySelector("#menu-button");
const siteNav = document.querySelector("#site-nav");

function url(path) { return `#/p/${projectId}/${path}`; }
function isolationNotice() { return `<p class="isolation-notice">当前只显示本项目数据；本项目使用本机逻辑隔离（非安全沙箱）。</p>`; }
function badge(text, kind) { return `<span class="badge ${kind}">${text}</span>`; }
function detailState(kind, title, description, extra = "") {
  return `<section class="state-surface ${kind}-state" data-state="${kind}"><h2>${title}</h2><p>${description}</p>${extra}</section>`;
}
function unknownState(reconnectId = "reconnect") {
  return `<div class="snapshot-banner" data-testid="snapshot-banner">实时更新已断开，显示的是 ${timeText} 的快照。</div>${detailState("unknown", "状态未知，需要重新连接", "观测缺失时不把旧数据显示为当前状态。请重新连接原型演示数据源。", `<button id="${reconnectId}" class="btn btn-outline" type="button">重新连接（模拟）</button>`)}`;
}

function projectsPage() {
  return `${isolationNotice()}<section aria-labelledby="projects-title"><div class="page-header"><div><h1 id="projects-title">项目</h1><p class="page-sub">选择一个项目开始工作。</p></div></div><div class="card-grid"><article class="project-card"><h2>${state.projectTitle}</h2><ul class="meta-list"><li>健康度：进行中</li><li>更新时间：${now.toLocaleString("zh-CN")}</li><li>数据：mock 数据</li></ul><a class="btn btn-primary" href="${url("overview")}">进入项目</a></article></div></section>`;
}
function chatPage() {
  const messages = state.sent ? `<div class="message system">任务已由 mock 流程接收，正在进入运行阶段。</div>` : detailState("empty", "还没有任务", "发送第一个任务后，这里会显示对话和候选结论。", `<a class="btn btn-outline" href="${url("awaiting")}">查看待办</a>`);
  return `${isolationNotice()}<section aria-labelledby="chat-title"><div class="page-header"><nav class="breadcrumbs" aria-label="面包屑"><ol><li><a href="#/projects">项目</a></li><li aria-current="page">对话</li></ol></nav><h1 id="chat-title">对话下发</h1></div><div class="panel chat-panel"><h2>唯一任务入口</h2><div class="messages" aria-label="对话记录">${messages}</div><form id="chat-form" class="chat-form"><label for="task-input">任务描述</label><textarea id="task-input" required>整理本周项目进展并给出一份可评审报告。</textarea><button class="btn btn-primary" type="submit">下发任务</button></form>${state.candidate === "pending" ? `<article class="candidate-card" data-testid="candidate"><h3>主动候选（mock 数据）</h3><p>建议先建立报告骨架，再补充指标。</p><p>证据：时间 / 输入 / 产出 三层记录见记录页。</p><div class="candidate-actions"><button id="accept-candidate" class="btn btn-primary">采纳候选</button><button id="reject-candidate" class="btn btn-danger">驳回候选</button></div></article>` : state.candidate === "accepted" ? `<article class="candidate-card">候选已采纳</article>` : ""}${state.candidate === "rejected" ? `<article class="candidate-card">候选已驳回</article>` : ""}</div></section>`;
}
function awaitingPage() {
  const scopeText = state.outOfScopeAnswered ? `<p id="scope-result" class="out-of-scope">这会超出本期范围，需另行排期。</p>` : "";
  return `${isolationNotice()}<section aria-labelledby="awaiting-title"><div class="page-header"><h1 id="awaiting-title">等待拍板</h1><p class="page-sub">当前待办 ${state.awaitingCount} 项。</p></div><div class="panel"><article class="candidate-card"><h2>选择报告发布方式</h2><p>问什么：是否立即发布。为什么问：影响验收。</p><label><input type="checkbox" id="scope-answer">要求 OS / 容器沙箱（超出本期范围）</label>${scopeText}</article><div class="action-row"><a class="btn btn-primary" href="${url("overview")}">继续查看运行</a><a class="btn btn-outline" href="${url("growth")}">查看成长树</a></div></div></section>`;
}
function overviewPage() {
  return `${isolationNotice()}<section aria-labelledby="overview-title"><div class="page-header"><h1 id="overview-title">进展概览</h1><a class="btn btn-outline" href="${url("records/rec-1")}">查看记录</a></div><div class="overview-grid"><section class="panel"><h2>阶段带</h2><ol class="timeline"><li><a href="${url("records/rec-1")}">记录 rec-1：任务接收</a> ${badge("完成", "success")}</li><li><a href="${url("records/rec-2")}">记录 rec-2：评审与验收</a> ${state.accepted ? badge("已验收", "success") : badge("等待拍板", "warning")}</li></ol></section><section class="panel"><h2>概览卡</h2><dl><dt>结论</dt><dd>候选报告已形成，等待验收。</dd><dt>风险</dt><dd>范围外沙箱要求未排期。</dd></dl><a class="btn btn-primary" href="${url("reviews")}">进入评审</a></section></div></section>`;
}
function growthPage() {
  return `${isolationNotice()}<section aria-labelledby="growth-title"><div class="page-header"><h1 id="growth-title">成长树</h1><p class="page-sub">节点来自实际进度事件。</p></div><div class="panel"><ul class="tree-root" role="tree" aria-label="成长树"><li role="treeitem" aria-expanded="true"><div class="tree-row">${badge("种子", "info")} <a href="${url("records/rec-1")}">项目启动</a></div><ul class="growth-tree"><li role="treeitem"><div class="tree-row">${badge("发芽", "success")} <a href="${url("records/rec-2")}">报告生成</a></div></li></ul></li></ul></div></section>`;
}
function artifactsPage() {
  return `${isolationNotice()}<section aria-labelledby="artifacts-title"><div class="page-header"><h1 id="artifacts-title">产物</h1></div><div class="card-grid"><article class="project-card"><h2>项目进展报告</h2><p>类型：Markdown。来源：rec-2。</p><a class="btn btn-primary" href="${url("artifacts/art-1")}">查看详情</a></article></div></section>`;
}
function artifactDetailPage() {
  return `${isolationNotice()}<section><div class="page-header"><nav class="breadcrumbs" aria-label="面包屑"><ol><li><a href="${url("artifacts")}">产物</a></li><li aria-current="page">详情</li></ol></nav></div><h1>产物详情</h1><div class="panel"><h2>报告正文（mock 数据）</h2><p>本周完成任务下发与评审流程演示。</p><a class="btn btn-outline" href="${url("records/rec-2")}">查看依据</a></div></section>`;
}
function recordsPage() {
  return `${isolationNotice()}<section aria-labelledby="records-title"><div class="page-header"><h1 id="records-title">原始记录</h1></div><div class="panel"><table class="record-table"><caption>只读事件与证据列表</caption><thead><tr><th>时间</th><th>摘要</th><th>操作</th></tr></thead><tbody><tr><td><time>${now.toLocaleString("zh-CN")}</time></td><td>任务接收</td><td><a href="${url("records/rec-1")}">查看详情</a></td></tr><tr><td><time>${now.toLocaleString("zh-CN")}</time></td><td>评审与验收</td><td><a href="${url("records/rec-2")}">查看详情</a></td></tr></tbody></table></div></section>`;
}
function recordDetailPage(id) {
  return `${isolationNotice()}<section><div class="page-header"><nav class="breadcrumbs" aria-label="面包屑"><ol><li><a href="${url("records")}">记录</a></li><li aria-current="page">详情</li></ol></nav></div><h1>记录 ${id}</h1><div class="panel"><h2>七问摘要</h2><dl><dt>干了什么</dt><dd>接收任务并生成报告。</dd><dt>进度</dt><dd>${state.accepted ? "已验收" : "等待拍板"}</dd></dl><h2>证据</h2><h3>时间</h3><p>${now.toLocaleString("zh-CN")}</p><h3>输入</h3><p>整理本周项目进展。</p><h3>产出</h3><p><a href="${url("artifacts/art-1")}">项目进展报告</a></p></div></section>`;
}
function setupPage() {
  return `${isolationNotice()}<section aria-labelledby="setup-title"><div class="page-header"><h1 id="setup-title">项目配置</h1></div><form id="setup-form" class="form-grid panel"><label for="isolation">隔离方式</label><select id="isolation"><option>本机逻辑隔离（非安全沙箱）</option><option>未启用的容器沙箱</option></select><p class="technical-detail">技术详情：当前选项对应 L0；OS/容器沙箱未启用。</p><button class="btn btn-primary">保存配置</button></form><p id="setup-result" role="status">配置保存成功（mock 数据）。</p><p class="isolation-note">主叙事：本项目使用本机逻辑隔离（非安全沙箱）。</p></section>`;
}
function teamPage() {
  return `${isolationNotice()}<section aria-labelledby="team-title"><div class="page-header"><h1 id="team-title">任务与团队</h1></div><div class="card-grid"><article class="node-card"><h2>报告整理</h2><p>派给：报告 Agent。状态：进行中。</p><a class="btn btn-outline" href="${url("records/rec-1")}">查看记录</a></article></div></section>`;
}
function reviewsPage() {
  const acceptance = canAccept(artifact, reviews);
  return `${isolationNotice()}<section aria-labelledby="reviews-title"><div class="page-header"><h1 id="reviews-title">交叉评审</h1></div><div class="panel"><h2>评审流水线</h2><ol>${reviews.map(review => `<li>${review.id} · 评审人 ${review.reviewer} · 锁定 ${review.artifactVersion} / ${review.artifactHash}</li>`).join("")}</ol><p>验收条件：${acceptance.reasons.join("；")}。</p><div class="action-row"><button id="sim-accept" class="btn btn-primary" ${state.accepted || !acceptance.ok ? "disabled" : ""}>模拟验收</button><button id="cancel-reject" class="btn btn-outline">取消驳回</button></div><p id="review-status" role="status">${state.accepted ? "验收完成（模拟）" : acceptance.ok ? "等待评审确认" : "暂不可验收"}</p></div></section>`;
}

function canAccept(targetArtifact, targetReviews) {
  const reasons = [];
  const independentReviews = [...new Map(targetReviews.map(review => [review.id, review])).values()];
  const versionReviews = independentReviews.filter(review => review.artifactVersion === targetArtifact.version);
  const hashReviews = versionReviews.filter(review => review.artifactHash === targetArtifact.hash);
  if (versionReviews.length !== independentReviews.length) reasons.push("存在评审版本与产物版本不一致");
  if (hashReviews.length !== independentReviews.length) reasons.push("存在评审内容哈希与产物哈希不一致");
  if (hashReviews.length < 2) reasons.push("缺少至少 2 条独立评审");
  if (hashReviews.some(review => review.reviewer === targetArtifact.author)) reasons.push("存在作者与评审人相同");
  if (!targetArtifact.evidenceRecordId) reasons.push("缺少 evidenceRecordId");
  return { ok: reasons.length === 0, reasons: reasons.length ? reasons : ["版本、哈希、独立评审、作者隔离与证据记录均满足"] };
}

function renderHighRiskUnknown(path, title) {
  return `<section aria-labelledby="unknown-title"><div class="page-header"><h1 id="unknown-title">${title}</h1></div>${unknownState(path)}</section>`;
}
function render() {
  const parts = state.route.replace(/^#/, "").split("/").filter(Boolean);
  let html = "";
  let title = "";
  if (!parts.length || parts[0] !== "p") { html = projectsPage(); title = "项目"; }
  else {
    const page = (parts.length === 2 ? "overview" : parts[2]) || "overview";
    if (page === "chat") { html = chatPage(); title = "对话下发"; }
    else if (page === "awaiting") { html = awaitingPage(); title = "等待拍板"; }
    else if (page === "overview") { html = overviewPage(); title = "进展概览"; }
    else if (page === "growth") { html = growthPage(); title = "成长树"; }
    else if (page === "artifacts") { html = parts[3] ? artifactDetailPage() : artifactsPage(); title = "产物"; }
    else if (page === "records") { html = parts[3] ? recordDetailPage(parts[3]) : recordsPage(); title = "原始记录"; }
    else if (page === "setup") { html = setupPage(); title = "配置"; }
    else if (page === "team") { html = teamPage(); title = "团队"; }
    else if (page === "reviews") { html = reviewsPage(); title = "评审"; }
    else { html = detailState("error", "页面未找到", "URL 未命中，请返回项目列表。", `<a class="btn btn-outline" href="#/projects">返回项目</a>`); title = "页面未找到"; }
  }
  if (location.search.includes("state=unknown") || state.unknown) html = renderHighRiskUnknown(parts[2] || "projects", title);
  main.innerHTML = html;
  const navUrl = parts.length ? url(parts[2] || "overview") : "#/projects";
  navList.innerHTML = pages.map(page => `<li><a href="${page.path === "projects" ? "#/projects" : url(page.path)}" ${location.hash === navUrl ? 'aria-current="page"' : ""}>${page.label}</a></li>`).join("");
  bind();
}

function bind() {
  document.querySelectorAll("a[href^='#/']").forEach(link => link.addEventListener("click", event => {
    event.preventDefault();
    state.route = link.getAttribute("href");
    if (location.hash !== state.route) location.hash = state.route;
    render();
    main.focus();
  }));
  const chatForm = document.querySelector("#chat-form");
  chatForm?.addEventListener("submit", event => {
    event.preventDefault();
    state.sent = true; state.candidate = "pending"; state.route = url("chat"); location.hash = state.route; render(); main.focus();
  });
  document.querySelector("#accept-candidate")?.addEventListener("click", () => { state.candidate = "accepted"; state.route = url("awaiting"); location.hash = state.route; render(); main.focus(); });
  document.querySelector("#reject-candidate")?.addEventListener("click", () => { state.candidate = "rejected"; state.route = url("reviews"); location.hash = state.route; render(); main.focus(); });
  document.querySelector("#scope-answer")?.addEventListener("change", event => {
    state.outOfScopeAnswered = event.target.checked;
    if (event.target.checked) { state.route = url("awaiting"); location.hash = state.route; render(); main.focus(); }
  });
  document.querySelector("#sim-accept")?.addEventListener("click", () => { state.accepted = true; render(); main.focus(); });
  document.querySelector("#cancel-reject")?.addEventListener("click", () => { state.accepted = false; render(); main.focus(); });
  document.querySelector("#reconnect")?.addEventListener("click", () => { const next = new URL(location.href); next.search = ""; location.href = next.toString(); state.route = next.hash; render(); main.focus(); });
}

menuButton.addEventListener("click", () => {
  const open = siteNav.hidden;
  siteNav.hidden = !open;
  menuButton.setAttribute("aria-expanded", String(open));
  menuButton.textContent = open ? "关闭菜单" : "打开菜单";
  if (open) navList.querySelector("a")?.focus();
});
window.addEventListener("hashchange", () => { state.route = location.hash; render(); main.focus(); });
siteNav.hidden = window.matchMedia("(max-width: 720px)").matches;
state.route = location.hash;
render();
