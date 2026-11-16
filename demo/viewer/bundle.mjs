import { readFile } from "node:fs/promises";
import { build } from "esbuild";

const dependencies = ["@mkkellogg/gaussian-splats-3d", "three"];
const licenses = await Promise.all(dependencies.map(
    name => readFile(new URL(`node_modules/${name}/LICENSE`, import.meta.url), "utf8")
));
await build({
    entryPoints: ["viewer.js"],
    bundle: true,
    minify: true,
    format: "iife",
    legalComments: "inline",
    banner: { js: `/*\n${licenses.join("\n\n")}\n*/` },
    outfile: "viewer.bundle.js",
});
