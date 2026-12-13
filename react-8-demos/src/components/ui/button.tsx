import * as React from "react";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "outline" | "ghost";
  size?: "default" | "sm" | "lg";
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className = "", variant = "default", size = "default", ...props }, ref) => {
    const base =
      "inline-flex items-center justify-center font-medium transition focus-visible:outline-none focus-visible:ring-2 disabled:opacity-50 cursor-pointer";
    const variants: Record<string, string> = {
      default: "bg-slate-900 text-white hover:opacity-90",
      outline: "border bg-transparent hover:bg-white/10",
      ghost: "bg-transparent hover:bg-white/10",
    };
    const sizes: Record<string, string> = {
      default: "px-4 py-2 text-sm rounded-md",
      sm: "px-3 py-1.5 text-xs rounded-md",
      lg: "px-6 py-3 text-base rounded-md",
    };
    return (
      <button
        ref={ref}
        className={`${base} ${variants[variant]} ${sizes[size]} ${className}`}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";
