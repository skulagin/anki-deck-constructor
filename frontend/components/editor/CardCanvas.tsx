"use client";

import { useStore } from "@/lib/store";
import { Block, BLOCK_LABELS } from "@/lib/template";

function BlockRow({ block, isSelected }: { block: Block; isSelected: boolean }) {
  const { setSelectedBlockId, removeBlock, reorderBlocks, template, activeTab } = useStore(
    (s) => ({
      setSelectedBlockId: s.setSelectedBlockId,
      removeBlock: s.removeBlock,
      reorderBlocks: s.reorderBlocks,
      template: s.template,
      activeTab: s.activeTab,
    })
  );

  const blocks = template[activeTab];
  const index = blocks.findIndex((b) => b.id === block.id);

  return (
    <div
      onClick={() => setSelectedBlockId(isSelected ? null : block.id)}
      className={`flex items-center gap-2 px-3 py-2 rounded-md cursor-pointer border transition-colors ${
        isSelected
          ? "border-blue-500 bg-blue-950"
          : "border-gray-700 hover:border-gray-500 bg-gray-800"
      }`}
    >
      <span className="text-gray-500 text-xs select-none flex flex-col gap-0.5">
        <button
          onClick={(e) => {
            e.stopPropagation();
            if (index > 0) reorderBlocks(activeTab, index, index - 1);
          }}
          className="hover:text-gray-200 disabled:opacity-30"
          disabled={index === 0}
        >
          ▲
        </button>
        <button
          onClick={(e) => {
            e.stopPropagation();
            if (index < blocks.length - 1) reorderBlocks(activeTab, index, index + 1);
          }}
          className="hover:text-gray-200 disabled:opacity-30"
          disabled={index === blocks.length - 1}
        >
          ▼
        </button>
      </span>

      <div className="flex-1 min-w-0">
        <span className="text-sm text-gray-100 font-medium">{BLOCK_LABELS[block.type]}</span>
        {block.field && (
          <span className="ml-2 text-xs text-gray-500 font-mono">{`{{${block.field}}}`}</span>
        )}
      </div>

      <button
        onClick={(e) => {
          e.stopPropagation();
          removeBlock(block.id);
        }}
        className="text-gray-600 hover:text-red-400 text-xs px-1 transition-colors"
        title="Remove block"
      >
        ✕
      </button>
    </div>
  );
}

export function CardCanvas() {
  const { template, activeTab, setActiveTab, selectedBlockId, updateBlock, updateBlockStyle, updateCardStyles } =
    useStore((s) => ({
      template: s.template,
      activeTab: s.activeTab,
      setActiveTab: s.setActiveTab,
      selectedBlockId: s.selectedBlockId,
      updateBlock: s.updateBlock,
      updateBlockStyle: s.updateBlockStyle,
      updateCardStyles: s.updateCardStyles,
    }));

  const blocks = template[activeTab];
  const selectedBlock = blocks.find((b) => b.id === selectedBlockId) ?? null;

  return (
    <div className="flex flex-col h-full overflow-hidden">
      {/* Tabs */}
      <div className="flex gap-1 mb-3 border-b border-gray-700 pb-2">
        {(["front", "back"] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-1.5 rounded-t text-sm font-medium capitalize transition-colors ${
              activeTab === tab
                ? "bg-blue-600 text-white"
                : "text-gray-400 hover:text-gray-200"
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Block list */}
      <div className="flex-1 overflow-y-auto flex flex-col gap-2 pb-2">
        {blocks.length === 0 ? (
          <p className="text-gray-600 text-sm text-center pt-8">
            No blocks yet. Add one from the left panel.
          </p>
        ) : (
          blocks.map((block) => (
            <BlockRow key={block.id} block={block} isSelected={block.id === selectedBlockId} />
          ))
        )}
      </div>

      {/* Style panel for selected block */}
      {selectedBlock && (
        <div className="border-t border-gray-700 pt-3 mt-2 flex flex-col gap-2">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-400 mb-1">
            Block Styles — {BLOCK_LABELS[selectedBlock.type]}
          </p>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Field name</span>
              <input
                className="bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100 font-mono"
                value={selectedBlock.field ?? ""}
                onChange={(e) => updateBlock(selectedBlock.id, { field: e.target.value || undefined })}
              />
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Font size</span>
              <input
                className="bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100"
                placeholder="e.g. 1.5rem"
                value={selectedBlock.styles.fontSize ?? ""}
                onChange={(e) => updateBlockStyle(selectedBlock.id, { fontSize: e.target.value || undefined })}
              />
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Text color</span>
              <div className="flex gap-1 items-center">
                <input
                  type="color"
                  className="w-8 h-7 rounded border border-gray-600 bg-gray-800 cursor-pointer"
                  value={selectedBlock.styles.color ?? "#ffffff"}
                  onChange={(e) => updateBlockStyle(selectedBlock.id, { color: e.target.value })}
                />
                <input
                  className="flex-1 bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100 font-mono"
                  value={selectedBlock.styles.color ?? ""}
                  onChange={(e) => updateBlockStyle(selectedBlock.id, { color: e.target.value || undefined })}
                />
              </div>
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Padding</span>
              <input
                className="bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100"
                placeholder="e.g. 0.5rem"
                value={selectedBlock.styles.padding ?? ""}
                onChange={(e) => updateBlockStyle(selectedBlock.id, { padding: e.target.value || undefined })}
              />
            </label>
            <label className="flex flex-col gap-1 col-span-2">
              <span className="text-gray-400">Show only if field has content</span>
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={!!selectedBlock.conditionalField}
                  onChange={(e) =>
                    updateBlock(selectedBlock.id, {
                      conditionalField: e.target.checked ? selectedBlock.field : undefined,
                    })
                  }
                  className="accent-blue-500"
                />
                <span className="text-gray-400">
                  {selectedBlock.conditionalField
                    ? `Uses {{#${selectedBlock.conditionalField}}}`
                    : "Always shown"}
                </span>
              </div>
            </label>
          </div>
        </div>
      )}

      {/* Card-level styles */}
      {!selectedBlock && (
        <div className="border-t border-gray-700 pt-3 mt-2 flex flex-col gap-2">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-400 mb-1">
            Card Styles
          </p>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <label className="flex flex-col gap-1 col-span-2">
              <span className="text-gray-400">Background</span>
              <div className="flex gap-1 items-center">
                <input
                  type="color"
                  className="w-8 h-7 rounded border border-gray-600 bg-gray-800 cursor-pointer"
                  value={template.styles.background.startsWith("#") ? template.styles.background : "#ffffff"}
                  onChange={(e) => updateCardStyles({ background: e.target.value })}
                />
                <input
                  className="flex-1 bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100 font-mono"
                  value={template.styles.background}
                  onChange={(e) => updateCardStyles({ background: e.target.value })}
                />
              </div>
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Base text color</span>
              <div className="flex gap-1 items-center">
                <input
                  type="color"
                  className="w-8 h-7 rounded border border-gray-600 bg-gray-800 cursor-pointer"
                  value={template.styles.baseColor}
                  onChange={(e) => updateCardStyles({ baseColor: e.target.value })}
                />
              </div>
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-gray-400">Font family</span>
              <input
                className="bg-gray-800 border border-gray-600 rounded px-2 py-1 text-gray-100"
                value={template.styles.fontFamily}
                onChange={(e) => updateCardStyles({ fontFamily: e.target.value })}
              />
            </label>
          </div>
        </div>
      )}
    </div>
  );
}
