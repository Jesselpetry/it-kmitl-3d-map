"use client";

import { useMemo, useState } from "react";
import {
  Building2,
  Compass,
  Menu,
  PanelLeftClose,
  PanelLeftOpen,
  Search,
  Trees,
  UtensilsCrossed,
  X,
} from "lucide-react";
import {
  LOCATION_CATEGORIES,
  MAP_LOCATIONS,
  type LocationCategory,
} from "@/data/locations";
import { useMapStore } from "@/store/useMapStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Panel,
  PanelFooter,
  PanelHeader,
  PanelSection,
} from "@/components/ui/panel";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { CreditsDialog } from "./CreditsDialog";
import { cn } from "@/lib/utils";

function CategoryIcon({
  category,
  className,
}: {
  category: LocationCategory;
  className?: string;
}) {
  switch (category) {
    case "overview":
      return <Compass className={className} />;
    case "building":
      return <Building2 className={className} />;
    case "canteen":
      return <UtensilsCrossed className={className} />;
    case "campus":
      return <Trees className={className} />;
  }
}

function SidebarBody({
  onSelectComplete,
  onCloseDesktop,
  isMobile = false,
}: {
  onSelectComplete?: () => void;
  onCloseDesktop?: () => void;
  isMobile?: boolean;
}) {
  const [query, setQuery] = useState("");
  const activeLocationId = useMapStore((s) => s.activeLocationId);
  const selectLocation = useMapStore((s) => s.selectLocation);

  const grouped = useMemo(() => {
    const q = query.trim().toLowerCase();
    return LOCATION_CATEGORIES.map((cat) => {
      const items = MAP_LOCATIONS.filter((loc) => {
        if (loc.category !== cat.id) return false;
        if (!q) return true;
        return (
          loc.nameTh.toLowerCase().includes(q) ||
          loc.nameEn.toLowerCase().includes(q) ||
          loc.description.toLowerCase().includes(q)
        );
      });
      return { ...cat, items };
    }).filter((g) => g.items.length > 0);
  }, [query]);

  return (
    <div className="flex h-full flex-col">
      {/* Standardized Panel Title Section with Official IT KMITL Logo */}
      <PanelHeader className={cn(isMobile && "pr-12")}>
        <div className="flex min-w-0 items-center gap-3">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src="/images/it-kmitl-logo.svg"
            alt="IT KMITL"
            width={40}
            height={32}
            className="h-8 w-auto shrink-0"
          />
          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold leading-snug text-foreground">
              คณะเทคโนโลยีสารสนเทศ
            </h1>
            <p className="truncate text-xs leading-normal text-muted-foreground">
              สจล. · IT KMITL
            </p>
          </div>
        </div>

        {!isMobile && onCloseDesktop && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={onCloseDesktop}
                aria-label="ซ่อนแถบด้านข้าง"
              >
                <PanelLeftClose className="size-4" />
              </Button>
            </TooltipTrigger>
            <TooltipContent side="right">ซ่อนแถบเมนู</TooltipContent>
          </Tooltip>
        )}
      </PanelHeader>

      {/* Search Section */}
      <PanelSection className="border-b border-border-subtle">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="ค้นหาสถานที่ อาคาร โรงอาหาร..."
            className="pl-9 pr-8 text-xs"
            aria-label="ค้นหาสถานที่ภายในคณะ"
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery("")}
              aria-label="ล้างคำค้นหา"
              className="absolute right-2 top-1/2 inline-flex size-6 -translate-y-1/2 cursor-pointer items-center justify-center rounded-md text-muted-foreground transition-colors hover:bg-surface-hover hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <X className="size-3.5" />
            </button>
          )}
        </div>
      </PanelSection>

      {/* Categorized Location Navigation */}
      <ScrollArea className="min-h-0 flex-1">
        <nav aria-label="รายการสถานที่ภายในคณะ" className="space-y-4 p-3">
          {grouped.length === 0 ? (
            <div
              role="status"
              className="rounded-lg border border-dashed border-border bg-surface-subtle px-4 py-8 text-center"
            >
              <p className="text-xs font-medium leading-normal text-foreground">
                ไม่พบสถานที่ที่ตรงกับ &ldquo;{query}&rdquo;
              </p>
              <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                ลองค้นหาด้วยคำว่า โถง โรงอาหาร สนามหญ้า หรือ ฉลองกรุง
              </p>
            </div>
          ) : (
            grouped.map((group) => (
              <section key={group.id} className="space-y-1">
                <div className="flex items-center gap-2 px-2 py-1 text-xs font-medium leading-normal text-muted-foreground">
                  <CategoryIcon
                    category={group.id}
                    className="size-3.5 shrink-0"
                  />
                  <span>{group.labelTh}</span>
                  <span className="ml-auto tabular-nums text-xs text-muted-foreground/80">
                    {group.items.length}
                  </span>
                </div>

                <div className="space-y-1">
                  {group.items.map((loc) => {
                    const isActive = activeLocationId === loc.id;
                    return (
                      <button
                        key={loc.id}
                        type="button"
                        aria-current={isActive ? "location" : undefined}
                        onClick={() => {
                          selectLocation(loc.id);
                          onSelectComplete?.();
                        }}
                        className={cn(
                          "group relative flex w-full cursor-pointer items-center gap-3 rounded-lg border px-3 py-2 text-left transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                          isActive
                            ? "border-accent-border bg-accent text-accent-foreground"
                            : "border-transparent bg-transparent text-foreground hover:bg-surface-hover"
                        )}
                      >
                        <span
                          aria-hidden="true"
                          className={cn(
                            "h-4 w-0.5 shrink-0 rounded-full transition-colors",
                            isActive
                              ? "bg-primary"
                              : "bg-border group-hover:bg-border-strong"
                          )}
                        />
                        <div className="min-w-0 flex-1">
                          <div
                            className={cn(
                              "truncate text-sm leading-snug",
                              isActive
                                ? "font-semibold text-accent-foreground"
                                : "font-medium text-foreground"
                            )}
                          >
                            {loc.nameTh}
                          </div>
                          <div className="truncate text-xs leading-normal text-muted-foreground">
                            {loc.nameEn}
                          </div>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </section>
            ))
          )}
        </nav>
      </ScrollArea>

      {/* Standardized Footer with WIP Remark & Credits */}
      <PanelFooter className="flex-col items-stretch gap-1.5 px-3 py-2.5">
        <p className="px-2 text-xs leading-normal text-muted-foreground">
          เวอร์ชันทดสอบ (WIP) · รายละเอียดบางจุดยังอยู่ระหว่างพัฒนา
        </p>
        <CreditsDialog />
      </PanelFooter>
    </div>
  );
}

export function MapSidebar() {
  const sidebarOpen = useMapStore((s) => s.sidebarOpen);
  const setSidebarOpen = useMapStore((s) => s.setSidebarOpen);
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <>
      {/* Desktop Padded Floating Left Side Panel */}
      <aside
        aria-label="แผงนำทางสถานที่"
        className="pointer-events-none fixed inset-y-0 left-0 z-20 hidden p-3 sm:p-4 md:block"
      >
        {sidebarOpen ? (
          <Panel className="pointer-events-auto flex h-full w-80 flex-col overflow-hidden">
            <SidebarBody onCloseDesktop={() => setSidebarOpen(false)} />
          </Panel>
        ) : (
          <div className="pointer-events-auto">
            <Tooltip>
              <TooltipTrigger asChild>
                <Panel className="inline-flex h-10 items-center p-1">
                  <button
                    type="button"
                    onClick={() => setSidebarOpen(true)}
                    aria-label="เปิดรายการสถานที่"
                    className="inline-flex h-8 cursor-pointer items-center gap-2 rounded-lg px-2.5 text-xs font-medium text-foreground transition-colors hover:bg-surface-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src="/images/it-kmitl-logo.svg"
                      alt=""
                      width={24}
                      height={19}
                      className="h-4 w-auto shrink-0"
                    />
                    <span>สถานที่</span>
                    <PanelLeftOpen className="size-4 text-muted-foreground" />
                  </button>
                </Panel>
              </TooltipTrigger>
              <TooltipContent side="right">เปิดรายการสถานที่</TooltipContent>
            </Tooltip>
          </div>
        )}
      </aside>

      {/* Mobile Floating Menu Button + Sheet Drawer */}
      <div className="fixed left-3 top-3 z-20 md:hidden">
        <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
          <SheetTrigger asChild>
            <Panel className="inline-flex h-10 items-center p-1">
              <button
                type="button"
                aria-label="เปิดเมนูสถานที่"
                className="inline-flex h-8 cursor-pointer items-center gap-2 rounded-lg px-2 text-foreground transition-colors hover:bg-surface-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              >
                <Menu className="size-4" />
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/images/it-kmitl-logo.svg"
                  alt=""
                  width={22}
                  height={18}
                  className="h-4 w-auto shrink-0"
                />
              </button>
            </Panel>
          </SheetTrigger>
          <SheetContent side="left" showClose className="overflow-hidden p-0">
            <SheetTitle className="sr-only">
              รายการสถานที่ คณะเทคโนโลยีสารสนเทศ สจล.
            </SheetTitle>
            <SheetDescription className="sr-only">
              เลือกสถานที่ภายในคณะเทคโนโลยีสารสนเทศ สจล.
            </SheetDescription>
            <SidebarBody
              isMobile
              onSelectComplete={() => setMobileOpen(false)}
            />
          </SheetContent>
        </Sheet>
      </div>
    </>
  );
}
