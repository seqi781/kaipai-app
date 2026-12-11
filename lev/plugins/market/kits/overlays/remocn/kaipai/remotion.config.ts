// 开拍: the templates live in the remocn checkout one folder up and import each other the way remocn's own
// tsconfig "paths" say; the bundler doesn't read those, so they become webpack aliases here. Packages come from
// this folder's node_modules (also when it is a working copy elsewhere: node_modules is a link to it).
import fs from "node:fs";
import path from "node:path";
import { Config } from "@remotion/cli/config";

const modules = fs.realpathSync(path.join(process.cwd(), "node_modules"));
const remocn = path.dirname(path.dirname(modules));
const tsconfig = JSON.parse(
  fs.readFileSync(path.join(remocn, "tsconfig.json"), "utf8").replace(/^\s*\/\/.*$/gm, ""),
);
const paths = Object.entries<string[]>(tsconfig.compilerOptions?.paths ?? {});
const alias: Record<string, string> = {};
// exact names first, then "x/*" → "y/*" as prefixes, then "x/*" → "y/*/z" spelled out per folder; "@/*" last
for (const [key, [target]] of paths) {
  if (!key.includes("*")) alias[`${key}$`] = path.join(remocn, target);
}
for (const [key, [target]] of paths) {
  if (!key.endsWith("/*") || key === "@/*") continue;
  const [before, after] = target.split("*");
  if (!after) {
    alias[key.slice(0, -2)] = path.join(remocn, before);
    continue;
  }
  const dir = path.join(remocn, before);
  for (const d of fs.existsSync(dir) ? fs.readdirSync(dir) : []) {
    const file = path.join(dir, d, after);
    if (fs.existsSync(file) && !alias[`${key.slice(0, -1)}${d}$`]) alias[`${key.slice(0, -1)}${d}$`] = file;
  }
}
alias["@"] = remocn;

Config.overrideWebpackConfig((config) => ({
  ...config,
  resolve: {
    ...config.resolve,
    alias: { ...(config.resolve?.alias ?? {}), ...alias },
    modules: [modules, "node_modules"],
  },
}));
Config.setEntryPoint("src/index.ts");
