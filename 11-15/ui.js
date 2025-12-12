let base = "";
const out = document.getElementById("out");
const baseUrlLabel = document.getElementById("base-url");

function setBase() {
  const val = document.getElementById("base").value.trim();
  base = val || "";
  baseUrlLabel.textContent = base || "/";
  log({ message: "Base URL updated", base: base || "same origin" });
}

function api(path) {
  return (base || "") + path;
}

async function request(path, opts = {}) {
  try {
    const res = await fetch(api(path), opts);
    const data = await res.json().catch(() => ({}));
    log({ status: res.status, data });
  } catch (e) {
    log({ error: e.toString() });
  }
}

function log(obj) {
  out.textContent = JSON.stringify(obj, null, 2);
}

// Actions
async function createTx() {
  const sender = document.getElementById("tx-sender").value.trim() || "alice";
  const recipient = document.getElementById("tx-recipient").value.trim() || "bob";
  const amount = parseFloat(document.getElementById("tx-amount").value) || 1;
  await request("/transactions/new", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sender, recipient, amount }),
  });
}

async function mine() {
  await request("/mine");
}

async function getChain() {
  await request("/chain");
}

async function getPending() {
  await request("/pending");
}

async function registerNodes() {
  const raw = document.getElementById("nodes-json").value;
  let nodes;
  try {
    nodes = JSON.parse(raw);
    if (!Array.isArray(nodes)) throw new Error("nodes must be array");
  } catch (e) {
    return log({ error: "JSON қате: " + e.toString() });
  }
  await request("/nodes/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nodes }),
  });
}

async function resolve() {
  await request("/nodes/resolve");
}

// init label
setBase();

