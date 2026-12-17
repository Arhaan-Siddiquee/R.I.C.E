import { useRef, useEffect, useState } from "react";
import {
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

function Arc() {
  const ref = useRef(null);
  useEffect(() => {
    const c = ref.current,
      ctx = c.getContext("2d");
    // Seeded, oblique halftone screen. Draw only on resize or theme changes.
    function paint() {
      const w = c.clientWidth,
        h = c.clientHeight,
        d = Math.min(devicePixelRatio, 2);
      c.width = w * d;
      c.height = h * d;
      ctx.scale(d, d);
      let seed = 19380;
      function random() {
        seed = (seed * 16807) % 2147483647;
        return seed / 2147483647;
      }
      const step = Math.max(3, w / 284);
      ctx.fillStyle = getComputedStyle(c).color;
      for (let i = -8; i < w / step + 8; i++)
        for (let j = -8; j < h / step + 8; j++) {
          const x = (i + ((j * 0.48) % 1)) * step,
            y = j * step;
          const a = (x - w * 0.49) / (w * 0.377),
            b = (y - h * 1.2 + a * 28) / (h * 0.91);
          const r = Math.sqrt(a * a + b * b),
            theta = Math.atan2(a, -b);
          const spread = 0.17 + 0.085 * Math.sin(3 * theta - 0.4);
          const noise = (random() - 0.5) * 0.26;
          const dist = (r - 1 + noise) / spread;
          const tone =
            Math.exp(-dist * dist * 0.72) * (0.81 + 0.19 * Math.cos(6 * theta));
          const size =
            (tone * (0.68 + random() * 0.4) +
              0.19 * Math.exp(-dist * dist * 0.25) * random()) *
            step;
          if (size < 0.35) continue;
          ctx.beginPath();
          ctx.ellipse(x, y, size * 0.63, size * 1.45, 0.65, 0, Math.PI * 2);
          ctx.fill();
        }
    }
    let resize = new ResizeObserver(paint);
    resize.observe(c);
    let theme = new MutationObserver(paint);
    theme.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["data-theme"],
    });
    return () => {
      resize.disconnect();
      theme.disconnect();
    };
  }, []);
  return <canvas aria-hidden="true" ref={ref} />;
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
          <div className="kicker">
            <b>IN</b> Regulatory change impact agent
          </div>
          <h1>
            From circular to
            <br />
            <span>accountable action.</span>
          </h1>
          <p>
            Trace RBI and SEBI requirements to internal controls, assign owners
            and verify evidence in one workspace.
          </p>
          <div className="row">
            <a className="button primary" href="#workspace">
              Open workspace <ArrowRight />
            </a>
            <a className="button" href="#workflow">
              How it works <ArrowDown />
            </a>
          </div>
          <div className="art">
            <Arc />
          </div>
          <div className="ticks" aria-hidden="true">
            <span>FIG. 01</span>
            <span>R.I.C.E. &nbsp; / &nbsp; IN</span>
          </div>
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
              A source for every decision.
              <br />
              <span>An owner for every action.</span>
            </h2>
          </div>
          <div className="trio">
            {steps.map(([Icon, n, title, body]) => (
              <article key={n}>
                <small>STEP / {n}</small>
                <Icon size={55} strokeWidth={1.25} />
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
