"use client";

import { useStore } from "@/lib/store";
import { PRESETS } from "@/lib/template";
import { BlockPalette } from "@/components/builder/BlockPalette";
import { CardCanvas } from "@/components/editor/CardCanvas";
import { CardPreview } from "@/components/preview/CardPreview";
import { ContentPanel } from "@/components/content/ContentPanel";

export default function Home() {
  const { template, setTemplate } = useStore((s) => ({
    template: s.template,
    setTemplate: s.setTemplate,
  }));

  return (
    <div className="flex flex-col h-screen bg-gray-900 text-gray-100 overflow-hidden">
      {/* Header */}
      <header className="flex items-center gap-4 px-4 py-2 border-b border-gray-700 shrink-0">
        <h1 className="text-lg font-bold text-white tracking-tight">CardCraft</h1>
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-400">Template:</span>
          <select
            className="bg-gray-800 border border-gray-600 rounded px-2 py-1 text-sm text-gray-100 focus:outline-none focus:border-blue-500"
            value={template.id}
            onChange={(e) => {
              const preset = PRESETS.find((p) => p.id === e.target.value);
              if (preset) setTemplate(preset);
            }}
          >
            {PRESETS.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </div>
        <div className="flex-1" />
        <span className="text-xs text-gray-500 hidden sm:block">
          Phase 1 — skeleton
        </span>
      </header>

      {/* 3-panel main area */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left panel — block palette */}
        <aside className="w-52 shrink-0 border-r border-gray-700 px-3 py-3 overflow-y-auto bg-gray-900">
          <BlockPalette />
        </aside>

        {/* Center panel — card canvas + style controls */}
        <main className="flex-1 px-4 py-3 overflow-y-auto min-w-0">
          <CardCanvas />
        </main>

        {/* Right panel — live preview */}
        <aside className="w-96 shrink-0 border-l border-gray-700 px-4 py-3 overflow-y-auto bg-gray-900">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-400 mb-3">
            Preview
          </p>
          <CardPreview />
        </aside>
      </div>

      {/* Bottom bar — content input + export */}
      <ContentPanel />
    </div>
  );
}
