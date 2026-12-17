import { useRef, useEffect, useState } from "react";
import {
  Pause,
  Play,
  ArrowUpRight,
  ArrowDown,
  ArrowRight,
  ScanText,
  GitCompareArrows,
  ShieldCheck,
  Sun,
  Moon,
  Landmark,
  ChartNoAxesCombined,
} from "lucide-react";

export function Theme() {
  const [dark, set] = useState(
    document.documentElement.dataset.theme === "dark",
  );
  function toggle() {
    const apply = () => {
      const t = dark ? "light" : "dark";
      document.documentElement.dataset.theme = t;
      localStorage.setItem("rice.theme", t);
      set(!dark);
    };
    if (
      document.startViewTransition &&
      !matchMedia("(prefers-reduced-motion:reduce)").matches
    ) {
      const change = document.startViewTransition(apply);
      change.ready.catch(() => apply());
    } else apply();
  }
  return (
    <button
      className="switch"
      aria-label={dark ? "Use light theme" : "Use dark theme"}
      aria-pressed={dark}
      onClick={toggle}
    >
      <Sun size={15} />
      <Moon size={15} />
      <i />
    </button>
  );
}
export function Logo() {
  return (
    <a className="logo" href="#home">
      <svg viewBox="0 0 36 36" width="33" height="33" aria-hidden="true">
        <path
          fill="currentColor"
          d="M1 30 15 6h7L8 30zm10 0L25 6h7L18 30zm10 0 7-12 7 12Z"
        />
      </svg>
      R.I.C.E.
    </a>
  );
}

const stages = [
  ["Source", "Read the circular and locate the exact clause."],
  ["Impact", "Match the clause to an internal control."],
  ["Evidence", "Check proof of completion against the plan."],
];

function Paper({ index }) {
  return (
    <g transform="matrix(.88 .44 -.88 .44 260 0)">
      <rect width="240" height="240" y="6" fill="currentColor" />
      <rect
        width="240"
        height="240"
        fill="var(--bg)"
        stroke="currentColor"
        strokeWidth="2"
      />
      <rect
        x="7"
        y="7"
        width="226"
        height="226"
        fill="none"
        stroke="currentColor"
        strokeWidth=".6"
      />
      {index === 0 ? (
        <>
          <text
            x="18"
            y="34"
            fontSize="19"
            letterSpacing="-1"
            fontWeight="800"
            fill="currentColor"
          >
            R.I.C.E.
          </text>
          <path d="M18 44H222 M18 200H222" stroke="currentColor" />
          <g transform="translate(120 122)">
            <g
              className="rosette"
              stroke="currentColor"
              strokeWidth="1"
              fill="none"
            >
              {Array.from({ length: 64 }, (_, i) => (
                <ellipse
                  key={i}
                  transform={"rotate(" + i * 5.625 + ")"}
                  cy="-38"
                  rx="21"
                  ry="50"
                />
              ))}
            </g>
            <circle r="24" fill="var(--accent)" />
            <path d="M-11 0h22M0 -11v22" stroke="white" strokeWidth="3" />
          </g>
          <path
            d="M183 22h39m-39 6h39m-39 6h39M18 215h60"
            stroke="currentColor"
            strokeWidth="2"
          />
          {Array.from({ length: 24 }, (_, i) => (
            <path
              key={i}
              d={"M" + (150 + i * 3) + " 207v17"}
              stroke="currentColor"
              strokeWidth={i % 3 === 0 ? 2.7 : 1}
            />
          ))}
          <g className="beam">
            <rect
              x="-7"
              width="254"
              height="23"
              fill="var(--accent)"
              opacity=".19"
            />
            <path d="M-12 23H252" stroke="var(--accent)" strokeWidth="3" />
          </g>
        </>
      ) : index === 1 ? (
        <>
          {Array.from({ length: 12 }, (_, i) => (
            <path
              key={i}
              d={"M20 " + (21 + i * 17) + "h" + (i % 3 === 0 ? 145 : 200)}
              stroke={i === 10 || i === 4 ? "var(--accent)" : "currentColor"}
              className={i === 10 || i === 4 ? "marked" : undefined}
              strokeWidth={i === 10 || i === 4 ? 10 : 3}
            />
          ))}
        </>
      ) : (
        <>
          <rect x="15" y="15" width="210" height="210" fill="url(#hatch)" />
          <path
            d="M25 210h190V38"
            stroke="currentColor"
            strokeWidth="3"
            fill="none"
          />
          <circle
            cx="120"
            cy="120"
            r="62"
            fill="var(--bg)"
            stroke="currentColor"
            strokeWidth="3"
          />
          <circle
            cx="120"
            cy="120"
            r="53"
            fill="none"
            stroke="var(--accent)"
            strokeWidth="4"
          />
          <path
            className="signed"
            d="M90 119l21 21 40-45"
            stroke="var(--accent)"
            strokeWidth="10"
            fill="none"
          />
          {[35, 75, 115, 155, 195].map((x) => (
            <circle key={x} cx={x} cy="210" r="8" fill="var(--accent)" />
          ))}
        </>
      )}
    </g>
  );
}
function Plate() {
  const [active, select] = useState(0);
  const [paused, pause] = useState(
    () => matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const plate = useRef(null);
  useEffect(() => {
    const el = plate.current;
    const observer = new IntersectionObserver(([e]) =>
      el.classList.toggle("offstage", !e.isIntersecting),
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  function move(e) {
    if (
      paused ||
      e.pointerType !== "mouse" ||
      matchMedia("(prefers-reduced-motion:reduce)").matches
    )
      return;
    const box = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty(
      "--tilt",
      ((e.clientX - box.left) / box.width - 0.5) * 16 + "deg",
    );
    e.currentTarget.style.setProperty(
      "--pitch",
      (0.5 - (e.clientY - box.top) / box.height) * 15 + "deg",
    );
  }
  return (
    <div ref={plate} className={"plate" + (paused ? " paused" : "")}>
      <div className="plateHead">
        <small>
          Fig. 0{active + 1} &nbsp; / &nbsp; {stages[active][0]}
        </small>
        <button
          aria-label={paused ? "Play animation" : "Pause animation"}
          onClick={() => pause(!paused)}
        >
          {paused ? <Play /> : <Pause />}
        </button>
      </div>
      <button
        className="diagram"
        aria-label="Inspect next document layer"
        onPointerMove={move}
        onPointerLeave={(e) => {
          e.currentTarget.style.removeProperty("--tilt");
          e.currentTarget.style.removeProperty("--pitch");
        }}
        onClick={() => select((active + 1) % 3)}
      >
        <svg viewBox="0 0 520 425" aria-hidden="true">
          <defs>
            <pattern
              id="hatch"
              width="5"
              height="5"
              patternUnits="userSpaceOnUse"
            >
              <path d="M0 0V5" stroke="currentColor" strokeWidth="3" />
            </pattern>
          </defs>
          <path
            d="M260 0V425M0 213H520M48 85V329M472 85V329"
            stroke="var(--fade)"
            strokeDasharray="3 6"
            opacity=".75"
          />
          <g className="float">
            {[2, 1, 0].map((i) => (
              <g
                key={i}
                className={active === i ? "leaf selected" : "leaf"}
                style={{
                  transform:
                    "translateY(" +
                    (20 + i * 87 + (i < active ? -42 : 0)) +
                    "px)",
                  opacity: i < active ? 0.073 : 1,
                }}
              >
                <Paper index={i} />
              </g>
            ))}
          </g>
          <g
            className="locator"
            style={{ transform: "translateY(" + (130 + active * 87) + "px)" }}
          >
            <path d="M466 0h45" stroke="var(--accent)" strokeWidth="2" />
            <circle cx="466" r="6" fill="var(--accent)" />
          </g>
        </svg>
      </button>
      <div className="layers">
        {stages.map(([name], i) => (
          <button
            key={name}
            aria-pressed={i === active}
            onClick={() => select(i)}
          >
            <span>0{i + 1}</span>
            {name}
          </button>
        ))}
      </div>
      <p aria-live="polite">
        <span key={active}>{stages[active][1]}</span>
      </p>
    </div>
  );
}
const steps = [
  [
    ScanText,
    "01",
    "Monitor circulars",
    "Follow official publications or import a PDF. Open any indexed passage beside its original document.",
  ],
  [
    GitCompareArrows,
    "02",
    "Assess the impact",
    "Compare revisions and trace proposed actions to a clause, internal policy and named control owner.",
  ],
  [
    ShieldCheck,
    "03",
    "Verify the work",
    "Review the plan, track overdue tasks and validate the owner’s evidence before closing the task.",
  ],
];
export default function Landing() {
  return (
    <div className="frame" id="home">
      <header>
        <Logo />
        <nav>
          <a href="#workflow">Workflow</a>
          <a href="#sources">Sources</a>
          <a href="#governance">Governance</a>
        </nav>
        <div className="row">
          <Theme />
          <a className="button small" href="#workspace">
            Sign in <ArrowUpRight />
          </a>
        </div>
      </header>
      <main>
        <section className="hero">
          <div className="lead">
            <div className="kicker">
              <b>IN</b> Regulatory change impact agent
            </div>
            <h1>
              Trace the rule.
              <br />
              <span>See the impact.</span>
            </h1>
            <p>
              Connect RBI and SEBI circulars to the controls they affect. Assign
              owners and review evidence against the original clause.
            </p>
            <div className="row">
              <a className="button primary" href="#workspace">
                Open workspace <ArrowRight />
              </a>
              <a className="button" href="#workflow">
                How it works <ArrowDown />
              </a>
            </div>
          </div>
          <Plate />
        </section>
        <div className="stripe" />
        <section id="sources">
          <span className="eyebrow">Official sources</span>
          <a
            href="https://www.rbi.org.in/Scripts/NotificationUser.aspx"
            target="_blank"
            rel="noreferrer"
          >
            <Landmark /> <b>RBI</b> Notifications <ArrowUpRight />
          </a>
          <a
            href="https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=7&smid=0"
            target="_blank"
            rel="noreferrer"
          >
            <ChartNoAxesCombined /> <b>SEBI</b> Circulars <ArrowUpRight />
          </a>
        </section>
        <section id="workflow">
          <div className="intro">
            <span className="eyebrow">The workflow</span>
            <h2>
              Follow a clause
              <br />
              <span>from publication to proof.</span>
            </h2>
          </div>
          <div className="trio">
            {steps.map(([Icon, n, title, body]) => (
              <article key={n} tabIndex={0}>
                <small>STEP / {n}</small>
                <div className="seal" aria-hidden="true">
                  <svg viewBox="0 0 176 118">
                    {Array.from({ length: 17 }, (_, j) => (
                      <g key={j} style={{ "--angle": (j - 8) * 3 + "deg" }}>
                        {n === "01" ? (
                          <rect x="51" y="14" width="74" height="90" />
                        ) : n === "02" ? (
                          <ellipse cx="88" cy="59" rx="69" ry="26" />
                        ) : (
                          <path d="M88 8L144 59L88 110L32 59Z" />
                        )}
                      </g>
                    ))}
                  </svg>
                  <Icon size={24} />
                </div>
                <h3>{title}</h3>
                <p>{body}</p>
              </article>
            ))}
          </div>
        </section>
        <section className="intro" id="governance">
          <span className="eyebrow">Governance</span>
          <h2>Review stays with your team.</h2>
          <p>
            AI drafts require an independent reviewer. Rejected plans stay
            visible, and late tasks remain open until a reviewer accepts
            evidence. The audit log records each decision.
          </p>
          <a href="#workspace" className="button primary">
            Sign in <ArrowUpRight />
          </a>
        </section>
      </main>
      <footer>
        <Logo />
        <small>
          Decision support only. Verify interpretations against official
          publications.
        </small>
      </footer>
    </div>
  );
}
