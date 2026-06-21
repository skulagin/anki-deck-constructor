"use client";

import { useStore } from "@/lib/store";
import { serializeToAnkiHTML, extractFields } from "@/lib/template";

function parseWordInput(text: string, fields: string[]): Record<string, string>[] {
  return text
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      const parts = line.split(/[,\t]/).map((p) => p.trim());
      const obj: Record<string, string> = {};
      fields.forEach((field, i) => {
        obj[field] = parts[i] ?? "";
      });
      return obj;
    });
}

export function ContentPanel() {
  const { template, wordInput, isExporting, exportError, setWordInput, setIsExporting, setExportError } =
    useStore((s) => ({
      template: s.template,
      wordInput: s.wordInput,
      isExporting: s.isExporting,
      exportError: s.exportError,
      setWordInput: s.setWordInput,
      setIsExporting: s.setIsExporting,
      setExportError: s.setExportError,
    }));

  const fields = extractFields(template);
  const words = parseWordInput(wordInput, fields);
  const wordCount = words.length;

  async function handleExport() {
    if (wordCount === 0) {
      setExportError("Enter at least one word before exporting.");
      return;
    }
    setIsExporting(true);
    setExportError(null);

    try {
      const { front, back, css } = serializeToAnkiHTML(template);
      const payload = {
        template: {
          ...template,
          _front_html: front,
          _back_html: back,
          _css: css,
        },
        words,
      };

      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/export`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(`Export failed: ${res.status} — ${text}`);
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${template.name.toLowerCase().replace(/\s+/g, "_")}.apkg`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setExportError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsExporting(false);
    }
  }

  return (
    <div className="flex items-start gap-4 px-4 py-3 border-t border-gray-700 bg-gray-900">
      <div className="flex flex-col gap-1 flex-1 min-w-0">
        <div className="flex items-center gap-3 mb-1">
          <span className="text-xs font-semibold uppercase tracking-widest text-gray-400">
            Manual Input
          </span>
          <span className="text-xs text-gray-500">
            One entry per line. Columns: {fields.join(", ")} (comma or tab separated)
          </span>
        </div>
        <textarea
          className="w-full h-20 bg-gray-800 border border-gray-700 rounded px-3 py-2 text-sm text-gray-100 font-mono resize-none focus:outline-none focus:border-blue-500"
          placeholder={`${fields[0] ?? "word"}, ${fields[1] ?? "translation"}\na merge, to go\na vedea, to see`}
          value={wordInput}
          onChange={(e) => setWordInput(e.target.value)}
          spellCheck={false}
        />
        {exportError && (
          <p className="text-xs text-red-400 mt-1">{exportError}</p>
        )}
      </div>

      <div className="flex flex-col gap-2 shrink-0 items-end pt-5">
        <div className="text-xs text-gray-500">
          Words: <span className="text-gray-200 font-mono">{wordCount}</span>
        </div>
        <button
          onClick={handleExport}
          disabled={isExporting || wordCount === 0}
          className="px-4 py-2 rounded-md bg-green-600 hover:bg-green-500 disabled:opacity-40 disabled:cursor-not-allowed text-white text-sm font-medium transition-colors whitespace-nowrap"
        >
          {isExporting ? "Exporting…" : "Export .apkg"}
        </button>
      </div>
    </div>
  );
}
