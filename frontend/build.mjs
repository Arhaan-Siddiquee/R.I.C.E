import { build } from "esbuild";
import { rmSync, mkdirSync, copyFileSync } from "node:fs";
rmSync("dist", { recursive: true, force: true });
mkdirSync("dist");
for (const name of ["index.html", "theme.js"])
  copyFileSync(name, "dist/" + name);
await build({
  entryPoints: ["app/main.jsx"],
  bundle: true,
  minify: true,
  jsx: "automatic",
  target: "es2020",
  loader: { ".woff2": "file" },
  outfile: "dist/rice.js",
  logLevel: "info",
});
