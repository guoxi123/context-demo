import { readFileSync } from "node:fs";
import config from "../commitlint.config.js";
const header = readFileSync(process.argv[2], "utf8").split("\n")[0];
const match = /^([a-z]+)\(([a-z]+)\)(!)?: (.+)$/.exec(header);
if (
  !match ||
  !config.types.includes(match[1]) ||
  !config.scopes.includes(match[2]) ||
  header.length > 72 ||
  header.endsWith(".")
) {
  process.stderr.write(
    "Use <type>(<scope>): <imperative summary>, at most 72 characters.\n",
  );
  process.exit(1);
}
