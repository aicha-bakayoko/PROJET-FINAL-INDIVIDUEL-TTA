"use client";

import { useState } from "react";
import { Check, ChevronsUpDown, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@/components/ui/command";
import { cn } from "@/lib/utils";
import type { Entity, Lang } from "@/lib/types";
import { entityName } from "@/lib/i18n";

interface Props {
  countries: Entity[];
  value: string[];
  onChange: (value: string[]) => void;
  lang: Lang;
  max?: number;
  placeholder: string;
}

export function CountryMultiSelect({ countries, value, onChange, lang, max = 8, placeholder }: Props) {
  const [open, setOpen] = useState(false);
  const byKey = new Map(countries.map((c) => [c.key, c]));

  function toggle(key: string) {
    if (value.includes(key)) {
      onChange(value.filter((k) => k !== key));
    } else if (value.length < max) {
      onChange([...value, key]);
    }
  }

  return (
    <div className="flex flex-col gap-2">
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger
          render={
            <Button variant="outline" aria-expanded={open} className="w-full justify-between font-normal">
              <span className="text-muted-foreground">{placeholder}</span>
              <ChevronsUpDown className="size-4 opacity-50" />
            </Button>
          }
        />
        <PopoverContent className="w-64 p-0" align="start">
          <Command>
            <CommandInput placeholder={placeholder} />
            <CommandList>
              <CommandEmpty>—</CommandEmpty>
              <CommandGroup>
                {countries.map((c) => {
                  const selected = value.includes(c.key);
                  const disabled = !selected && value.length >= max;
                  return (
                    <CommandItem
                      key={c.key}
                      value={entityName(c, lang)}
                      onSelect={() => !disabled && toggle(c.key)}
                      className={cn(disabled && "pointer-events-none opacity-40")}
                    >
                      <Check className={cn("size-4", selected ? "opacity-100" : "opacity-0")} />
                      {entityName(c, lang)}
                    </CommandItem>
                  );
                })}
              </CommandGroup>
            </CommandList>
          </Command>
        </PopoverContent>
      </Popover>
      <div className="flex flex-wrap gap-1.5">
        {value.map((key) => {
          const c = byKey.get(key);
          if (!c) return null;
          return (
            <Badge key={key} variant="secondary" className="gap-1 bg-primary text-primary-foreground pr-1">
              {entityName(c, lang)}
              <button onClick={() => toggle(key)} className="rounded-full hover:bg-white/20 p-0.5">
                <X className="size-3" />
              </button>
            </Badge>
          );
        })}
      </div>
    </div>
  );
}
