import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ArrowRight,
  ArrowLeft,
  Download,
  Search,
  RefreshCw,
  LogOut,
} from "lucide-react";
import Landing, { Logo, Theme } from "../components/Landing";
import "./style.css";
async function api(path, data) {
  const file = data instanceof File;
  const response = await fetch(
    "/api/" + path,
    data === undefined
      ? {}
      : {
          method: "POST",
          headers: {
            "Content-Type": file ? "application/pdf" : "application/json",
            "X-Rice": "1",
          },
          body: file ? data : JSON.stringify(data),
        },
  );
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    const e = new Error(
      result?.detail || "Request failed. Check the service and try again.",
    );
    e.status = response.status;
    throw e;
  }
  return result;
}
const values = (e) => Object.fromEntries(new FormData(e.currentTarget));
const when = (s) =>
  new Date(s).toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short",
  }) + " IST";
function Input({ label, name, type = "text", ...props }) {
  return (
    <label>
      {label}
      <input name={name} type={type} required {...props} />
    </label>
  );
}
function Password() {
  return (
    <Input
      label="Password"
      type="password"
      name="password"
      minLength={12}
      maxLength={200}
    />
  );
}
function Submit({ children }) {
  return (
    <button className="primary">
      {children}
      <ArrowRight />
    </button>
  );
}
function Empty({ children }) {
  return <p className="empty">{children}</p>;
}
function Plan({ data, save, plan = {}, passage }) {
  const editing = !!passage;
  function submit(e) {
    e.preventDefault();
    const {
      decision,
      reason,
      due,
      priority,
      control,
      policy,
      citation,
      ...rest
    } = values(e);
    const p = {
      ...rest,
      control: control ? +control : null,
      policy: policy ? +policy : null,
      citation: passage?.id || plan.citation,
    };
    save(
      editing
        ? p
        : {
            decision,
            reason,
            due: due || null,
            priority,
            plan: decision === "approve" ? p : null,
          },
    );
  }
  return (
    <form className="stack" onSubmit={submit}>
      <label>
        Verbatim source excerpt
        <textarea
          required
          minLength={20}
          name="quote"
          defaultValue={plan.quote || passage?.body}
        />
      </label>
      <Input
        name="timing"
        label="Regulatory timing · quote exactly"
        defaultValue={plan.timing || "Not Specified"}
      />
      {Object.entries({
        obligation: "Obligation",
        impact: "Potential impact",
        action: "Remediation plan",
        requirement: "Required evidence",
      }).map(([k, label]) => (
        <label key={k}>
          {label}
          <textarea name={k} required minLength={3} defaultValue={plan[k]} />
        </label>
      ))}
      <label>
        Control and owner
        <select name="control" defaultValue={plan.control || ""}>
          <option value="">Unmapped</option>
          {data.controls.map((c) => (
            <option value={c.id} key={c.id}>
              {c.name} · {c.owner} / {c.product} / {c.process} / {c.system}
            </option>
          ))}
        </select>
      </label>
      <Input
        label="Policy passage ID (optional)"
        type="number"
        name="policy"
        min="1"
        required={false}
        defaultValue={plan.policy}
      />
      {!editing && (
        <>
          <label>
            Decision
            <select name="decision">
              <option value="escalate">Escalate</option>
              <option value="reject">Reject draft</option>
              <option value="approve">Approve plan and create task</option>
            </select>
          </label>
          <Input
            label="Internal due date (required for approval)"
            type="date"
            name="due"
            required={false}
          />
          <label>
            Priority
            <select name="priority">
              <option>medium</option>
              <option>high</option>
              <option>low</option>
            </select>
          </label>
          <Input name="reason" label="Decision rationale" minLength={3} />
        </>
      )}
      <Submit>{editing ? "Submit draft" : "Record decision"}</Submit>
    </form>
  );
}
function Citation({ item, open }) {
  return (
    <>
      <button className="link" onClick={() => open(item.doc)}>
        #{item.doc} · {item.reference || item.title} ·{" "}
        {item.format === "pdf" ? "p. " + item.page : "HTML"} · passage{" "}
        {item.citation || item.id}
      </button>
      <blockquote>{item.quote || item.body}</blockquote>
    </>
  );
}
function Sources({ data, run, send, can, open, doc, setTab }) {
  const [hits, setHits] = useState(null);
  const [draft, setDraft] = useState(null);
  const [filter, setFilter] = useState("");
  const selected = data.documents.find((d) => d.id === doc?.id);
  const matches = data.documents.filter((d) =>
    [d.title, d.reference, d.agency]
      .join(" ")
      .toLowerCase()
      .includes(filter.toLowerCase()),
  );
  function search(e) {
    e.preventDefault();
    const { q } = values(e);
    run(async () =>
      setHits(
        await api(
          "search?q=" +
            encodeURIComponent(q) +
            (selected ? "&doc=" + selected.id : ""),
        ),
      ),
    );
  }
  return (
    <>
      {!selected && can && (
        <details className="box">
          <summary>Import a circular or internal policy</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              send("import", values(e), "Source indexed", open);
            }}
          >
            <Input name="url" label="Official RBI or SEBI URL" type="url" />
            <Submit>Import URL</Submit>
          </form>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const { file, ...fields } = values(e);
              if (!fields.prior) delete fields.prior;
              send(
                "documents?" + new URLSearchParams(fields),
                file,
                "PDF indexed",
                open,
              );
            }}
          >
            <Input name="title" label="Document title" />
            <label>
              Document type
              <select name="agency">
                <option>RBI</option>
                <option>SEBI</option>
                <option value="Internal">Internal policy / SOP</option>
              </select>
            </label>
            <label>
              Replaces
              <select name="prior">
                <option value="">New document</option>
                {data.documents
                  .filter((d) => d.latest && !d.origin)
                  .map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.title}
                    </option>
                  ))}
              </select>
            </label>
            <Input
              name="file"
              type="file"
              accept="application/pdf"
              label="PDF · up to 15 MiB"
            />
            <Submit>Upload PDF</Submit>
          </form>
        </details>
      )}
      {selected && (
        <div className="box">
          <button className="link" onClick={() => open(null)}>
            <ArrowLeft /> All documents
          </button>
          <h2>{selected.title}</h2>
          <p>
            #{selected.id} · {selected.reference || selected.agency} ·{" "}
            {selected.issued || "Issue date unconfirmed"} ·{" "}
            {selected.origin ? "Official link" : "User upload"} ·{" "}
            {selected.latest ? "Latest indexed" : "Prior version"}
          </p>
          <small>SHA-256 {selected.hash}</small>
          {selected.ocr !== "[]" && (
            <p>
              OCR pages {selected.ocr} · check the original before relying on
              extracted text.
            </p>
          )}
          <div className="actions">
            <a
              className="button"
              href={"/api/download/documents/" + selected.id}
            >
              <Download /> Original {selected.format.toUpperCase()}
            </a>
            {selected.origin && (
              <a
                target="_blank"
                rel="noreferrer"
                className="button"
                href={selected.origin}
              >
                Regulator page ↗
              </a>
            )}
          </div>
          <label>
            Compare with another version or publication
            <select
              value={doc.base || ""}
              onChange={(e) => open(doc.id, e.target.value)}
            >
              <option value="">Select baseline</option>
              {data.documents
                .filter((d) => d.id !== doc.id && d.agency === selected.agency)
                .map((d) => (
                  <option key={d.id} value={d.id}>
                    #{d.id} {d.title}
                  </option>
                ))}
            </select>
          </label>
          {doc.base && (
            <details open>
              <summary>Text changes from #{doc.base}</summary>
              <pre>{doc.diff.join("\n") || "No text differences"}</pre>
            </details>
          )}
          {selected.latest === 1 &&
            selected.kind === "circular" &&
            can &&
            (data.ai ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  send(
                    "analyze/" + doc.id,
                    values(e),
                    (r) =>
                      r.created.length +
                      " new drafts from " +
                      r.passages +
                      " retrieved passages. " +
                      r.needs_review +
                      " unsupported results withheld. Verify coverage manually.",
                    () => setTab("Review"),
                  );
                }}
              >
                <Input
                  label={
                    "Analysis focus · selected excerpts go to the model" +
                    (data.internal ? " with internal context" : "")
                  }
                  name="focus"
                  defaultValue="Mandatory obligations, required actions and effective dates"
                />
                <Submit>Analyze</Submit>
              </form>
            ) : (
              <p>
                Model access is unconfigured. You can draft a finding directly
                from a passage.
              </p>
            ))}
        </div>
      )}
      <form className="bar" onSubmit={search}>
        <Input
          name="q"
          label={
            selected
              ? "Search this document"
              : "Search current circulars and policies"
          }
          minLength={3}
        />
        <button className="primary">
          <Search />
          Search
        </button>
        {hits && (
          <button type="button" onClick={() => setHits(null)}>
            Clear
          </button>
        )}
      </form>
      {hits || doc ? (
        <>
          {(hits || doc.passages).length === 0 && (
            <Empty>No passages matched.</Empty>
          )}
          {(hits || doc.passages).map((p) => {
            const item = hits
              ? p
              : {
                  ...p,
                  doc: doc.id,
                  format: selected.format,
                  title: selected.title,
                  kind: selected.kind,
                  reference: selected.reference,
                };
            return (
              <article className="box" key={p.id}>
                <Citation item={item} open={open} />
                {can && item.kind === "circular" && (
                  <>
                    <button
                      onClick={() => setDraft(draft === p.id ? null : p.id)}
                    >
                      {draft === p.id ? "Cancel" : "Draft finding"}
                    </button>
                    {draft === p.id && (
                      <Plan
                        data={data}
                        passage={p}
                        save={(v) =>
                          send("findings", v, "Draft recorded", () =>
                            setTab("Review"),
                          )
                        }
                      />
                    )}
                  </>
                )}
              </article>
            );
          })}
        </>
      ) : (
        <>
          <Input
            name="filter"
            label="Filter by title, reference or regulator"
            type="search"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          />
          {!matches.length && (
            <Empty>
              No documents here yet. Check monitoring or import a source.
            </Empty>
          )}
          {matches.map((d) => (
            <button key={d.id} className="document" onClick={() => open(d.id)}>
              <small>
                {d.agency} / {d.id}
              </small>
              <span>
                {d.title}
                <small>
                  {d.reference} {d.issued}{" "}
                  {!d.latest
                    ? " · Previous version"
                    : d.previous
                      ? " · Revised"
                      : ""}
                </small>
              </span>
              <ArrowRight />
            </button>
          ))}
        </>
      )}
    </>
  );
}
function Finding({ item: f, data, open }) {
  const c = data.controls.find((c) => c.id === f.control);
  return (
    <>
      <small>
        Finding #{f.id} · {f.model || f.author} ·{" "}
        {f.status.replaceAll("_", " ")}{" "}
        {!f.latest ? "· Earlier source version" : ""}
      </small>
      <h3>{f.obligation === f.quote ? f.title : f.obligation}</h3>
      <Citation item={f} open={open} />
      <dl>
        {Object.entries({
          "Regulatory timing": f.timing,
          Impact: f.impact,
          Control: c
            ? [c.name, c.product, c.process, c.system, c.owner].join(" / ")
            : "Needs mapping",
          Plan: f.action,
          Evidence: f.requirement,
        }).map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
      {f.policy && (
        <>
          <button className="link" onClick={() => open(f.policy_doc)}>
            Policy #{f.policy_doc} · p. {f.policy_page} · passage {f.policy}
          </button>
          <blockquote>{f.policy_text}</blockquote>
        </>
      )}
    </>
  );
}

function Workspace({ data, refresh, run, signout }) {
  const [tab, switchTab] = useState("Overview"),
    [doc, setDoc] = useState(null),
    [audit, setAudit] = useState([]);
  const { role, name } = data.user,
    can = ["admin", "analyst"].includes(role);
  const pages = [
    "Overview",
    "Documents",
    ...(role === "owner" ? [] : ["Review"]),
    "Tasks",
    "Controls",
    ...(role === "owner" ? [] : ["Audit"]),
  ];
  const outstanding = data.tasks.filter((t) => t.status !== "CLOSED");
  const queue = data.findings.filter((f) => f.status !== "APPROVED");
  function setTab(t) {
    setDoc(null);
    switchTab(t);
    window.scrollTo(0, 0);
    if (t === "Audit") run(async () => setAudit(await api("audit")));
  }
  function open(id, base) {
    if (!id) {
      setTab("Documents");
      return;
    }
    return run(async () => {
      const r = await api("documents/" + id + (base ? "?compare=" + base : ""));
      setDoc({ id, ...r });
      switchTab("Documents");
      window.scrollTo(0, 0);
    });
  }
  function send(path, v, message, done) {
    run(async () => {
      const r = await api(path, v);
      await refresh();
      if (done) await done(r);
      return typeof message === "function" ? message(r) : message;
    });
  }
  return (
    <div className="frame workspace">
      <header>
        <Logo />
        <div className="row">
          <small>
            {name} / {role}
          </small>
          <Theme />
          <button onClick={signout} aria-label="Sign out">
            <LogOut />
          </button>
        </div>
      </header>
      <nav>
        {pages.map((t) => (
          <button
            className={t === tab ? "primary" : ""}
            key={t}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </nav>
      <section className="desk">
        <div className="between">
          <h1>{tab}</h1>
          <button
            onClick={() =>
              run(async () => {
                await refresh();
                if (tab === "Audit") setTab(tab);
                return "Refreshed";
              })
            }
          >
            <RefreshCw /> Refresh
          </button>
        </div>
        {tab === "Overview" && (
          <>
            <div className="stats">
              {[
                [
                  "Documents",
                  data.documents.filter((d) => d.latest).length,
                  "Documents",
                ],
                ...(role === "owner"
                  ? []
                  : [["Awaiting resolution", queue.length, "Review"]]),
                ["Open tasks", outstanding.length, "Tasks"],
                [
                  "Overdue",
                  outstanding.filter((t) => t.overdue).length,
                  "Tasks",
                ],
              ].map(([label, value, t]) => (
                <button key={label} onClick={() => setTab(t)}>
                  <small>{label}</small>
                  {value}
                </button>
              ))}
            </div>
            <article className="box">
              <div className="between">
                <h3>Publication monitoring</h3>
                {can && (
                  <button
                    disabled={data.syncing}
                    onClick={() =>
                      send(
                        "sync",
                        {},
                        "Sync requested. Refresh to check progress.",
                      )
                    }
                  >
                    Check now
                  </button>
                )}
              </div>
              <p>
                {data.monitored} sources tracked ·{" "}
                {data.syncing
                  ? "Checking sources…"
                  : data.schedule
                    ? "Automatic checks every 15 minutes"
                    : "Automatic checks off"}
              </p>
              {["RBI", "SEBI"].map((a) => {
                let f = data.feeds.find((f) => f.agency === a);
                return (
                  <p key={a}>
                    <b>{a}</b> ·{" "}
                    {f
                      ? when(f.checked) + " · " + (f.error || "Listing read")
                      : "Awaiting first check"}
                  </p>
                );
              })}
              {!!data.errors.length && (
                <details>
                  <summary>{data.errors.length} source errors</summary>
                  {data.errors.map((e) => (
                    <p key={e.url}>
                      <a href={e.url}>{e.title}</a> · {e.error}
                    </p>
                  ))}
                </details>
              )}
            </article>
            <h3>Recent documents</h3>
            {data.documents.length === 0 && (
              <Empty>There are no indexed documents yet.</Empty>
            )}
            {data.documents.slice(0, 5).map((d) => (
              <button
                className="document"
                key={d.id}
                onClick={() => open(d.id)}
              >
                <small>{d.agency}</small>
                {d.title}
                <ArrowRight />
              </button>
            ))}
          </>
        )}
        {tab === "Documents" && (
          <Sources
            key={(doc?.id || "list") + "-" + doc?.base}
            {...{ data, run, send, can, open, doc, setTab }}
          />
        )}
        {tab === "Review" && (
          <>
            <p>
              Check each interpretation and its citations. Rejection leaves the
              issue open. Approval creates an owner task.
            </p>
            {!data.findings.length && (
              <Empty>No drafts. Open a circular in Documents to begin.</Empty>
            )}
            {data.findings.map((f) => (
              <article key={f.id + f.status} className="box">
                <Finding item={f} {...{ data, open }} />
                {role === "reviewer" && f.status !== "APPROVED" && (
                  <details>
                    <summary>Edit and review</summary>
                    <Plan
                      data={data}
                      plan={f}
                      save={(v) =>
                        send("reviews/" + f.id, v, "Decision recorded")
                      }
                    />
                  </details>
                )}
              </article>
            ))}
          </>
        )}
        {tab === "Tasks" && (
          <>
            {!data.tasks.length && (
              <Empty>No assigned remediation tasks.</Empty>
            )}
            {data.tasks.map((t) => {
              const files = data.evidence.filter((e) => e.task === t.id);
              return (
                <article className="box" key={t.id + t.status}>
                  <p>
                    <b>
                      #{t.id} · {t.owner} · Due {t.due} · {t.priority}
                    </b>{" "}
                    · {t.status.replaceAll("_", " ")}{" "}
                    {t.overdue && t.status !== "CLOSED"
                      ? " / OVERDUE · ESCALATED"
                      : ""}
                  </p>
                  <Finding
                    item={data.findings.find((f) => f.id === t.finding)}
                    {...{ data, open }}
                  />
                  {files.map((file) => (
                    <p key={file.id}>
                      <a
                        className="link"
                        href={"/api/download/evidence/" + file.id}
                      >
                        #{file.id} {file.name} · {when(file.at)}
                      </a>
                      <small>{file.hash}</small>
                      {file.feedback && (
                        <span>
                          {file.reviewer} · {file.decision} — {file.feedback}
                        </span>
                      )}
                    </p>
                  ))}
                  {role === "owner" && t.status === "IN_PROGRESS" && (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        const { file } = values(e);
                        send(
                          "tasks/" +
                            t.id +
                            "/evidence?name=" +
                            encodeURIComponent(file.name),
                          file,
                          "Evidence submitted",
                        );
                      }}
                    >
                      <Input
                        type="file"
                        label="Evidence PDF"
                        accept="application/pdf"
                        name="file"
                      />
                      <Submit>Submit</Submit>
                    </form>
                  )}
                  {role === "reviewer" && t.status === "EVIDENCE_SUBMITTED" && (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        send(
                          "tasks/" + t.id + "/review",
                          { ...values(e), evidence: files[0].id },
                          "Evidence decision recorded",
                        );
                      }}
                    >
                      <label>
                        Latest evidence #{files[0].id}
                        <select name="decision">
                          <option value="return">Return for correction</option>
                          <option value="validate">Validate and close</option>
                        </select>
                      </label>
                      <Input name="reason" label="Rationale" />
                      <Submit>Record decision</Submit>
                    </form>
                  )}
                </article>
              );
            })}
          </>
        )}
        {tab === "Controls" && (
          <>
            {role === "admin" && (
              <>
                <details className="box">
                  <summary>Manage accounts</summary>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const form = e.currentTarget;
                      send("users", values(e), "Account created", () =>
                        form.reset(),
                      );
                    }}
                  >
                    <Input
                      label="Username · lowercase"
                      name="name"
                      pattern="[a-z0-9][a-z0-9_.@\-]{1,79}"
                    />
                    <Password />
                    <label>
                      Role
                      <select name="role">
                        {["owner", "analyst", "reviewer", "admin"].map((r) => (
                          <option key={r}>{r}</option>
                        ))}
                      </select>
                    </label>
                    <Submit>Add account</Submit>
                  </form>
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      const form = e.currentTarget;
                      const { name, password } = values(e);
                      send(
                        "users/" + name + "/reset",
                        { password },
                        "Password reset and sessions revoked",
                        () => form.reset(),
                      );
                    }}
                  >
                    <label>
                      Account
                      <select name="name">
                        {data.users.map((u) => (
                          <option key={u.name} value={u.name}>
                            {u.name} · {u.role}
                          </option>
                        ))}
                      </select>
                    </label>
                    <Password />
                    <Submit>Reset password</Submit>
                  </form>
                </details>
                <details className="box">
                  <summary>Register control</summary>
                  <form
                    className="stack"
                    onSubmit={(e) => {
                      e.preventDefault();
                      let form = e.currentTarget;
                      send("controls", values(e), "Control registered", () =>
                        form.reset(),
                      );
                    }}
                  >
                    {[
                      "name",
                      "product",
                      "process",
                      "system",
                      "description",
                    ].map((k) => (
                      <Input key={k} label={k} name={k} minLength={3} />
                    ))}
                    <label>
                      Assigned owner
                      <select name="owner" required>
                        <option value="">Select owner account</option>
                        {data.users
                          .filter((u) => u.role === "owner")
                          .map((u) => (
                            <option key={u.name}>{u.name}</option>
                          ))}
                      </select>
                    </label>
                    <Submit>Save control</Submit>
                  </form>
                </details>
              </>
            )}
            {!data.controls.length && (
              <Empty>
                No controls registered. An administrator can add owner accounts
                and controls here.
              </Empty>
            )}
            {data.controls.map((c) => (
              <article className="box" key={c.id}>
                <small>
                  #{c.id} · {c.owner}
                </small>
                <h3>{c.name}</h3>
                <p>{[c.product, c.process, c.system].join(" / ")}</p>
                {c.description}
              </article>
            ))}
          </>
        )}
        {tab === "Audit" && (
          <>
            {audit.map((a) => (
              <details className="box" key={a.id}>
                <summary>
                  #{a.id} · {a.actor} / {a.event} / {a.target} · {when(a.at)}
                </summary>
                <pre>{JSON.stringify(JSON.parse(a.details), null, 2)}</pre>
                <small>SHA-256 {a.hash}</small>
                <small>Previous {a.previous}</small>
              </details>
            ))}
            {!!audit.length && audit.length % 100 === 0 && (
              <button
                onClick={() =>
                  run(async () =>
                    setAudit([
                      ...audit,
                      ...(await api("audit?before=" + audit.at(-1).id)),
                    ]),
                  )
                }
              >
                Earlier events
              </button>
            )}
          </>
        )}
      </section>
    </div>
  );
}
function App() {
  const [hash, setHash] = useState(location.hash),
    [data, setData] = useState(),
    [busy, setBusy] = useState(false),
    [notice, tell] = useState("");
  async function refresh() {
    setData(await api("workspace"));
  }
  async function run(fn) {
    setBusy(true);
    tell("");
    try {
      const message = await fn();
      if (typeof message === "string") tell(message);
    } catch (e) {
      if (e.status === 401) setData(null);
      tell(e.message);
    } finally {
      setBusy(false);
    }
  }
  useEffect(() => {
    const change = () => {
      setHash(location.hash);
      tell("");
    };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  useEffect(() => {
    if (hash === "#workspace") {
      window.scrollTo(0, 0);
      run(async () => {
        try {
          await refresh();
        } catch (e) {
          if (e.status === 401) setData(null);
          else throw e;
        }
      });
    } else document.getElementById(hash.slice(1))?.scrollIntoView();
  }, [hash]);
  useEffect(() => {
    if (!data?.syncing || hash !== "#workspace") return;
    const poll = setInterval(
      () => refresh().catch(() => clearInterval(poll)),
      8000,
    );
    return () => clearInterval(poll);
  }, [data?.syncing, hash]);
  if (hash !== "#workspace") return <Landing />;
  return (
    <>
      {busy && <aside role="status">Working…</aside>}
      {notice && (
        <aside role="alert" onClick={() => tell("")}>
          {notice} ×
        </aside>
      )}
      {data ? (
        <Workspace
          {...{ data, refresh, run }}
          signout={() =>
            run(async () => {
              await api("logout", {});
              setData(null);
            })
          }
        />
      ) : (
        <div className="frame login">
          <header>
            <Logo />
            <Theme />
          </header>
          <form
            className="stack"
            onSubmit={(e) => {
              e.preventDefault();
              const v = values(e);
              run(async () => {
                await api("login", v);
                await refresh();
              });
            }}
          >
            <span className="eyebrow">Authorized access</span>
            <h1>Sign in</h1>
            <Input name="name" label="Username" autoComplete="username" />
            <Password />
            <Submit>Open workspace</Submit>
            <a className="link" href="#home">
              Back to home
            </a>
          </form>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
