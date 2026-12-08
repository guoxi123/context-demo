import { execFileSync } from "node:child_process";
import { realpathSync } from "node:fs";
try {
  const repository = execFileSync("git", ["rev-parse", "--show-toplevel"], {
    encoding: "utf8",
  }).trim();
  if (realpathSync(repository) === realpathSync(process.cwd())) {
    execFileSync("git", ["config", "--local", "core.hooksPath", ".githooks"]);
  }
} catch {
  // Source archives without .git remain installable.
}
