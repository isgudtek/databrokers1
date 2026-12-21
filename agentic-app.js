/**
 * databrokers1 open agentic landing mount.
 * Profile: worldwide-agentic-web-mvp-0.2 (Cognizant Open Agentic Web).
 * The visitor's browser runs the network; the visitor's key pays the model.
 */
import { AgentRuntime, exposeGlobal } from "./runtime/oaw-core.js";
import { createStream, createApproval, createStatusPill, createSettings, createInspector } from "./runtime/oaw-ui.js";

const PARTNER_URL = "https://company.micro1.ai/register/?referralCode=a7d4d7e6-57c8-4769-a0f8-1355bb8e6984&utm_source=referral&utm_medium=share&utm_campaign=job_referral";

const manifest = await (await fetch("./agent-manifest.json", { cache: "no-store" })).json();
const network = await (await fetch("./databrokers1.network.json", { cache: "no-store" })).json();

/* ---------------------------------------------------- site valuation math
 * Same formula as the homepage calculator (indicative only). */
const BASES = { active: 220000, winding: 250000, defunct: 300000 };
const empScore = (n) => (n < 50 ? 0.5 + (n - 1) * (0.5 / 49) : 1.0 + (Math.min(n, 150) - 50) * (0.6 / 100));
const yrScore = (y) => (y < 3 ? 0.4 + (y - 1) * 0.3 : 1.0 + (Math.min(y, 10) - 3) * 0.085);
const flowScore = (c) => (c >= 5 ? 1.5 : c >= 3 ? 1.25 : c >= 1 ? 1.0 : 0.75);
const fmt = (n) => "$" + Math.round(n).toLocaleString("en-US");

function computeValuation(a) {
  const employees = Math.min(150, Math.max(1, a.employees ?? 75));
  const years = Math.min(10, Math.max(1, a.years_on_stack ?? 4));
  const toolsN = Math.min(7, Math.max(0, a.workflow_tools ?? 5));
  const location = a.location || "us";
  const language = a.language || "en";
  const track = ["active", "winding", "defunct"].includes(a.track) ? a.track : "active";
  const emp = empScore(employees);
  const hist = yrScore(years);
  const flow = flowScore(toolsN);
  const geo = location === "us" && language === "en" ? 1 : location !== "other" && language === "en" ? 0.85 : 0.7;
  const mult = emp * hist * flow * geo;
  const mid = BASES[track] * mult;
  const low = Math.min(3000000, Math.max(40000, mid * 1.2));
  const high = Math.min(3000000, mid * 3.0);
  return {
    low: Math.round(low), high: Math.round(high), multiplier: Number(mult.toFixed(2)),
    scores: { employee: Number(emp.toFixed(2)), history: Number(hist.toFixed(2)), workflow: flow, geo },
    inputs: { employees, years_on_stack: years, workflow_tools: toolsN, location, language, track },
    benchmark: 300000, currency: "USD", note: "Indicative only. Final quote on the partner site. Avg from audit to payment: 60 days.",
  };
}

const PROGRAMS = [
  { name: "micro1", band: "$100k - $3M+", model: "Licensing partnership (active, winding, defunct)", speed: "~60 days audit to payment" },
  { name: "BizBuyData (Mode)", band: "$100k - $5M + 20% annual refresh", model: "Direct buyer, no broker fee", speed: "~3 months" },
  { name: "Polyshares", band: "$100k - $2M+", model: "Direct data lab, no commission", speed: "Offer in 1-2 weeks, pay net 30-60" },
  { name: "SourceX", band: "Quoted after free fit check", model: "Fit check then introductions", speed: "~20 minute assessment" },
  { name: "Pangea", band: "$100/M source, $40/M git history", model: "Code, games and data licensing, recurring", speed: "Paid within 15 days of buyer payment" },
];

const CHECKLIST = [
  "Inventory record categories, counts and date ranges (no raw exports yet)",
  "Confirm the legal right-holder can approve the deal",
  "Request de-identification standards and raw-file deletion terms in writing",
  "Compare at least two routes before signing",
  "Create a partner account to get a formal quote",
];
const GUARANTEES = [
  "Low-lift, non-dilutive return: outsourced pipeline, no equity given up",
  "Records anonymization: third-party de-identification to ISO standards, raw files erased within 7 days",
  "Non-exclusive licensing: 12 to 24 month terms, zero perpetual lock-in",
  "Retain ownership of sources: 100% of your data stays yours",
];

/* ---------------------------------------------------- site tools */
const tools = {
  calculate_valuation: {
    effect: "read", rpc: true,
    title: "Estimate a data licensing range",
    description: "Runs the site's own valuation formula and returns an indicative low-high range in USD.",
    input_schema: {
      type: "object",
      properties: {
        employees: { type: "integer", minimum: 1, maximum: 150 },
        years_on_stack: { type: "integer", minimum: 1, maximum: 10 },
        workflow_tools: { type: "integer", minimum: 0, maximum: 7 },
        location: { type: "string", enum: ["us", "uk_eu", "other"] },
        language: { type: "string", enum: ["en", "other"] },
        track: { type: "string", enum: ["active", "winding", "defunct"] },
      },
    },
    handler: (args) => computeValuation(args || {}),
  },
  get_program_comparison: {
    effect: "read", rpc: true,
    title: "Compare the licensing programs",
    description: "The five published programs with advertised bands, model and speed.",
    input_schema: { type: "object", properties: {} },
    handler: () => ({ programs: PROGRAMS, note: "Published promotional ranges, not guaranteed offers." }),
  },
  get_seller_checklist: {
    effect: "read", rpc: true,
    title: "Get the seller action checklist",
    description: "Five-step seller checklist plus the four program guarantees.",
    input_schema: { type: "object", properties: {} },
    handler: () => ({ checklist: CHECKLIST, guarantees: GUARANTEES }),
  },
  open_partner_signup: {
    effect: "write", rpc: true,
    title: "Open the partner signup",
    description: "Opens the micro1 partner registration in a new tab so the visitor can get a formal quote.",
    input_schema: { type: "object", properties: {} },
    handler: () => {
      const w = window.open(PARTNER_URL, "_blank", "noopener,noreferrer");
      return { opened: Boolean(w), url: PARTNER_URL };
    },
  },
};

/* ---------------------------------------------------- agent implementation */
function parseRequest(text) {
  const t = String(text || "");
  const lower = t.toLowerCase();
  const nums = (t.match(/\d+/g) || []).map(Number);
  const employees = nums.find((n) => n >= 1 && n <= 150) ?? 75;
  const years = nums.filter((n) => n !== employees).find((n) => n >= 1 && n <= 10) ?? 4;
  let workflow = 5;
  if (/code|git|repo|sdlc|developer/i.test(lower)) workflow = 5;
  if (/cad|bim|engineering|manufactur/i.test(lower)) workflow = 4;
  let location = "us";
  if (/uk|europe|germany|france|netherlands|ireland/i.test(lower)) location = "uk_eu";
  if (/india|japan|brazil|other|international/i.test(lower)) location = "other";
  let track = "active";
  if (/defunct|closed|liquidat|insolven|bankrupt/i.test(lower)) track = "defunct";
  else if (/wind|shut|closing/i.test(lower)) track = "winding";
  return { employees, years_on_stack: years, workflow_tools: workflow, location, language: "en", track };
}

const agentImpl = {
  valuation_advisor: {
    prompt: (input) => String(input?.request || ""),
    deterministic: (input) => {
      const req = String(input?.request || "");
      const lower = req.toLowerCase();
      if (/program|broker|compare|merc|micro1|polyshares|pangea|sourcex|bizbuy|platform/i.test(lower)) {
        return {
          answer: "Five published routes: micro1 ($100k-$3M+, partnership, ~60 days), BizBuyData ($100k-$5M + 20% annual refresh, direct buyer, ~3 months), Polyshares ($100k-$2M+, offer in 1-2 weeks, no fee), SourceX (free ~20 minute fit check, then introductions), Pangea (code and games: $100/M source tokens, $40/M git history, paid within 15 days of buyer payment). All bands are promotional, not offers. Ask me for a valuation range, or approve opening the partner signup for a formal quote.",
        };
      }
      if (/checklist|steps|how do i|prepare|start|first/i.test(lower) && !/\d/.test(lower)) {
        return {
          answer: "Seller checklist: 1) inventory record categories, counts and date ranges (no raw exports yet), 2) confirm the legal right-holder can approve, 3) require de-identification standards and 7-day raw-file deletion in writing, 4) compare at least two routes before signing, 5) create a partner account for a formal quote. Guarantees: non-dilutive, ISO anonymization, non-exclusive 12-24 months, you retain ownership of sources.",
        };
      }
      const v = computeValuation(parseRequest(req));
      return {
        answer: `Indicative range ${fmt(v.low)} to ${fmt(v.high)} (multiplier ${v.multiplier}, anchored on the $300,000 benchmark). That uses ${v.inputs.employees} employees, ${v.inputs.years_on_stack} years on the stack, ${v.inputs.workflow_tools} interconnected tools, location ${v.inputs.location}, status ${v.inputs.track}. Indicative only: the formal quote comes from the partner site, about 60 days from audit to payment. Want me to open the partner signup?`,
        low: v.low,
        high: v.high,
      };
    },
    normalize: (out) => (out && out.answer ? out : { answer: "Could not produce an answer. Try rephrasing." }),
  },
};

/* ---------------------------------------------------- runtime + UI */
const stream = createStream(document.getElementById("stream"));
const approve = createApproval();
const runtime = new AgentRuntime({
  site: "databrokers1", manifest, network, agentImpl, tools,
  settingsKey: "databrokers1_oaw", approve,
});
runtime.on((e) => stream.add(e));

createStatusPill(document.getElementById("pill"), runtime);
const settings = createSettings({ runtime });
document.getElementById("settingsBtn").addEventListener("click", () => settings.open());

const inspector = createInspector({
  getEntries: () => [{
    label: "This site",
    url: new URL("agent-manifest.json", location.href).href,
    manifest, network, cors: "*",
  }],
});
document.getElementById("manifestBtn").addEventListener("click", () => inspector.open());

/* ask form */
const form = document.getElementById("askForm");
const askEl = document.getElementById("ask");
const runBtn = document.getElementById("runAsk");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const request = askEl.value.trim();
  if (!request) return;
  runBtn.disabled = true;
  runtime.emit({ type: "run_start", prompt: request });
  try {
    const out = await runtime.runAgent("valuation_advisor", { request });
    const summary = out && out.low
      ? `${fmt(out.low)} - ${fmt(out.high)} (indicative)`
      : String(out?.answer || "Done").slice(0, 140);
    runtime.emit({ type: "run_end", ok: true, summary });
  } catch (err) {
    runtime.emit({ type: "run_end", ok: false, error: `${err.code || "ERROR"}: ${err.message}` });
  } finally {
    runBtn.disabled = false;
    askEl.focus();
  }
});

/* example prompts */
for (const ex of [
  "What is 75 employees on a 4 year stack worth?",
  "Compare the licensing programs",
  "What is the seller checklist?",
  "We are a defunct company in Germany, 100 employees",
]) {
  document.getElementById("examples").append(
    Object.assign(document.createElement("button"), {
      className: "oaw-btn small",
      type: "button",
      textContent: ex,
      onclick: () => { askEl.value = ex; askEl.focus(); },
    })
  );
}

/* interop surface for other agentic sites */
exposeGlobal({
  manifest,
  run: (prompt) => runtime.runAgent("valuation_advisor", { request: String(prompt || "") }),
  callTool: (name, args) => runtime.callTool(String(name), args || {}, { origin: location.origin }),
  getState: () => ({ manifest, network, provider: runtime.describeProvider().label, stats: runtime.stats }),
});
