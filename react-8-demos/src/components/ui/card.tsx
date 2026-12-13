import * as React from "react";

export function Card({ className = "", style, children }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={`rounded-xl border shadow-sm ${className}`} style={style}>
      {children}
    </div>
  );
}

export function CardContent({ className = "", style, children }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={`p-6 ${className}`} style={style}>
      {children}
    </div>
  );
}
