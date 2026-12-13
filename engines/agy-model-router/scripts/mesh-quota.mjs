import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import http from "node:http";
import { execFileSync, spawn } from "node:child_process";

const ROOT_DIR = "E:\\AI\\03_projects\\agy-model-router";
const STATE_PATH = path.join(ROOT_DIR, "quota-state.json");
const CACHE_PATH = path.join(ROOT_DIR, "quota-cache.json");
const CACHE_TTL_MS = 120 * 1000;
const DASHBOARD_PATH = path.join(ROOT_DIR, "quota-dashboard.html");

const ANSI = {
  reset: "\x1b[0m",
  bold: "\x1b[1m",
  dim: "\x1b[2m",
  cyan: "\x1b[36m",
  green: "\x1b[32m",
  yellow: "\x1b[33m",
  red: "\x1b[31m",
  magenta: "\x1b[35m",
};

function defaultState() {
  return {
    version: 1,
    survivalMode: "auto",
    updatedAt: new Date().toISOString(),
    providers: {
      deepseek: {
        plan: "fcc-dsh (Free) / API",
        remainingPct: 100,
        statusLabel: "ok",
        resetAt: null,
        note: "Dùng fcc-dsh miễn phí hoặc DEEPSEEK_API_KEY",
        updatedAt: null,
      },
      codex: {
        plan: "Chưa khai báo (dùng quota-set codex <%>)",
        remainingPct: null,
        statusLabel: "unknown",
        resetAt: null,
        note: "Codex CLI không có API đọc % tự động; cập nhật bằng quota-set",
        updatedAt: null,
      },
      claude: {
        plan: "Chưa khai báo (dùng quota-set claude <%>)",
        remainingPct: null,
        statusLabel: "unknown",
        resetAt: null,
        note: "Claude Desktop không có CLI đọc %; cập nhật bằng quota-set",
        updatedAt: null,
      },
    },
    history: [],
  };
}

function loadState() {
  if (!fs.existsSync(STATE_PATH)) {
    const init = defaultState();
    saveState(init);
    return init;
  }
  try {
    const raw = fs.readFileSync(STATE_PATH, "utf8");
    const parsed = JSON.parse(raw);
    const base = defaultState();
    return {
      ...base,
      ...parsed,
      providers: {
        deepseek: { ...base.providers.deepseek, ...(parsed.providers?.deepseek || {}) },
        codex: { ...base.providers.codex, ...(parsed.providers?.codex || {}) },
        claude: { ...base.providers.claude, ...(parsed.providers?.claude || {}) },
      },
      history: Array.isArray(parsed.history) ? parsed.history.slice(-50) : [],
    };
  } catch {
    const fallback = defaultState();
    saveState(fallback);
    return fallback;
  }
}

function saveState(state) {
  state.updatedAt = new Date().toISOString();
  fs.mkdirSync(path.dirname(STATE_PATH), { recursive: true });
  fs.writeFileSync(STATE_PATH, JSON.stringify(state, null, 2), "utf8");
}

function findAgyExe() {
  const candidates = [
    path.join(process.env.LOCALAPPDATA || "", "agy", "bin", "agy.exe"),
    path.join(os.homedir(), ".gemini", "bin", "agy.exe"),
  ];
  for (const p of candidates) {
    if (p && fs.existsSync(p)) return p;
  }
  return "agy.exe";
}

function getAntigravityQuota() {
  const exe = findAgyExe();
  const res = {
    available: false,
    exe,
    geminiWeekly: null,
    geminiWeeklyReset: null,
    gemini5h: null,
    gemini5hReset: null,
    claudeWeekly: null,
    claudeWeeklyReset: null,
    claude5h: null,
    error: null,
  };
  try {
    const out = execFileSync(exe, ["usage"], {
      encoding: "utf8",
      timeout: 20000,
      windowsHide: true,
    });
    res.available = true;
    for (const line of out.split(/\r?\n/)) {
      const parts = line.split("\t");
      if (parts.length < 3) continue;
      const [group, metric, val, reset] = parts.map((s) => s.trim());
      const pctMatch = val.match(/^(\d+)%$/);
      const pct = pctMatch ? Number(pctMatch[1]) : null;
      if (group === "Gemini Models" && metric === "Weekly Limit Remaining") {
        res.geminiWeekly = pct;
        res.geminiWeeklyReset = reset || null;
      } else if (group === "Gemini Models" && metric === "Five Hour Limit Remaining") {
        res.gemini5h = pct;
        res.gemini5hReset = reset || null;
      } else if (group === "Claude and GPT models" && metric === "Weekly Limit Remaining") {
        res.claudeWeekly = pct;
        res.claudeWeeklyReset = reset || null;
      } else if (group === "Claude and GPT models" && metric === "Five Hour Limit Remaining") {
        res.claude5h = val === "disabled" ? "disabled" : pct;
      }
    }
  } catch (err) {
    res.error = err?.message || "Không chạy được agy usage";
  }
  return res;
}

function findCodexExe() {
  const cfgPath = path.join(os.homedir(), ".codex", "config.toml");
  if (fs.existsSync(cfgPath)) {
    const content = fs.readFileSync(cfgPath, "utf8");
    const m = content.match(/CODEX_CLI_PATH\s*=\s*'([^']+)'/);
    if (m && fs.existsSync(m[1])) return m[1];
  }
  const binRoot = path.join(process.env.LOCALAPPDATA || "", "OpenAI", "Codex", "bin");
  if (fs.existsSync(binRoot)) {
    const dirs = fs
      .readdirSync(binRoot, { withFileTypes: true })
      .filter((d) => d.isDirectory())
      .map((d) => path.join(binRoot, d.name, "codex.exe"))
      .filter((p) => fs.existsSync(p))
      .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
    if (dirs.length > 0) return dirs[0];
  }
  return null;
}

function countRecentFiles(rootDir, hours24Ms, days7Ms) {
  const now = Date.now();
  let last24h = 0;
  let last7d = 0;
  if (!fs.existsSync(rootDir)) return { last24h, last7d };
  const stack = [rootDir];
  while (stack.length > 0) {
    const cur = stack.pop();
    let entries = [];
    try {
      entries = fs.readdirSync(cur, { withFileTypes: true });
    } catch {
      continue;
    }
    for (const e of entries) {
      const full = path.join(cur, e.name);
      if (e.isDirectory()) {
        if (e.name === ".system" || e.name === "node_modules") continue;
        stack.push(full);
      } else if (e.isFile()) {
        try {
          const age = now - fs.statSync(full).mtimeMs;
          if (age <= hours24Ms) last24h++;
          if (age <= days7Ms) last7d++;
        } catch {}
      }
    }
  }
  return { last24h, last7d };
}

function checkCmdExists(cmd) {
  try {
    execFileSync("where.exe", [cmd], { encoding: "utf8", timeout: 3000, windowsHide: true });
    return true;
  } catch {
    return false;
  }
}

async function fetchDeepSeekBalanceIfKey() {
  const key = process.env.DEEPSEEK_API_KEY;
  if (!key) return null;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 3000);
  try {
    const resp = await fetch("https://api.deepseek.com/user/balance", {
      headers: { Authorization: `Bearer ${key}` },
      signal: controller.signal,
    });
    if (!resp.ok) return { error: `HTTP ${resp.status}` };
    const data = await resp.json();
    const info = Array.isArray(data?.balance_infos) ? data.balance_infos[0] : null;
    return {
      isAvailable: Boolean(data?.is_available),
      totalBalance: info?.total_balance ?? null,
      currency: info?.currency ?? "USD",
    };
  } catch {
    return { error: "Timeout/offline" };
  } finally {
    clearTimeout(timer);
  }
}

function formatCountdown(isoOrStr) {
  if (!isoOrStr) return "—";
  const target = new Date(isoOrStr).getTime();
  if (Number.isNaN(target)) return String(isoOrStr);
  const diff = target - Date.now();
  if (diff <= 0) return "Đã qua giờ reset";
  const totalMin = Math.floor(diff / 60000);
  const days = Math.floor(totalMin / 1440);
  const hours = Math.floor((totalMin % 1440) / 60);
  const mins = totalMin % 60;
  if (days > 0) return `còn ${days}d ${hours}h`;
  return `còn ${hours}h ${mins}m`;
}

function renderBar(pct, width = 16) {
  if (pct === null || pct === undefined || Number.isNaN(pct)) {
    return `[${".".repeat(width)}] N/A`;
  }
  const clamped = Math.max(0, Math.min(100, Number(pct)));
  const filled = Math.round((clamped / 100) * width);
  const bar = "#".repeat(filled) + "-".repeat(width - filled);
  const color = clamped <= 10 ? ANSI.red : clamped <= 35 ? ANSI.yellow : ANSI.green;
  return `${color}[${bar}] ${String(clamped).padStart(3)}%${ANSI.reset}`;
}

function buildSmartRouting(agy, state, dshInfo, codexInfo) {
  const recs = [];
  const gWeek = agy.geminiWeekly ?? 0;
  const cWeek = agy.claudeWeekly ?? 0;
  const codexPct = state.providers.codex.remainingPct;
  const claudePct = state.providers.claude.remainingPct;

  recs.push({
    role: "Kiến trúc & Điều phối",
    pick: gWeek > 15 ? "Antigravity (Gemini 4 Neon / Orchestrator)" : "Chờ reset Gemini hoặc chuyển Claude/Codex",
    reason: agy.available ? `Gemini còn ${gWeek}% tuần (${agy.gemini5h ?? "N/A"}% 5h)` : "Không đọc được agy usage",
  });

  if (dshInfo.fccAvailable) {
    recs.push({
      role: "Code song song tốc độ cao",
      pick: "DeepSeek Harness (dsh-wt + fcc-dsh)",
      reason: "fcc-dsh sẵn sàng (không tốn quota Claude/GPT trên Antigravity)",
    });
  } else if (codexPct !== 0 && codexInfo.exe) {
    recs.push({
      role: "Code song song tốc độ cao",
      pick: "OpenAI Codex (codex-wt)",
      reason: "Codex CLI sẵn sàng",
    });
  } else {
    recs.push({
      role: "Code song song tốc độ cao",
      pick: "Antigravity (Gemini 4 Carbon/Neon)",
      reason: "Fallback về pool Gemini",
    });
  }

  recs.push({
    role: "Review độc lập",
    pick: codexPct === 0 ? "DeepSeek Harness (dsh)" : "OpenAI Codex (codex review / codex-wt)",
    reason: codexPct === null ? "Codex đã cài (chưa khai báo % quota)" : `Codex đang ở mức ${codexPct}%`,
  });

  recs.push({
    role: "Phản biện sâu & Văn bản",
    pick:
      claudePct === 0
        ? "Antigravity Gemini 4 Neon High"
        : "Claude Desktop (claude-desktop)",
    reason: !agy.available
      ? "Chưa đọc được quota Antigravity; dùng trực tiếp Claude Desktop"
      : cWeek === 0
        ? "Pool Claude/GPT trên Antigravity = 0% → dùng trực tiếp app Claude Desktop"
        : `Claude/GPT trên Antigravity còn ${cWeek}%`,
  });

  return recs;
}

async function probeOllama() {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 1500);
  try {
    const resp = await fetch("http://127.0.0.1:11434/api/tags", { signal: controller.signal });
    if (!resp.ok) return { online: false, models: [], hasDeep: false, hasFast: false, hasVision: false };
    const data = await resp.json();
    const models = Array.isArray(data?.models) ? data.models.map((m) => m.name) : [];
    return {
      online: true,
      models,
      hasDeep: models.some((m) => /qwen3:14b|deepseek|14b|32b/i.test(m)),
      hasFast: models.some((m) => /qwen2\.5:7b|7b|8b/i.test(m)),
      hasVision: models.some((m) => /vl|vision/i.test(m)),
    };
  } catch {
    return { online: false, models: [], hasDeep: false, hasFast: false, hasVision: false };
  } finally {
    clearTimeout(timer);
  }
}

function computeEffectiveSurvival(snap, requestedMode = "auto") {
  const mode = String(requestedMode || "auto").toLowerCase();
  if (["normal", "eco", "survival"].includes(mode)) return mode;

  const agy = snap.antigravity || {};
  const gWeek = agy.geminiWeekly ?? 0;
  const cWeek = agy.claudeWeekly ?? 0;
  const dshPct = snap.deepseek?.remainingPct;
  const codexPct = snap.codex?.remainingPct;
  const claudePct = snap.claude?.remainingPct;

  let zeroCount = 0;
  if (agy.available && cWeek === 0) zeroCount++;
  if (dshPct === 0) zeroCount++;
  if (codexPct === 0) zeroCount++;
  if (claudePct === 0) zeroCount++;

  if (gWeek <= 15 && (codexPct === 0 || !snap.codex?.exe) && claudePct === 0 && dshPct === 0) {
    return "survival";
  }
  if (zeroCount >= 2 || (agy.available && gWeek <= 40)) {
    return "eco";
  }
  return "normal";
}

async function collectSnapshot({ useCache = false } = {}) {
  if (useCache && fs.existsSync(CACHE_PATH)) {
    try {
      const cached = JSON.parse(fs.readFileSync(CACHE_PATH, "utf8"));
      const age = Date.now() - new Date(cached.generatedAt || 0).getTime();
      if (age >= 0 && age <= CACHE_TTL_MS) {
        const freshState = loadState();
        cached.survivalMode = freshState.survivalMode || "auto";
        cached.deepseek = { ...cached.deepseek, ...freshState.providers.deepseek };
        cached.codex = { ...cached.codex, ...freshState.providers.codex };
        cached.claude = { ...cached.claude, ...freshState.providers.claude };
        if (!cached.ollama) cached.ollama = await probeOllama();
        cached.effectiveSurvival = computeEffectiveSurvival(cached, cached.survivalMode);
        cached.routing = buildSmartRouting(
          cached.antigravity,
          freshState,
          cached.deepseek,
          cached.codex
        );
        cached.fromCache = true;
        return cached;
      }
    } catch {}
  }

  const state = loadState();
  const agy = getAntigravityQuota();
  const ollama = await probeOllama();
  const dshHasDsh = checkCmdExists("dsh");
  const dshHasFcc = checkCmdExists("fcc-dsh");
  const dshKeySet = Boolean(process.env.DEEPSEEK_API_KEY);
  const dshBalance = await fetchDeepSeekBalanceIfKey();
  const dshActivity = countRecentFiles(path.join(os.homedir(), ".dsh", "sessions"), 86400000, 7 * 86400000);

  const codexExe = findCodexExe();
  const codexActivity = countRecentFiles(path.join(os.homedir(), ".codex", "sessions"), 86400000, 7 * 86400000);

  const dshInfo = {
    dshInstalled: dshHasDsh,
    fccAvailable: dshHasFcc,
    apiKeySet: dshKeySet,
    liveBalance: dshBalance,
    recentFiles24h: dshActivity.last24h,
    recentFiles7d: dshActivity.last7d,
  };
  const codexInfo = {
    exe: codexExe,
    recentFiles24h: codexActivity.last24h,
    recentFiles7d: codexActivity.last7d,
  };

  const routing = buildSmartRouting(agy, state, dshInfo, codexInfo);
  const snapshot = {
    generatedAt: new Date().toISOString(),
    fromCache: false,
    survivalMode: state.survivalMode || "auto",
    effectiveSurvival: "normal",
    antigravity: agy,
    deepseek: { ...state.providers.deepseek, ...dshInfo },
    codex: { ...state.providers.codex, ...codexInfo },
    claude: { ...state.providers.claude },
    ollama,
    routing,
    history: state.history,
  };
  snapshot.effectiveSurvival = computeEffectiveSurvival(snapshot, snapshot.survivalMode);
  try {
    fs.writeFileSync(CACHE_PATH, JSON.stringify(snapshot, null, 2), "utf8");
  } catch {}
  return snapshot;
}

function normalizeRole(raw) {
  const r = String(raw || "all").toLowerCase().trim();
  if (["all", "status", ""].includes(r)) return "all";
  if (["arch", "plan", "orchestrate", "kien-truc"].includes(r)) return "arch";
  if (["code", "build", "dev", "parallel"].includes(r)) return "code";
  if (["review", "diff", "audit", "kiem-tra"].includes(r)) return "review";
  if (["redteam", "write", "phan-bien", "van-ban", "claude"].includes(r)) return "redteam";
  return null;
}

function computeRouteDecision(role, snap, task = "") {
  const agy = snap.antigravity || {};
  const gWeek = agy.geminiWeekly ?? 0;
  const g5h = agy.gemini5h ?? "N/A";
  const cWeek = agy.claudeWeekly ?? 0;
  const dshPct = snap.deepseek?.remainingPct;
  const codexPct = snap.codex?.remainingPct;
  const claudePct = snap.claude?.remainingPct;
  const fccOk = Boolean(snap.deepseek?.fccAvailable);
  const codexExeOk = Boolean(snap.codex?.exe);
  const ollamaOk = Boolean(snap.ollama?.online);
  const eff = snap.effectiveSurvival || "normal";
  const cleanTask = String(task || "").trim();

  if (eff === "survival" && ollamaOk) {
    if (role === "code") {
      return {
        role: "code",
        roleLabel: "Code song song tốc độ cao",
        agent: "Ollama Local (qwen2.5:7b — 0đ)",
        action: "ollama-fast",
        task: cleanTask,
        reason: "Chế độ SINH TỒN (0đ/không giới hạn token)",
      };
    }
    const labels = {
      arch: "Kiến trúc & Điều phối",
      review: "Review độc lập",
      redteam: "Phản biện sâu & Văn bản",
    };
    return {
      role,
      roleLabel: labels[role] || role,
      agent: "Ollama Local (qwen3:14b — 0đ)",
      action: "ollama-deep",
      task: cleanTask,
      reason: "Chế độ SINH TỒN (0đ/không giới hạn token)",
    };
  }

  if (role === "arch") {
    if (agy.available && gWeek > 25) {
      return {
        role: "arch",
        roleLabel: "Kiến trúc & Điều phối",
        agent: "Antigravity (Gemini 4 Neon / Orchestrator)",
        action: "agy-auto",
        task: cleanTask,
        reason: `Gemini còn ${gWeek}% tuần (${g5h}% 5h)`,
      };
    }
    if (agy.available && gWeek > 10) {
      return {
        role: "arch",
        roleLabel: "Kiến trúc & Điều phối",
        agent: "Antigravity (Gemini 4 Carbon Low — ECO)",
        action: "agy-fast",
        task: cleanTask,
        reason: `Gemini thấp (${gWeek}%), chuyển sang model tiết kiệm`,
      };
    }
    if ((codexPct === null || codexPct > 10) && codexExeOk) {
      return {
        role: "arch",
        roleLabel: "Kiến trúc & Điều phối",
        agent: "OpenAI Codex (codex)",
        action: cleanTask ? "codex-wt" : "codex",
        task: cleanTask,
        reason: `Gemini cạn (${gWeek}%), chuyển sang Codex`,
      };
    }
    if (ollamaOk) {
      return {
        role: "arch",
        roleLabel: "Kiến trúc & Điều phối",
        agent: "Ollama Local (qwen3:14b — 0đ)",
        action: "ollama-deep",
        task: cleanTask,
        reason: "Cloud cạn quota → dùng local qwen3:14b",
      };
    }
    return {
      role: "arch",
      roleLabel: "Kiến trúc & Điều phối",
      agent: "Claude Desktop (claude-desktop)",
      action: "claude-desktop",
      task: cleanTask,
      reason: `Gemini thấp (${gWeek}%), chuyển sang Claude Desktop`,
    };
  }

  if (role === "code") {
    if (fccOk && dshPct !== 0) {
      return {
        role: "code",
        roleLabel: "Code song song tốc độ cao",
        agent: cleanTask ? `DeepSeek Harness (dsh-wt ${cleanTask})` : "DeepSeek Harness (dsh-free)",
        action: cleanTask ? "dsh-wt" : "dsh-free",
        task: cleanTask,
        reason: "fcc-dsh sẵn sàng, không tốn quota Claude/GPT trên Antigravity",
      };
    }
    if ((codexPct === null || codexPct > 10) && codexExeOk) {
      return {
        role: "code",
        roleLabel: "Code song song tốc độ cao",
        agent: cleanTask ? `OpenAI Codex (codex-wt ${cleanTask})` : "OpenAI Codex (codex)",
        action: cleanTask ? "codex-wt" : "codex",
        task: cleanTask,
        reason: "Codex CLI sẵn sàng",
      };
    }
    if (ollamaOk) {
      return {
        role: "code",
        roleLabel: "Code song song tốc độ cao",
        agent: "Ollama Local (qwen2.5:7b — 0đ)",
        action: "ollama-fast",
        task: cleanTask,
        reason: "DeepSeek & Codex hết → dùng local qwen2.5:7b giữ Gemini",
      };
    }
    return {
      role: "code",
      roleLabel: "Code song song tốc độ cao",
      agent: "Antigravity (Gemini 4 Neon)",
      action: "agy-dev",
      task: cleanTask,
      reason: "Fallback về pool Gemini trên Antigravity",
    };
  }

  if (role === "review") {
    if (codexPct !== 0 && codexExeOk) {
      return {
        role: "review",
        roleLabel: "Review độc lập",
        agent: cleanTask ? `OpenAI Codex (codex-wt ${cleanTask})` : "OpenAI Codex (codex review)",
        action: cleanTask ? "codex-wt" : "codex-review",
        task: cleanTask,
        reason: codexPct === null ? "Codex CLI sẵn sàng" : `Codex còn ${codexPct}%`,
      };
    }
    if (fccOk && dshPct !== 0) {
      return {
        role: "review",
        roleLabel: "Review độc lập",
        agent: cleanTask ? `DeepSeek Harness (dsh-wt ${cleanTask})` : "DeepSeek Harness (dsh-free)",
        action: cleanTask ? "dsh-wt" : "dsh-free",
        task: cleanTask,
        reason: "Codex hết quota, chuyển sang DeepSeek Harness",
      };
    }
    if (ollamaOk) {
      return {
        role: "review",
        roleLabel: "Review độc lập",
        agent: "Ollama Local (qwen3:14b — 0đ)",
        action: "ollama-deep",
        task: cleanTask,
        reason: "Codex & DeepSeek hết → review cục bộ bằng qwen3:14b",
      };
    }
    return {
      role: "review",
      roleLabel: "Review độc lập",
      agent: "Antigravity (Gemini 4 Neon High)",
      action: "agy-deep",
      task: cleanTask,
      reason: "Fallback về Gemini 4 Neon High",
    };
  }

  // redteam
  if (agy.available && cWeek > 10) {
    return {
      role: "redteam",
      roleLabel: "Phản biện sâu & Văn bản",
      agent: "Antigravity (Claude pool)",
      action: "agy-claude",
      task: cleanTask,
      reason: `Pool Claude/GPT trên Antigravity còn ${cWeek}%`,
    };
  }
  if (claudePct !== 0) {
    return {
      role: "redteam",
      roleLabel: "Phản biện sâu & Văn bản",
      agent: "Claude Desktop (claude-desktop)",
      action: "claude-desktop",
      task: cleanTask,
      reason: agy.available
        ? `Pool Claude/GPT trên Antigravity = ${cWeek}% → dùng trực tiếp app Claude Desktop`
        : "Dùng trực tiếp app Claude Desktop",
    };
  }
  if (ollamaOk) {
    return {
      role: "redteam",
      roleLabel: "Phản biện sâu & Văn bản",
      agent: "Ollama Local (qwen3:14b — 0đ)",
      action: "ollama-deep",
      task: cleanTask,
      reason: "Claude hết quota → phản biện cục bộ bằng qwen3:14b",
    };
  }
  return {
    role: "redteam",
    roleLabel: "Phản biện sâu & Văn bản",
    agent: "Antigravity (Gemini 4 Neon High)",
    action: "agy-deep",
    task: cleanTask,
    reason: "Claude hết quota → fallback sang Gemini 4 Neon High",
  };
}

function printStatus(snap) {
  console.log(`${ANSI.cyan}${ANSI.bold}=== 4-AGENT QUOTA & ROUTING CENTER ===${ANSI.reset}`);
  console.log(`${ANSI.dim}Thời điểm: ${new Date(snap.generatedAt).toLocaleString("vi-VN")}${ANSI.reset}\n`);

  console.log(`${ANSI.yellow}${ANSI.bold}1. Antigravity (Live từ agy.exe usage)${ANSI.reset}`);
  if (snap.antigravity.available) {
    console.log(
      `   Gemini Tuần : ${renderBar(snap.antigravity.geminiWeekly)}  (Reset: ${formatCountdown(snap.antigravity.geminiWeeklyReset)})`
    );
    console.log(
      `   Gemini 5h   : ${renderBar(snap.antigravity.gemini5h)}  (Reset: ${formatCountdown(snap.antigravity.gemini5hReset)})`
    );
    console.log(
      `   Claude/GPT  : ${renderBar(snap.antigravity.claudeWeekly)}  (5h: ${snap.antigravity.claude5h ?? "N/A"} | Reset: ${formatCountdown(snap.antigravity.claudeWeeklyReset)})`
    );
  } else {
    console.log(`   ${ANSI.red}Không đọc được agy.exe: ${snap.antigravity.error}${ANSI.reset}`);
  }

  console.log(`\n${ANSI.yellow}${ANSI.bold}2. DeepSeek Harness (dsh / fcc-dsh)${ANSI.reset}`);
  const dshMode = snap.deepseek.fccAvailable
    ? "fcc-dsh (Free Bridge)"
    : snap.deepseek.apiKeySet
      ? "DEEPSEEK_API_KEY"
      : "Chưa cấu hình";
  console.log(`   Chế độ      : ${dshMode} | Hoạt động: ${snap.deepseek.recentFiles24h} tệp/24h (${snap.deepseek.recentFiles7d}/7d)`);
  if (snap.deepseek.liveBalance && !snap.deepseek.liveBalance.error) {
    console.log(
      `   Số dư API   : ${snap.deepseek.liveBalance.totalBalance} ${snap.deepseek.liveBalance.currency}`
    );
  } else {
    console.log(
      `   Mức dự phòng: ${renderBar(snap.deepseek.remainingPct)}  (${snap.deepseek.plan})`
    );
  }

  console.log(`\n${ANSI.yellow}${ANSI.bold}3. ChatGPT / OpenAI Codex${ANSI.reset}`);
  console.log(
    `   Quota (tay) : ${renderBar(snap.codex.remainingPct)}  (Plan: ${snap.codex.plan} | Reset: ${formatCountdown(snap.codex.resetAt)})`
  );
  console.log(
    `   CLI         : ${snap.codex.exe ? "Sẵn sàng" : "Chưa thấy"} | Ghi chú: ${snap.codex.note || "—"}`
  );

  console.log(`\n${ANSI.yellow}${ANSI.bold}4. Claude Desktop${ANSI.reset}`);
  console.log(
    `   Quota (tay) : ${renderBar(snap.claude.remainingPct)}  (Plan: ${snap.claude.plan} | Reset: ${formatCountdown(snap.claude.resetAt)})`
  );
  console.log(`   Ghi chú     : ${snap.claude.note || "—"}`);

  console.log(`\n${ANSI.magenta}${ANSI.bold}=== GỢI Ý ĐIỀU PHỐI THÔNG MINH (SMART ROUTING) ===${ANSI.reset}`);
  for (const r of snap.routing) {
    console.log(`   - ${ANSI.bold}${r.role}${ANSI.reset}: ${ANSI.green}${r.pick}${ANSI.reset}`);
    console.log(`     ${ANSI.dim}(${r.reason})${ANSI.reset}`);
  }

  console.log(
    `\n${ANSI.dim}Mẹo: Cập nhật nhanh bằng 'quota-set codex 80 --plan Plus --reset "2026-12-20 08:00"' hoặc mở giao diện web bằng 'quota-ui'.${ANSI.reset}`
  );
}

function normalizeProvider(raw) {
  const k = String(raw || "").toLowerCase();
  if (k === "dsh" || k === "deepseek") return "deepseek";
  if (k === "codex" || k === "chatgpt" || k === "openai") return "codex";
  if (k === "claude" || k === "anthropic") return "claude";
  return null;
}

function parseValue(raw) {
  const v = String(raw || "").toLowerCase();
  if (v === "ok" || v === "full") return { pct: 100, label: "ok" };
  if (v === "medium" || v === "med") return { pct: 50, label: "medium" };
  if (v === "low") return { pct: 15, label: "low" };
  if (v === "exhausted" || v === "empty" || v === "het") return { pct: 0, label: "exhausted" };
  const n = Number(v);
  if (!Number.isNaN(n) && n >= 0 && n <= 100) {
    const label = n === 0 ? "exhausted" : n <= 20 ? "low" : n <= 60 ? "medium" : "ok";
    return { pct: Math.round(n), label };
  }
  return null;
}

function parseFlags(args) {
  const flags = {};
  const positional = [];
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a.startsWith("--")) {
      const key = a.slice(2);
      const next = args[i + 1];
      if (next !== undefined && !next.startsWith("--")) {
        flags[key] = next;
        i++;
      } else {
        flags[key] = true;
      }
    } else {
      positional.push(a);
    }
  }
  return { flags, positional };
}

function generateDashboardHtml(snap) {
  const safeJson = JSON.stringify(snap).replace(/</g, "\\u003c");
  return `<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>4-Agent Quota & Routing Dashboard</title>
<style>
  :root { --bg:#0b1020; --card:#131a2e; --border:#243052; --text:#e6ecff; --muted:#94a3b8; --green:#22c55e; --yellow:#f59e0b; --red:#ef4444; --cyan:#38bdf8; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); padding:24px; }
  .wrap { max-width:1100px; margin:0 auto; }
  h1 { margin:0 0 6px; font-size:24px; color:var(--cyan); }
  .sub { color:var(--muted); font-size:13px; margin-bottom:20px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:16px; margin-bottom:20px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }
  .card h2 { margin:0 0 10px; font-size:16px; display:flex; justify-content:space-between; align-items:center; }
  .badge { font-size:11px; padding:2px 8px; border-radius:999px; background:#1e293b; color:var(--cyan); }
  .metric { margin:10px 0; }
  .row { display:flex; justify-content:space-between; font-size:13px; margin-bottom:4px; }
  .bar { height:8px; background:#1e293b; border-radius:999px; overflow:hidden; }
  .fill { height:100%; border-radius:999px; transition:width .3s; }
  .meta { font-size:12px; color:var(--muted); margin-top:8px; line-height:1.5; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:10px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-weight:600; }
  code { background:#0f172a; padding:2px 6px; border-radius:6px; color:#7dd3fc; font-size:12px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>4-Agent Quota &amp; Routing Center</h1>
  <div class="sub" id="updated"></div>
  <div class="grid" id="cards"></div>
  <div class="card" style="margin-bottom:16px">
    <h2>Gợi ý Điều phối Thông minh (Smart Routing)</h2>
    <table><thead><tr><th>Vai trò</th><th>Agent ưu tiên</th><th>Lý do</th></tr></thead><tbody id="routing"></tbody></table>
  </div>
  <div class="card">
    <h2>Cập nhật nhanh từ PowerShell</h2>
    <div class="meta">
      <code>mesh-quota</code> xem tổng quan &nbsp;|&nbsp;
      <code>quota-set codex 80 --plan Plus --reset "2026-12-20 08:00"</code> cập nhật Codex &nbsp;|&nbsp;
      <code>quota-set claude 70 --plan Pro</code> cập nhật Claude &nbsp;|&nbsp;
      <code>quota-ui</code> làm mới trang này
    </div>
  </div>
</div>
<script>
const DATA = ${safeJson};
const colorOf = (pct) => pct === null || pct === undefined ? '#64748b' : pct <= 10 ? '#ef4444' : pct <= 35 ? '#f59e0b' : '#22c55e';
const barHtml = (label, pct, sub) => \`
  <div class="metric">
    <div class="row"><span>\${label}</span><strong>\${pct === null || pct === undefined ? 'N/A' : pct + '%'}</strong></div>
    <div class="bar"><div class="fill" style="width:\${pct ?? 0}%;background:\${colorOf(pct)}"></div></div>
    \${sub ? \`<div class="meta">\${sub}</div>\` : ''}
  </div>\`;

document.getElementById('updated').textContent = 'Cập nhật lúc: ' + new Date(DATA.generatedAt).toLocaleString('vi-VN');

const cards = [
  {
    title: 'Antigravity', badge: DATA.antigravity.available ? 'LIVE' : 'OFFLINE',
    body: barHtml('Gemini Tuần', DATA.antigravity.geminiWeekly, 'Reset: ' + (DATA.antigravity.geminiWeeklyReset || '—'))
        + barHtml('Gemini 5h', DATA.antigravity.gemini5h, '')
        + barHtml('Claude / GPT Tuần', DATA.antigravity.claudeWeekly, '5h: ' + (DATA.antigravity.claude5h ?? 'N/A'))
  },
  {
    title: 'DeepSeek Harness', badge: DATA.deepseek.fccAvailable ? 'FREE BRIDGE' : 'API',
    body: barHtml('Mức dự phòng', DATA.deepseek.remainingPct, 'Hoạt động: ' + DATA.deepseek.recentFiles24h + ' tệp/24h (' + DATA.deepseek.recentFiles7d + '/7d)<br>' + (DATA.deepseek.note || ''))
  },
  {
    title: 'ChatGPT / Codex', badge: DATA.codex.exe ? 'CLI READY' : 'APP ONLY',
    body: barHtml('Quota còn lại', DATA.codex.remainingPct, 'Plan: ' + DATA.codex.plan + '<br>Reset: ' + (DATA.codex.resetAt || '—'))
  },
  {
    title: 'Claude Desktop', badge: 'DESKTOP',
    body: barHtml('Quota còn lại', DATA.claude.remainingPct, 'Plan: ' + DATA.claude.plan + '<br>Reset: ' + (DATA.claude.resetAt || '—'))
  }
];

document.getElementById('cards').innerHTML = cards.map(c =>
  \`<div class="card"><h2>\${c.title}<span class="badge">\${c.badge}</span></h2>\${c.body}</div>\`
).join('');

document.getElementById('routing').innerHTML = DATA.routing.map(r =>
  \`<tr><td><strong>\${r.role}</strong></td><td style="color:#22c55e">\${r.pick}</td><td style="color:#94a3b8">\${r.reason}</td></tr>\`
).join('');
</script>
</body>
</html>`;
}

async function main() {
  const args = process.argv.slice(2);
  const cmd = (args[0] || "status").toLowerCase();

  if (cmd === "status") {
    const snap = await collectSnapshot();
    printStatus(snap);
    return;
  }

  if (cmd === "json") {
    const snap = await collectSnapshot();
    console.log(JSON.stringify(snap, null, 2));
    return;
  }

  if (cmd === "set") {
    const { flags, positional } = parseFlags(args.slice(1));
    const provider = normalizeProvider(positional[0]);
    const parsedVal = parseValue(positional[1]);
    if (!provider || !parsedVal) {
      console.error("Cách dùng: quota-set <deepseek|codex|claude> <0-100|ok|medium|low|exhausted> [--plan <text>] [--reset <YYYY-MM-DD HH:mm>] [--note <text>]");
      process.exit(1);
    }
    const state = loadState();
    const cur = state.providers[provider];
    cur.remainingPct = parsedVal.pct;
    cur.statusLabel = parsedVal.label;
    if (flags.plan) cur.plan = String(flags.plan);
    if (flags.reset) {
      const d = new Date(String(flags.reset));
      cur.resetAt = Number.isNaN(d.getTime()) ? String(flags.reset) : d.toISOString();
    }
    if (flags.note) cur.note = String(flags.note);
    cur.updatedAt = new Date().toISOString();
    saveState(state);
    console.log(`[OK] Đã cập nhật ${provider}: ${cur.remainingPct}% (${cur.statusLabel}) | Plan: ${cur.plan}`);
    return;
  }

  if (cmd === "log") {
    const provider = normalizeProvider(args[1]);
    const task = args.slice(2).join(" ").trim();
    if (!provider || !task) {
      console.error('Cách dùng: mesh-quota log <deepseek|codex|claude> "<mô tả tác vụ>"');
      process.exit(1);
    }
    const state = loadState();
    state.history.push({ at: new Date().toISOString(), provider, task });
    state.history = state.history.slice(-50);
    saveState(state);
    console.log(`[OK] Đã ghi nhật ký [${provider}]: ${task}`);
    return;
  }

  if (cmd === "dashboard") {
    const noOpen = args.includes("--no-open");
    const snap = await collectSnapshot();
    const html = generateDashboardHtml(snap);
    fs.writeFileSync(DASHBOARD_PATH, html, "utf8");
    console.log(`[OK] Đã tạo dashboard: ${DASHBOARD_PATH}`);
    if (!noOpen) {
      spawn("cmd", ["/c", "start", "", DASHBOARD_PATH], { detached: true, stdio: "ignore" }).unref();
    }
    return;
  }

  if (cmd === "route") {
    const { flags, positional } = parseFlags(args.slice(1));
    const role = normalizeRole(positional[0] || "all");
    if (!role) {
      console.error("Vai trò không hợp lệ. Hỗ trợ: all | arch | code | review | redteam");
      process.exit(1);
    }
    const task = flags.task ? String(flags.task) : positional[1] || "";
    const useCache = !Boolean(flags.fresh);
    const snap = await collectSnapshot({ useCache });
    const quotaSummary = {
      geminiWeekly: snap.antigravity?.geminiWeekly ?? null,
      gemini5h: snap.antigravity?.gemini5h ?? null,
      claudeWeekly: snap.antigravity?.claudeWeekly ?? null,
      codexPct: snap.codex?.remainingPct ?? null,
      claudePct: snap.claude?.remainingPct ?? null,
      fromCache: Boolean(snap.fromCache),
    };

    if (role === "all") {
      const decisions = ["arch", "code", "review", "redteam"].map((r) =>
        computeRouteDecision(r, snap, task)
      );
      if (flags.json) {
        console.log(JSON.stringify({ quotaSummary, decisions }, null, 2));
        return;
      }
      console.log(
        `${ANSI.cyan}${ANSI.bold}=== DIEU PHOI TU DONG THOI GIAN THUC ===${ANSI.reset} ${ANSI.dim}(${snap.fromCache ? "cached <=2m" : "live"})${ANSI.reset}`
      );
      for (const d of decisions) {
        console.log(`- ${ANSI.bold}${d.roleLabel}${ANSI.reset} [${d.role}]: ${ANSI.green}${d.agent}${ANSI.reset} -> ${ANSI.cyan}${d.action}${ANSI.reset}`);
        console.log(`  ${ANSI.dim}(${d.reason})${ANSI.reset}`);
      }
      return;
    }

    const decision = { ...computeRouteDecision(role, snap, task), quotaSummary };
    if (flags.json) {
      console.log(JSON.stringify(decision, null, 2));
      return;
    }
    console.log(`[mesh-route] ${decision.roleLabel} -> ${decision.agent} (${decision.reason})`);
    return;
  }

  if (cmd === "survival") {
    const modeArg = String(args[1] || "status").toLowerCase();
    if (modeArg === "status") {
      const snap = await collectSnapshot({ useCache: true });
      console.log(
        `[survival] Configured: ${snap.survivalMode} | Effective: ${snap.effectiveSurvival.toUpperCase()} | Ollama: ${snap.ollama?.online ? "ONLINE (" + snap.ollama.models.join(", ") + ")" : "OFFLINE"}`
      );
      return;
    }
    if (!["auto", "normal", "eco", "survival"].includes(modeArg)) {
      console.error("Cách dùng: mesh-survival <auto|normal|eco|survival|status>");
      process.exit(1);
    }
    const state = loadState();
    state.survivalMode = modeArg;
    saveState(state);
    const snap = await collectSnapshot({ useCache: true });
    console.log(`[OK] Đã đặt survivalMode=${modeArg} (Effective: ${snap.effectiveSurvival.toUpperCase()})`);
    return;
  }

  if (cmd === "serve") {
    const { flags } = parseFlags(args.slice(1));
    const port = Number(flags.port || 4789);
    await startServer(Number.isNaN(port) ? 4789 : port);
    return;
  }

  console.error(`Lệnh không hợp lệ: ${cmd}. Hỗ trợ: status | route | set | log | dashboard | serve | json`);
  process.exit(1);
}

function generateLiveDashboardHtml() {
  return `<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>4-Agent Quota &amp; Live Routing Center</title>
<style>
  :root { --bg:#0b1020; --card:#131a2e; --border:#243052; --text:#e6ecff; --muted:#94a3b8; --green:#22c55e; --yellow:#f59e0b; --red:#ef4444; --cyan:#38bdf8; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); padding:24px; }
  .wrap { max-width:1140px; margin:0 auto; }
  .topbar { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:18px; }
  h1 { margin:0; font-size:24px; color:var(--cyan); }
  .sub { color:var(--muted); font-size:13px; margin-top:4px; }
  .actions { display:flex; gap:8px; align-items:center; }
  button { background:#1e293b; color:var(--text); border:1px solid var(--border); padding:7px 12px; border-radius:8px; cursor:pointer; font-size:12px; font-weight:600; }
  button:hover { border-color:var(--cyan); color:var(--cyan); }
  button.primary { background:#0284c7; border-color:#0284c7; color:#fff; }
  button.primary:hover { background:#0369a1; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(255px,1fr)); gap:16px; margin-bottom:20px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }
  .card h2 { margin:0 0 10px; font-size:16px; display:flex; justify-content:space-between; align-items:center; }
  .badge { font-size:11px; padding:2px 8px; border-radius:999px; background:#1e293b; color:var(--cyan); }
  .metric { margin:10px 0; }
  .row { display:flex; justify-content:space-between; font-size:13px; margin-bottom:4px; }
  .bar { height:8px; background:#1e293b; border-radius:999px; overflow:hidden; }
  .fill { height:100%; border-radius:999px; transition:width .3s; }
  .meta { font-size:12px; color:var(--muted); margin-top:8px; line-height:1.5; }
  .quick { display:flex; flex-wrap:wrap; gap:6px; margin-top:10px; }
  .quick button { padding:4px 8px; font-size:11px; }
  .edit-row { display:flex; gap:6px; margin-top:8px; }
  input { background:#0f172a; color:var(--text); border:1px solid var(--border); border-radius:6px; padding:5px 8px; font-size:12px; width:100%; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:10px; border-bottom:1px solid var(--border); }
  th { color:var(--muted); font-weight:600; }
  code { background:#0f172a; padding:2px 6px; border-radius:6px; color:#7dd3fc; font-size:12px; }
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div>
      <h1>4-Agent Quota &amp; Live Routing Center</h1>
      <div class="sub" id="updated">Đang tải dữ liệu live...</div>
    </div>
    <div class="actions">
      <button onclick="setSurvival('auto')" id="sv-auto">Auto</button>
      <button onclick="setSurvival('normal')" id="sv-normal">Normal</button>
      <button onclick="setSurvival('eco')" id="sv-eco">Eco</button>
      <button onclick="setSurvival('survival')" id="sv-survival">Survival (0đ Local)</button>
      <button class="primary" onclick="loadData(true)">Làm mới Live (?fresh=1)</button>
    </div>
  </div>

  <div class="grid" id="cards"></div>

  <div class="card" style="margin-bottom:16px">
    <h2>Điều phối Tự động Thời gian thực (Auto-Routing)</h2>
    <table>
      <thead><tr><th>Vai trò</th><th>Agent được chọn</th><th>Lệnh chạy</th><th>Lý do</th></tr></thead>
      <tbody id="routing"></tbody>
    </table>
  </div>
</div>
<script>
const colorOf = (pct) => pct === null || pct === undefined ? '#64748b' : pct <= 10 ? '#ef4444' : pct <= 35 ? '#f59e0b' : '#22c55e';
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const barHtml = (label, pct, sub) => \`
  <div class="metric">
    <div class="row"><span>\${esc(label)}</span><strong>\${pct === null || pct === undefined ? 'N/A' : pct + '%'}</strong></div>
    <div class="bar"><div class="fill" style="width:\${pct ?? 0}%;background:\${colorOf(pct)}"></div></div>
    \${sub ? \`<div class="meta">\${sub}</div>\` : ''}
  </div>\`;

async function setQuota(provider, value) {
  const noteEl = document.getElementById('note-' + provider);
  const planEl = document.getElementById('plan-' + provider);
  const body = { provider, value };
  if (noteEl && noteEl.value.trim()) body.note = noteEl.value.trim();
  if (planEl && planEl.value.trim()) body.plan = planEl.value.trim();
  const r = await fetch('/api/set', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) });
  if (r.ok) renderAll(await r.json());
}

function quickControls(provider, curPlan, curNote) {
  const presets = [100, 80, 50, 15, 0];
  return \`
    <div class="quick">
      \${presets.map(v => \`<button onclick="setQuota('\${provider}', \${v})">\${v}%</button>\`).join('')}
    </div>
    <div class="edit-row">
      <input id="plan-\${provider}" placeholder="Plan" value="\${esc(curPlan)}" />
      <input id="note-\${provider}" placeholder="Ghi chú" value="\${esc(curNote)}" />
    </div>\`;
}

async function setSurvival(mode) {
  const r = await fetch('/api/survival', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ mode }) });
  if (r.ok) renderAll(await r.json());
}

function renderAll(DATA) {
  const eff = (DATA.effectiveSurvival || 'normal').toUpperCase();
  const cfg = (DATA.survivalMode || 'auto').toLowerCase();
  document.getElementById('updated').textContent =
    'Chế độ: ' + eff + ' (cấu hình: ' + cfg + ') | Cập nhật: ' + new Date(DATA.generatedAt).toLocaleString('vi-VN') + (DATA.fromCache ? ' (cached <=2m)' : ' (LIVE)');
  ['auto','normal','eco','survival'].forEach(m => {
    const btn = document.getElementById('sv-' + m);
    if (!btn) return;
    btn.style.borderColor = (cfg === m) ? '#38bdf8' : '';
    btn.style.color = (cfg === m) ? '#38bdf8' : '';
  });

  const ol = DATA.ollama || { online: false, models: [] };
  const cards = [
    {
      title: 'Antigravity', badge: DATA.antigravity.available ? 'LIVE' : 'OFFLINE',
      body: barHtml('Gemini Tuần', DATA.antigravity.geminiWeekly, 'Reset: ' + esc(DATA.antigravity.geminiWeeklyReset || '—'))
          + barHtml('Gemini 5h', DATA.antigravity.gemini5h, '')
          + barHtml('Claude / GPT Tuần', DATA.antigravity.claudeWeekly, '5h: ' + esc(DATA.antigravity.claude5h ?? 'N/A'))
    },
    {
      title: 'DeepSeek Harness', badge: DATA.deepseek.fccAvailable ? 'FREE BRIDGE' : 'API',
      body: barHtml('Mức khả dụng', DATA.deepseek.remainingPct, 'Hoạt động: ' + DATA.deepseek.recentFiles24h + ' tệp/24h (' + DATA.deepseek.recentFiles7d + '/7d)<br>' + esc(DATA.deepseek.note || ''))
          + quickControls('deepseek', DATA.deepseek.plan, DATA.deepseek.note)
    },
    {
      title: 'ChatGPT / Codex', badge: DATA.codex.exe ? 'CLI READY' : 'APP ONLY',
      body: barHtml('Quota còn lại', DATA.codex.remainingPct, 'Plan: ' + esc(DATA.codex.plan) + '<br>Reset: ' + esc(DATA.codex.resetAt || '—'))
          + quickControls('codex', DATA.codex.plan, DATA.codex.note)
    },
    {
      title: 'Claude Desktop', badge: 'DESKTOP',
      body: barHtml('Quota còn lại', DATA.claude.remainingPct, 'Plan: ' + esc(DATA.claude.plan) + '<br>Reset: ' + esc(DATA.claude.resetAt || '—'))
          + quickControls('claude', DATA.claude.plan, DATA.claude.note)
    },
    {
      title: 'Ollama Local (0đ)', badge: ol.online ? 'ONLINE' : 'OFFLINE',
      body: barHtml('Hạn mức Token', ol.online ? 100 : 0,
        ol.online
          ? 'Models sẵn sàng: <code>' + esc((ol.models || []).join('</code> <code>')) + '</code><br>Dùng lệnh: <code>local-chat deep</code> hoặc <code>local-chat fast</code>'
          : 'Ollama đang tắt. Mở Ollama để chạy 0đ hoàn toàn.')
    }
  ];

  document.getElementById('cards').innerHTML = cards.map(c =>
    \`<div class="card"><h2>\${c.title}<span class="badge">\${c.badge}</span></h2>\${c.body}</div>\`
  ).join('');

  const decisions = DATA.decisions || [];
  document.getElementById('routing').innerHTML = decisions.map(d =>
    \`<tr><td><strong>\${esc(d.roleLabel)}</strong></td><td style="color:#22c55e">\${esc(d.agent)}</td><td><code>\${esc(d.action)}</code></td><td style="color:#94a3b8">\${esc(d.reason)}</td></tr>\`
  ).join('');
}

async function loadData(fresh = false) {
  const r = await fetch('/api/status' + (fresh ? '?fresh=1' : ''));
  if (r.ok) renderAll(await r.json());
}

loadData(false);
setInterval(() => loadData(false), 60000);
</script>
</body>
</html>`;
}

function sendJson(res, statusCode, obj) {
  const payload = JSON.stringify(obj, null, 2);
  res.writeHead(statusCode, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });
  res.end(payload);
}

function readJsonBody(req, maxBytes = 16384) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > maxBytes) {
        reject(new Error("Payload too large"));
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch {
        reject(new Error("Invalid JSON"));
      }
    });
    req.on("error", reject);
  });
}

async function startServer(port = 4789) {
  const startedAt = Date.now();
  const server = http.createServer(async (req, res) => {
    try {
      const url = new URL(req.url || "/", `http://127.0.0.1:${port}`);

      if (req.method === "GET" && url.pathname === "/health") {
        sendJson(res, 200, {
          ok: true,
          pid: process.pid,
          port,
          uptimeSec: Math.round((Date.now() - startedAt) / 1000),
        });
        return;
      }

      if (req.method === "GET" && url.pathname === "/api/status") {
        const fresh = url.searchParams.get("fresh") === "1";
        const snap = await collectSnapshot({ useCache: !fresh });
        const decisions = ["arch", "code", "review", "redteam"].map((r) =>
          computeRouteDecision(r, snap, "")
        );
        sendJson(res, 200, { ...snap, decisions });
        return;
      }

      if (req.method === "GET" && url.pathname === "/api/route") {
        const role = normalizeRole(url.searchParams.get("role") || "all");
        if (!role) {
          sendJson(res, 400, { error: "Invalid role" });
          return;
        }
        const task = url.searchParams.get("task") || "";
        const fresh = url.searchParams.get("fresh") === "1";
        const snap = await collectSnapshot({ useCache: !fresh });
        if (role === "all") {
          const decisions = ["arch", "code", "review", "redteam"].map((r) =>
            computeRouteDecision(r, snap, task)
          );
          sendJson(res, 200, { generatedAt: snap.generatedAt, fromCache: snap.fromCache, decisions });
          return;
        }
        sendJson(res, 200, computeRouteDecision(role, snap, task));
        return;
      }

      if (req.method === "POST" && url.pathname === "/api/set") {
        const body = await readJsonBody(req);
        const provider = normalizeProvider(body.provider);
        const parsedVal = parseValue(body.value);
        if (!provider || !parsedVal) {
          sendJson(res, 400, { error: "Invalid provider or value" });
          return;
        }
        const state = loadState();
        const cur = state.providers[provider];
        cur.remainingPct = parsedVal.pct;
        cur.statusLabel = parsedVal.label;
        if (body.plan !== undefined) cur.plan = String(body.plan);
        if (body.note !== undefined) cur.note = String(body.note);
        if (body.reset) {
          const d = new Date(String(body.reset));
          cur.resetAt = Number.isNaN(d.getTime()) ? String(body.reset) : d.toISOString();
        }
        cur.updatedAt = new Date().toISOString();
        saveState(state);

        const snap = await collectSnapshot({ useCache: true });
        const decisions = ["arch", "code", "review", "redteam"].map((r) =>
          computeRouteDecision(r, snap, "")
        );
        sendJson(res, 200, { ...snap, decisions });
        return;
      }

      if (req.method === "POST" && url.pathname === "/api/survival") {
        const body = await readJsonBody(req);
        const mode = String(body.mode || "").toLowerCase();
        if (!["auto", "normal", "eco", "survival"].includes(mode)) {
          sendJson(res, 400, { error: "Invalid survival mode" });
          return;
        }
        const state = loadState();
        state.survivalMode = mode;
        saveState(state);

        const snap = await collectSnapshot({ useCache: true });
        const decisions = ["arch", "code", "review", "redteam"].map((r) =>
          computeRouteDecision(r, snap, "")
        );
        sendJson(res, 200, { ...snap, decisions });
        return;
      }

      if (req.method === "GET" && url.pathname === "/") {
        res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
        res.end(generateLiveDashboardHtml());
        return;
      }

      sendJson(res, 404, { error: "Not found" });
    } catch (err) {
      sendJson(res, 500, { error: err?.message || "Internal error" });
    }
  });

  server.listen(port, "127.0.0.1", () => {
    console.log(`[mesh-quota] Loopback server running at http://127.0.0.1:${port}`);
  });
}

main();
