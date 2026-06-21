"use client";

import { useStore } from "@/lib/store";
import { BLOCK_LABELS, BlockType } from "@/lib/template";

const BLOCK_TYPES: BlockType[] = [
  "word",
  "translation",
  "type_input",
  "grammar",
  "examples",
  "image",
  "audio",
  "notes",
  "divider",
  "spacer",
  "custom_html",
];

const BLOCK_ICONS: Record<BlockType, string> = {
  word: "W",
  translation: "T",
  type_input: "⌨",
  grammar: "G",
  examples: "E",
  image: "🖼",
  audio: "♪",
  notes: "N",
  divider: "—",
  spacer: "⬜",
  custom_html: "</>",
};

export function BlockPalette() {
  const addBlock = useStore((s) => s.addBlock);

  return (
    <div className="flex flex-col h-full overflow-y-auto">
      <p className="text-xs font-semibold uppercase tracking-widest text-gray-400 mb-2 px-1">
        Add Block
      </p>
      <div className="flex flex-col gap-1">
        {BLOCK_TYPES.map((type) => (
          <button
            key={type}
            onClick={() => addBlock(type)}
            className="flex items-center gap-2 px-2 py-1.5 rounded-md text-sm text-gray-200 hover:bg-gray-700 transition-colors text-left"
          >
            <span className="w-6 text-center text-gray-400 text-xs shrink-0">
              {BLOCK_ICONS[type]}
            </span>
            {BLOCK_LABELS[type]}
          </button>
        ))}
      </div>
    </div>
  );
}
