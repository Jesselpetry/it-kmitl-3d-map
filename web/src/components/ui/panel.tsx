import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * Standardized Floating Panel System
 * Shared across Left Side Panel, Top-Right Toolbar, Bottom-Right Location Panel,
 * and Bottom-Center Walk Panel for uniform border, radius, surface, and minimal elevation.
 */

function Panel({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      data-slot="panel"
      className={cn(
        "rounded-xl border border-border bg-surface/95 text-foreground shadow-panel backdrop-blur-sm",
        className
      )}
      {...props}
    />
  );
}

function PanelHeader({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      data-slot="panel-header"
      className={cn(
        "flex items-center justify-between gap-3 border-b border-border-subtle px-4 py-3",
        className
      )}
      {...props}
    />
  );
}

function PanelTitle({
  className,
  ...props
}: React.HTMLAttributes<HTMLHeadingElement>) {
  return (
    <h2
      data-slot="panel-title"
      className={cn(
        "text-sm font-semibold leading-snug text-foreground",
        className
      )}
      {...props}
    />
  );
}

function PanelSubtitle({
  className,
  ...props
}: React.HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p
      data-slot="panel-subtitle"
      className={cn(
        "text-xs leading-normal text-muted-foreground",
        className
      )}
      {...props}
    />
  );
}

function PanelSection({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      data-slot="panel-section"
      className={cn("px-4 py-3", className)}
      {...props}
    />
  );
}

function PanelFooter({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      data-slot="panel-footer"
      className={cn(
        "flex items-center justify-between gap-2 border-t border-border-subtle px-4 py-3",
        className
      )}
      {...props}
    />
  );
}

export {
  Panel,
  PanelHeader,
  PanelTitle,
  PanelSubtitle,
  PanelSection,
  PanelFooter,
};
