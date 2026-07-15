import * as React from "react";
import { cn } from "@/lib/utils";

export const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "w-full rounded-lg border border-surface-3 bg-surface-0 px-3 py-2 text-sm text-ink-0 placeholder:text-ink-3 focus:outline-none focus:ring-2 focus:ring-hava-500 focus:border-transparent transition-shadow",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";
