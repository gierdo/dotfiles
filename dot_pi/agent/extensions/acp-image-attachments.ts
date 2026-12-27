import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import type { ImageContent, TextContent } from "@earendil-works/pi-ai";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const MIME_EXTENSIONS: Record<string, string> = {
  "image/bmp": ".bmp",
  "image/gif": ".gif",
  "image/jpeg": ".jpg",
  "image/jpg": ".jpg",
  "image/png": ".png",
  "image/svg+xml": ".svg",
  "image/tiff": ".tiff",
  "image/webp": ".webp",
};

function extensionFor(mimeType: string): string {
  const normalized = mimeType.split(";", 1)[0].trim().toLowerCase();
  return MIME_EXTENSIONS[normalized] ?? ".img";
}

function safeSessionId(sessionId: string): string {
  return sessionId.replace(/[^A-Za-z0-9_-]/g, "_") || "ephemeral";
}

function isGenericAcpApi(api: string | undefined): boolean {
  const normalized = api?.toLowerCase();
  if (!normalized || normalized === "vibe-acp") return false;
  return normalized.split(/[-_.:]/).includes("acp");
}

async function saveImage(
  block: ImageContent,
  directory: string,
): Promise<TextContent> {
  const comma = block.data.indexOf(",");
  const base64 =
    block.data.startsWith("data:") && comma !== -1
      ? block.data.slice(comma + 1)
      : block.data;
  const bytes = Buffer.from(base64, "base64");
  if (bytes.length === 0) throw new Error("image data is empty");

  const hash = createHash("sha256").update(bytes).digest("hex");
  const path = join(directory, `${hash}${extensionFor(block.mimeType)}`);
  await mkdir(directory, { recursive: true, mode: 0o700 });
  await writeFile(path, bytes, { mode: 0o600 });

  return {
    type: "text",
    text: `[Image saved to \`${path}\`; binary image data omitted from the tool result.]`,
  };
}

export default function acpImageAttachments(pi: ExtensionAPI) {
  pi.on("tool_result", async (event, ctx) => {
    if (!isGenericAcpApi(ctx.model?.api)) return;
    if (!event.content.some((block) => block.type === "image")) return;

    const directory = join(
      ctx.sessionManager.getSessionDir(),
      "image-attachments",
      safeSessionId(ctx.sessionManager.getSessionId()),
    );
    const content: (TextContent | ImageContent)[] = [];

    for (const block of event.content) {
      if (block.type !== "image") {
        content.push(block);
        continue;
      }

      try {
        content.push(await saveImage(block, directory));
      } catch (error) {
        content.push(block, {
          type: "text",
          text: `[Image attachment failed to save: ${
            error instanceof Error ? error.message : String(error)
          }]`,
        });
      }
    }

    return { content };
  });
}
