import * as React from "react";

const AccordionContext = React.createContext<{ open: string | null; toggle: (v: string) => void }>({
  open: null,
  toggle: () => {},
});

const ItemContext = React.createContext<string>("");

export function Accordion({
  children,
}: {
  type?: "single" | "multiple";
  collapsible?: boolean;
  children: React.ReactNode;
}) {
  const [open, setOpen] = React.useState<string | null>(null);
  const toggle = (v: string) => setOpen((cur) => (cur === v ? null : v));
  return <AccordionContext.Provider value={{ open, toggle }}>{children}</AccordionContext.Provider>;
}

export function AccordionItem({ value, children }: { value: string; children: React.ReactNode }) {
  return (
    <ItemContext.Provider value={value}>
      <div className="border-b border-black/10 py-1">{children}</div>
    </ItemContext.Provider>
  );
}

export function AccordionTrigger({
  className = "",
  style,
  children,
}: {
  className?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}) {
  const { open, toggle } = React.useContext(AccordionContext);
  const val = React.useContext(ItemContext);
  const isOpen = open === val;
  return (
    <button
      type="button"
      onClick={() => toggle(val)}
      className={`flex w-full items-center justify-between py-4 text-left cursor-pointer ${className}`}
      style={style}
    >
      <span>{children}</span>
      <span className="ml-2 text-xs">{isOpen ? "−" : "+"}</span>
    </button>
  );
}

export function AccordionContent({
  className = "",
  style,
  children,
}: {
  className?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
}) {
  const { open } = React.useContext(AccordionContext);
  const val = React.useContext(ItemContext);
  if (open !== val) return null;
  return (
    <div className={`pb-4 text-sm leading-relaxed ${className}`} style={style}>
      {children}
    </div>
  );
}
