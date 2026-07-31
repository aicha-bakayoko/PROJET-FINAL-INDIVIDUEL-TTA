"use client";

import { Checkbox } from "@/components/ui/checkbox";

interface Item {
  key: string;
  label: string;
}

interface Props {
  items: Item[];
  selected: string[];
  onChange: (selected: string[]) => void;
  selectAllLabel: string;
  clearLabel: string;
}

export function CheckboxList({ items, selected, onChange, selectAllLabel, clearLabel }: Props) {
  const selectedSet = new Set(selected);

  function toggle(key: string) {
    onChange(selectedSet.has(key) ? selected.filter((k) => k !== key) : [...selected, key]);
  }

  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex gap-3 pb-1 text-xs">
        <button className="text-primary hover:underline" onClick={() => onChange(items.map((i) => i.key))}>
          {selectAllLabel}
        </button>
        <button className="text-muted-foreground hover:underline" onClick={() => onChange([])}>
          {clearLabel}
        </button>
      </div>
      <div className="flex max-h-48 flex-col gap-1 overflow-y-auto pr-1">
        {items.map((item) => (
          <label key={item.key} className="flex cursor-pointer items-center gap-2 rounded px-1 py-0.5 text-sm hover:bg-muted">
            <Checkbox checked={selectedSet.has(item.key)} onCheckedChange={() => toggle(item.key)} />
            {item.label}
          </label>
        ))}
      </div>
    </div>
  );
}
