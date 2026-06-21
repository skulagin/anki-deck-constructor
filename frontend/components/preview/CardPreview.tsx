"use client";

import { useState, useMemo } from "react";
import { useStore } from "@/lib/store";
import { serializeToAnkiHTML, extractFields, Block } from "@/lib/template";

const SAMPLE_DATA: Record<string, string> = {
  Word_RO: "a merge",
  Word_EN: "to go",
  Grammar: "verb, a merge (infinitive)\nPresent: eu merg, tu mergi, el/ea merge",
  Examples: "Eu merg la școală. → I go to school.\nEa merge repede. → She goes fast.",
  Image: "",
  Audio: "",
  Notes: "Common irregular verb. Often used with directional prepositions.",
  Word: "ephemeral",
  Translation: "lasting for a very short time",
};

function fillSampleData(html: string, fields: string[]): string {
  let result = html;
  for (const field of fields) {
    const sample = SAMPLE_DATA[field] ?? `[${field}]`;
    result = result.replace(new RegExp(`\\{\\{#${field}\\}\\}`, "g"), "");
    result = result.replace(new RegExp(`\\{\\{/${field}\\}\\}`, "g"), "");
    result = result.replace(new RegExp(`\\{\\{type:${field}\\}\\}`, "g"), `<input class="type-answer" placeholder="Type ${field}..." />`);
    result = result.replace(new RegExp(`\\{\\{${field}\\}\\}`, "g"), sample || `<span style="color:#6b7280">[${field}]</span>`);
  }
  result = result.replace(/\{\{FrontSide\}\}/g, "");
  return result;
}

type ViewMode = "desktop" | "mobile";
type ColorMode = "light" | "dark";

export function CardPreview() {
  const template = useStore((s) => s.template);
  const [flipped, setFlipped] = useState(false);
  const [viewMode, setViewMode] = useState<ViewMode>("desktop");
  const [colorMode, setColorMode] = useState<ColorMode>("light");

  const { front, back, css } = useMemo(() => serializeToAnkiHTML(template), [template]);
  const fields = useMemo(() => extractFields(template), [template]);

  const frontHtml = useMemo(() => fillSampleData(front, fields), [front, fields]);
  const backHtml = useMemo(() => fillSampleData(back, fields), [back, fields]);

  const nightClass = colorMode === "dark" ? "nightMode" : "";
  const nightBg = colorMode === "dark" ? template.styles.nightModeBackground : template.styles.background;

  const frameWidth = viewMode === "desktop" ? 460 : 375;
  const frameHeight = viewMode === "desktop" ? 320 : 500;

  function buildSrcdoc(html: string): string {
    return `<!DOCTYPE html>
<html class="${nightClass}">
<head>
<meta charset="utf-8"/>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: ${nightBg}; }
.type-answer { border: 1px solid #ccc; border-radius: 4px; padding: 4px 8px; font-size: 1rem; width: 100%; margin-top: 0.25rem; background: transparent; color: inherit; }
${css}
</style>
</head>
<body><div class="card">${html}</div></body>
</html>`;
  }

  return (
    <div className="flex flex-col h-full">
      {/* Controls */}
      <div className="flex flex-wrap gap-2 mb-3">
        <div className="flex rounded-md overflow-hidden border border-gray-700 text-xs">
          {(["desktop", "mobile"] as const).map((m) => (
            <button
              key={m}
              onClick={() => setViewMode(m)}
              className={`px-2 py-1 capitalize transition-colors ${
                viewMode === m ? "bg-gray-600 text-white" : "text-gray-400 hover:text-gray-200"
              }`}
            >
              {m}
            </button>
          ))}
        </div>
        <div className="flex rounded-md overflow-hidden border border-gray-700 text-xs">
          {(["light", "dark"] as const).map((m) => (
            <button
              key={m}
              onClick={() => setColorMode(m)}
              className={`px-2 py-1 capitalize transition-colors ${
                colorMode === m ? "bg-gray-600 text-white" : "text-gray-400 hover:text-gray-200"
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      {/* Card frame */}
      <div className="flex-1 flex flex-col items-center justify-start overflow-auto">
        <div
          className="relative border border-gray-600 rounded-lg overflow-hidden shadow-lg"
          style={{ width: frameWidth, minHeight: frameHeight }}
        >
          <div
            className="transition-all duration-300"
            style={{ perspective: "1000px" }}
          >
            <iframe
              key={`${flipped ? "back" : "front"}-${viewMode}-${colorMode}`}
              srcDoc={buildSrcdoc(flipped ? backHtml : frontHtml)}
              style={{ width: "100%", minHeight: frameHeight, border: "none", display: "block" }}
              title={flipped ? "Card Back" : "Card Front"}
              sandbox="allow-same-origin"
            />
          </div>
        </div>

        <button
          onClick={() => setFlipped((f) => !f)}
          className="mt-3 px-4 py-1.5 rounded-full bg-gray-700 hover:bg-gray-600 text-sm text-gray-200 transition-colors"
        >
          {flipped ? "← Show Front" : "Flip Card →"}
        </button>

        <p className="mt-1 text-xs text-gray-500">
          Showing {flipped ? "back" : "front"} with sample data
        </p>
      </div>
    </div>
  );
}
