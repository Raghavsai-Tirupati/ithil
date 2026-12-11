// Vercel serverless function behind the "Start a pilot" form (/request).
// Sends each request to the team's inbox through Resend.
//
// Set these in Vercel → Project → Settings → Environment Variables:
//   RESEND_API_KEY  Resend API key with sending access
//   LEAD_TO         where requests go, comma-separated (e.g. founders' inboxes)
//   LEAD_FROM       verified sender, e.g. "Ithil Labs <pilots@ithillabs.com>"
//                   (ithillabs.com must be verified in Resend first)

const LIMITS = { name: 120, email: 200, company: 160, workload: 4000, task: 80, model: 80, spend: 80 };

const esc = (s) =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

module.exports = async (req, res) => {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Method not allowed" });
  }

  const body = typeof req.body === "string" ? safeParse(req.body) : req.body || {};
  const field = (k) => (typeof body[k] === "string" ? body[k].trim().slice(0, LIMITS[k]) : "");
  const data = { name: field("name"), email: field("email"), company: field("company"), workload: field("workload"),
                 task: field("task"), model: field("model"), spend: field("spend") };
  // Without JavaScript the "Other" text arrives in its own field
  for (const k of ["task", "model"]) {
    const other = typeof body[k + "_other"] === "string" ? body[k + "_other"].trim().slice(0, 60) : "";
    if (data[k] === "Other" && other) data[k] = `Other: ${other}`;
  }

  // Honeypot: bots fill the hidden "website" field. Pretend success.
  if (typeof body.website === "string" && body.website.trim()) return res.status(200).json({ ok: true });

  if (!data.name || !data.company || !/^\S+@\S+\.\S+$/.test(data.email)) {
    return res.status(400).json({ error: "Name, a valid email and company are required." });
  }

  const { RESEND_API_KEY, LEAD_TO, LEAD_FROM } = process.env;
  if (!RESEND_API_KEY || !LEAD_TO || !LEAD_FROM) {
    console.error("pilot form: missing RESEND_API_KEY, LEAD_TO or LEAD_FROM");
    return res.status(503).json({ error: "Form is not configured." });
  }

  const text = [
    `Name: ${data.name}`,
    `Email: ${data.email}`,
    `Company: ${data.company}`,
    "",
    `Task: ${data.task || "(not given)"}`,
    `Current model: ${data.model || "(not given)"}`,
    `Monthly spend: ${data.spend || "(not given)"}`,
    "",
    "Anything else:",
    data.workload || "(not provided)",
  ].join("\n");

  const html = `<p><strong>Name:</strong> ${esc(data.name)}<br><strong>Email:</strong> ${esc(data.email)}<br><strong>Company:</strong> ${esc(data.company)}</p>
<p><strong>Task:</strong> ${esc(data.task || "(not given)")}<br><strong>Current model:</strong> ${esc(data.model || "(not given)")}<br><strong>Monthly spend:</strong> ${esc(data.spend || "(not given)")}</p>
<p><strong>Anything else:</strong></p><p style="white-space:pre-wrap">${esc(data.workload || "(not provided)")}</p>`;

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${RESEND_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: LEAD_FROM,
        to: LEAD_TO.split(",").map((s) => s.trim()).filter(Boolean),
        reply_to: data.email,
        subject: `Pilot request: ${data.company}${data.task ? ` · ${data.task}` : ""}${data.spend ? ` · ${data.spend}/mo` : ""}`.replace(/[\r\n]/g, " "),
        text,
        html,
      }),
    });
    if (!r.ok) {
      console.error("pilot form: Resend error", r.status, await r.text());
      return res.status(502).json({ error: "Could not send." });
    }
    return res.status(200).json({ ok: true });
  } catch (err) {
    console.error("pilot form: request failed", err);
    return res.status(502).json({ error: "Could not send." });
  }
};

function safeParse(s) {
  try {
    return JSON.parse(s);
  } catch {
    return {};
  }
}
