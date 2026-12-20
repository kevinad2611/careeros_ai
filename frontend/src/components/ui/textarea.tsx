"use client";

import {
  forwardRef,
  useCallback,
  useEffect,
  useRef,
  type TextareaHTMLAttributes,
} from "react";
import { cn } from "@/lib/utils";

export interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  /** Automatically expand vertical height to fit all content without cramped inner scrollbars. */
  autoGrow?: boolean;
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, autoGrow = true, onChange, value, defaultValue, rows, ...props }, ref) => {
    const innerRef = useRef<HTMLTextAreaElement | null>(null);

    const assignRef = useCallback(
      (node: HTMLTextAreaElement | null) => {
        innerRef.current = node;
        if (typeof ref === "function") {
          ref(node);
        } else if (ref) {
          ref.current = node;
        }
      },
      [ref],
    );

    const syncHeight = useCallback(() => {
      if (!autoGrow) return;
      const el = innerRef.current;
      if (!el) return;
      el.style.height = "auto";
      const nextHeight = el.scrollHeight;
      if (nextHeight > 0) {
        // Add 2px buffer for borders so no vertical scrollbar ever appears
        el.style.height = `${nextHeight + 2}px`;
      }
    }, [autoGrow]);

    useEffect(() => {
      syncHeight();
    }, [value, defaultValue, syncHeight]);

    useEffect(() => {
      if (!autoGrow || typeof ResizeObserver === "undefined") return;
      const el = innerRef.current;
      if (!el) return;
      const observer = new ResizeObserver(() => {
        syncHeight();
      });
      observer.observe(el);
      return () => observer.disconnect();
    }, [autoGrow, syncHeight]);

    return (
      <textarea
        ref={assignRef}
        rows={rows ?? (autoGrow ? 3 : 4)}
        value={value}
        defaultValue={defaultValue}
        onChange={(e) => {
          onChange?.(e);
          syncHeight();
        }}
        className={cn(
          "flex min-h-[88px] w-full rounded-md border border-border bg-surface px-3 py-2 text-sm leading-relaxed text-foreground placeholder:text-text-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/40 disabled:cursor-not-allowed disabled:opacity-50",
          autoGrow && "resize-none overflow-hidden [field-sizing:content]",
          className,
        )}
        {...props}
      />
    );
  },
);
Textarea.displayName = "Textarea";
