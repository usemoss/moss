import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const extensionRoot = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const lockPath = path.join(extensionRoot, "package-lock.json");
const lock = JSON.parse(readFileSync(lockPath, "utf8"));
const mossCoreVersion =
  lock.packages?.["node_modules/@moss-js/moss-core"]?.version ??
  JSON.parse(readFileSync(path.join(extensionRoot, "package.json"), "utf8")).dependencies[
    "@moss-js/moss"
  ]?.replace(/^\^/, "");

if (!mossCoreVersion) {
  throw new Error("Could not resolve @moss-js/moss-core version for packaging");
}

const platformPackages = [
  "@moss-js/moss-core-darwin-arm64",
  "@moss-js/moss-core-darwin-x64",
  "@moss-js/moss-core-linux-arm64-gnu",
  "@moss-js/moss-core-linux-x64-gnu",
  "@moss-js/moss-core-win32-x64-msvc",
];

const specs = platformPackages.map((pkg) => `${pkg}@${mossCoreVersion}`).join(" ");

console.log(`Installing Moss native binaries for all platforms (${mossCoreVersion})…`);
execSync(`npm install --no-save --force ${specs}`, {
  cwd: extensionRoot,
  stdio: "inherit",
});
