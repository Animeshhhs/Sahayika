import { cpSync, mkdirSync } from "node:fs";
import esbuild from "esbuild";

mkdirSync("dist", { recursive: true });

await esbuild.build({
  entryPoints: ["src/content.ts"],
  bundle: true,
  outfile: "dist/content.js",
  format: "iife",
  target: "chrome120",
});

cpSync("manifest.json", "dist/manifest.json");
console.log("Built extension/dist/");
