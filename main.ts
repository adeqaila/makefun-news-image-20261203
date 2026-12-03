// The World in One Day — entrypoint.
// Publishes the pre-rendered broadsheet (entry.png) to the harness output dir.
import { copyFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const sourceImage = path.join(scriptDir, "entry.png");

function resolveOutputDir(): string {
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  return fromEnv !== undefined && fromEnv !== "" ? fromEnv : "/output";
}

async function publishImage(): Promise<void> {
  const dir = resolveOutputDir();
  await mkdir(dir, { recursive: true });
  await copyFile(sourceImage, path.join(dir, "entry.png"));
}

publishImage().catch((problem: unknown) => {
  const detail = problem instanceof Error ? problem.message : String(problem);
  console.error(`failed to publish entry.png: ${detail}`);
  process.exit(1);
});
