"use client";

import { useEffect, useState } from "react";
import { Activity, SlidersHorizontal } from "lucide-react";
import {
  livePerfRef,
  useGraphicsStore,
  type AnisotropyLevel,
  type GraphicsPreset,
  type LightingQuality,
  type PerfSnapshot,
  type RenderScale,
  type ShadowResolution,
  type TextureTier,
  type ViewDistance,
} from "@/store/useGraphicsStore";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

const PRESET_OPTIONS: {
  id: Exclude<GraphicsPreset, "custom">;
  labelTh: string;
  labelEn: string;
}[] = [
  { id: "low", labelTh: "ต่ำ", labelEn: "Low" },
  { id: "medium", labelTh: "กลาง", labelEn: "Medium" },
  { id: "high", labelTh: "สูง", labelEn: "High" },
  { id: "ultra", labelTh: "สูงสุด", labelEn: "Ultra 2K" },
];

function formatTriangles(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(0)}K`;
  return String(n);
}

function SettingRow({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
      <div className="min-w-0">
        <div className="text-xs font-medium leading-normal text-foreground">
          {label}
        </div>
        {hint && (
          <div className="text-xs leading-normal text-muted-foreground">
            {hint}
          </div>
        )}
      </div>
      <div className="shrink-0">{children}</div>
    </div>
  );
}

function SegmentedGroup<T extends string | number>({
  ariaLabel,
  value,
  options,
  onChange,
}: {
  ariaLabel: string;
  value: T;
  options: { value: T; label: string }[];
  onChange: (next: T) => void;
}) {
  return (
    <div
      role="group"
      aria-label={ariaLabel}
      className="inline-flex items-center gap-0.5 rounded-lg border border-border bg-surface-subtle p-0.5"
    >
      {options.map((opt) => {
        const active = opt.value === value;
        return (
          <button
            key={String(opt.value)}
            type="button"
            aria-pressed={active}
            onClick={() => onChange(opt.value)}
            className={cn(
              "h-7 cursor-pointer rounded-md px-2.5 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              active
                ? "bg-surface text-foreground ring-1 ring-inset ring-border"
                : "text-muted-foreground hover:text-foreground"
            )}
          >
            {opt.label}
          </button>
        );
      })}
    </div>
  );
}

function ToggleChip({
  label,
  active,
  onToggle,
}: {
  label: string;
  active: boolean;
  onToggle: () => void;
}) {
  return (
    <button
      type="button"
      aria-pressed={active}
      onClick={onToggle}
      className={cn(
        "inline-flex h-8 cursor-pointer items-center gap-1.5 rounded-lg border px-3 text-xs font-medium leading-none transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        active
          ? "border-accent-border bg-accent text-accent-foreground"
          : "border-border bg-surface text-muted-foreground hover:bg-surface-hover hover:text-foreground"
      )}
    >
      <span
        aria-hidden="true"
        className={cn(
          "size-1.5 rounded-full",
          active ? "bg-primary" : "bg-border-strong"
        )}
      />
      <span>{label}</span>
    </button>
  );
}

export function GraphicsSettingsDialog() {
  const [open, setOpen] = useState(false);
  const [perf, setPerf] = useState<PerfSnapshot>(livePerfRef.current);

  const preset = useGraphicsStore((s) => s.preset);
  const renderScale = useGraphicsStore((s) => s.renderScale);
  const textureTier = useGraphicsStore((s) => s.textureTier);
  const anisotropy = useGraphicsStore((s) => s.anisotropy);
  const shadowMapSize = useGraphicsStore((s) => s.shadowMapSize);
  const lightingQuality = useGraphicsStore((s) => s.lightingQuality);
  const postProcessing = useGraphicsStore((s) => s.postProcessing);
  const viewDistance = useGraphicsStore((s) => s.viewDistance);
  const showCars = useGraphicsStore((s) => s.showCars);
  const showPlants = useGraphicsStore((s) => s.showPlants);
  const showSurroundings = useGraphicsStore((s) => s.showSurroundings);
  const showPerfHud = useGraphicsStore((s) => s.showPerfHud);

  const applyPreset = useGraphicsStore((s) => s.applyPreset);
  const updateSetting = useGraphicsStore((s) => s.updateSetting);
  const togglePerfHud = useGraphicsStore((s) => s.togglePerfHud);

  // Poll live GPU stats while dialog is open so user sees instant FPS impact
  useEffect(() => {
    if (!open) return;
    const immediate = window.setTimeout(() => {
      setPerf({ ...livePerfRef.current });
    }, 0);
    const id = window.setInterval(() => {
      setPerf({ ...livePerfRef.current });
    }, 450);
    return () => {
      window.clearTimeout(immediate);
      window.clearInterval(id);
    };
  }, [open]);

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <Tooltip>
        <TooltipTrigger asChild>
          <DialogTrigger asChild>
            <button
              type="button"
              aria-label="ตั้งค่ากราฟิกและความละเอียดภาพ"
              className={cn(
                "inline-flex size-8 cursor-pointer items-center justify-center rounded-lg transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                open
                  ? "bg-accent text-accent-foreground"
                  : "text-muted-foreground hover:bg-surface-hover hover:text-foreground"
              )}
            >
              <SlidersHorizontal className="size-4" />
            </button>
          </DialogTrigger>
        </TooltipTrigger>
        <TooltipContent side="bottom">ตั้งค่ากราฟิกและรายละเอียด</TooltipContent>
      </Tooltip>

      <DialogContent className="max-w-xl gap-0 overflow-hidden p-0">
        <DialogHeader className="border-b border-border-subtle px-5 py-4 pr-12">
          <DialogTitle>ตั้งค่ากราฟิกและรายละเอียดภาพ</DialogTitle>
          <DialogDescription>
            ปรับความคมชัด เทกซ์เจอร์ เงา และเอฟเฟกต์ Shader ให้เหมาะกับเครื่องของคุณ
          </DialogDescription>
        </DialogHeader>

        {/* Live Performance Readout Strip */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border-subtle bg-surface-subtle px-5 py-2.5 text-xs">
          <div className="flex items-center gap-3 tabular-nums">
            <span className="inline-flex items-center gap-1.5 font-semibold text-foreground">
              <Activity className="size-3.5 text-primary" />
              <span
                className={cn(
                  perf.fps >= 50
                    ? "text-success-foreground"
                    : perf.fps > 0 && perf.fps < 30
                      ? "text-destructive"
                      : "text-foreground"
                )}
              >
                {perf.fps || "—"} FPS
              </span>
              <span className="font-normal text-muted-foreground">
                ({perf.frameMs ? `${perf.frameMs} ms` : "—"})
              </span>
            </span>
            <span aria-hidden="true" className="text-border-strong">
              ·
            </span>
            <span className="text-muted-foreground">
              {formatTriangles(perf.triangles)} Tris
            </span>
            <span aria-hidden="true" className="text-border-strong">
              ·
            </span>
            <span className="text-muted-foreground">
              {perf.drawCalls} Calls
            </span>
            {perf.width > 0 && (
              <>
                <span
                  aria-hidden="true"
                  className="hidden text-border-strong sm:inline"
                >
                  ·
                </span>
                <span className="hidden text-muted-foreground sm:inline">
                  {perf.width}×{perf.height}
                </span>
              </>
            )}
          </div>

          <button
            type="button"
            aria-pressed={showPerfHud}
            onClick={togglePerfHud}
            className={cn(
              "inline-flex h-7 cursor-pointer items-center gap-1.5 rounded-md border px-2.5 text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              showPerfHud
                ? "border-accent-border bg-accent text-accent-foreground"
                : "border-border bg-surface text-muted-foreground hover:text-foreground"
            )}
          >
            <span>แถบ FPS บนจอ</span>
          </button>
        </div>

        <ScrollArea className="max-h-[min(65dvh,32rem)]">
          <div className="space-y-5 p-5">
            {/* Quality Presets */}
            <section className="space-y-2.5">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-semibold text-foreground">
                  ระดับกราฟิกสำเร็จรูป (Preset)
                </h3>
                {preset === "custom" && (
                  <span className="text-xs font-medium text-primary">
                    ปรับแต่งเอง (Custom)
                  </span>
                )}
              </div>
              <div
                role="group"
                aria-label="ระดับกราฟิกสำเร็จรูป"
                className="grid grid-cols-2 gap-2 sm:grid-cols-4"
              >
                {PRESET_OPTIONS.map((opt) => {
                  const active = preset === opt.id;
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      aria-pressed={active}
                      onClick={() => applyPreset(opt.id)}
                      className={cn(
                        "flex cursor-pointer flex-col items-start rounded-lg border px-3 py-2 text-left transition-colors duration-150 motion-reduce:transition-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                        active
                          ? "border-primary bg-primary text-primary-foreground"
                          : "border-border bg-surface text-foreground hover:bg-surface-hover"
                      )}
                    >
                      <span className="text-xs font-semibold leading-snug">
                        {opt.labelTh}
                      </span>
                      <span
                        className={cn(
                          "text-xs leading-normal",
                          active
                            ? "text-primary-foreground/80"
                            : "text-muted-foreground"
                        )}
                      >
                        {opt.labelEn}
                      </span>
                    </button>
                  );
                })}
              </div>
            </section>

            <Separator />

            {/* Resolution, Textures & Shaders */}
            <section className="space-y-4">
              <h3 className="text-xs font-semibold text-foreground">
                ความคมชัด เทกซ์เจอร์ และ Shader
              </h3>

              <SettingRow
                label="ความละเอียดการเรนเดอร์ (Render Scale)"
                hint="เพิ่มความคมชัดขอบภาพ (2.0× ใช้สเกล Retina เต็ม)"
              >
                <SegmentedGroup<RenderScale>
                  ariaLabel="ความละเอียดการเรนเดอร์"
                  value={renderScale}
                  options={[
                    { value: 0.75, label: "0.75×" },
                    { value: 1, label: "1.0×" },
                    { value: 1.5, label: "1.5×" },
                    { value: 2, label: "2.0×" },
                  ]}
                  onChange={(v) => updateSetting("renderScale", v)}
                />
              </SettingRow>

              <SettingRow
                label="ความละเอียดเทกซ์เจอร์ (Texture Pack)"
                hint="2K โหลดพื้นผิวและ Normal Map 2048px เต็ม (29 MB)"
              >
                <SegmentedGroup<TextureTier>
                  ariaLabel="ความละเอียดเทกซ์เจอร์"
                  value={textureTier}
                  options={[
                    { value: "1k", label: "1K (8.3 MB)" },
                    { value: "2k", label: "2K สูงสุด (29 MB)" },
                  ]}
                  onChange={(v) => updateSetting("textureTier", v)}
                />
              </SettingRow>

              <SettingRow
                label="ความคมชัดพื้นผิวมุมเอียง (Anisotropic)"
                hint="ลดอาการพื้นถนนและอิฐเบลอขณะเดินระดับสายตา"
              >
                <SegmentedGroup<AnisotropyLevel>
                  ariaLabel="Anisotropic Filtering"
                  value={anisotropy}
                  options={[
                    { value: 1, label: "1×" },
                    { value: 4, label: "4×" },
                    { value: 8, label: "8×" },
                    { value: 16, label: "16×" },
                  ]}
                  onChange={(v) => updateSetting("anisotropy", v)}
                />
              </SettingRow>

              <SettingRow
                label="ความคมชัดเงา (Shadow Map)"
                hint="4096 ให้ขอบเงาอาคารคมสุด (ใช้ GPU สูงขึ้น)"
              >
                <SegmentedGroup<ShadowResolution>
                  ariaLabel="ความคมชัดเงา"
                  value={shadowMapSize}
                  options={[
                    { value: 0, label: "ปิด" },
                    { value: 1024, label: "1024" },
                    { value: 2048, label: "2048" },
                    { value: 4096, label: "4096" },
                  ]}
                  onChange={(v) => updateSetting("shadowMapSize", v)}
                />
              </SettingRow>

              <SettingRow
                label="แสงสะท้อนและพื้นผิว (IBL & Normal Shader)"
                hint="คุมความละเอียดแสงสะท้อนกระจกและความนูนพื้นผิว"
              >
                <SegmentedGroup<LightingQuality>
                  ariaLabel="คุณภาพแสงสะท้อนและ Shader"
                  value={lightingQuality}
                  options={[
                    { value: "low", label: "ต่ำ" },
                    { value: "medium", label: "กลาง" },
                    { value: "high", label: "สูง" },
                    { value: "ultra", label: "สูงสุด" },
                  ]}
                  onChange={(v) => updateSetting("lightingQuality", v)}
                />
              </SettingRow>

              <SettingRow
                label="เอฟเฟกต์แสงฟุ้ง (HDR Bloom + MSAA)"
                hint="เพิ่มความเรืองแสงของโคมไฟและหน้าต่างตอนเย็น/กลางคืน"
              >
                <SegmentedGroup<string>
                  ariaLabel="เอฟเฟกต์หลังประมวลผล"
                  value={postProcessing ? "on" : "off"}
                  options={[
                    { value: "off", label: "ปิด" },
                    { value: "on", label: "เปิด" },
                  ]}
                  onChange={(v) => updateSetting("postProcessing", v === "on")}
                />
              </SettingRow>

              <SettingRow
                label="ระยะมองเห็น (View Distance)"
                hint="ปรับระยะหมอกและขอบเขตการมองเห็นเมืองรอบคณะ"
              >
                <SegmentedGroup<ViewDistance>
                  ariaLabel="ระยะมองเห็น"
                  value={viewDistance}
                  options={[
                    { value: 700, label: "700 ม." },
                    { value: 1200, label: "1.2 กม." },
                    { value: 1600, label: "1.6 กม." },
                    { value: 2600, label: "2.6 กม." },
                  ]}
                  onChange={(v) => updateSetting("viewDistance", v)}
                />
              </SettingRow>
            </section>

            <Separator />

            {/* Scene Detail Toggles */}
            <section className="space-y-2.5">
              <h3 className="text-xs font-semibold text-foreground">
                รายละเอียดวัตถุในฉาก (Scene Detail)
              </h3>
              <div className="flex flex-wrap gap-2">
                <ToggleChip
                  label="รถยนต์ (67 คัน)"
                  active={showCars}
                  onToggle={() => updateSetting("showCars", !showCars)}
                />
                <ToggleChip
                  label="ต้นไม้รอบคณะ (191 ต้น)"
                  active={showPlants}
                  onToggle={() => updateSetting("showPlants", !showPlants)}
                />
                <ToggleChip
                  label="เมืองและตึกรอบนอก"
                  active={showSurroundings}
                  onToggle={() =>
                    updateSetting("showSurroundings", !showSurroundings)
                  }
                />
              </div>
            </section>
          </div>
        </ScrollArea>
      </DialogContent>
    </Dialog>
  );
}
