"use client";

import { ExternalLink, Globe, Info, Layers } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";

interface CreditsDialogProps {
  triggerClassName?: string;
}

export function CreditsDialog({ triggerClassName }: CreditsDialogProps) {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className={
            triggerClassName ??
            "h-8 w-full justify-start gap-2 px-2 text-xs font-medium text-muted-foreground hover:text-foreground"
          }
        >
          <Info className="size-3.5 text-primary" />
          <span>ข้อมูลแผนที่และเครดิต</span>
        </Button>
      </DialogTrigger>

      <DialogContent className="max-w-md">
        <DialogHeader>
          <div className="mb-1 flex items-center gap-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/images/it-kmitl-logo.svg"
              alt="IT KMITL"
              width={36}
              height={28}
              className="h-7 w-auto shrink-0"
            />
            <DialogTitle>คณะเทคโนโลยีสารสนเทศ สจล.</DialogTitle>
          </div>
          <DialogDescription>
            แผนที่ 3 มิติแบบโต้ตอบของคณะเทคโนโลยีสารสนเทศ
            สถาบันเทคโนโลยีพระจอมเกล้าเจ้าคุณทหารลาดกระบัง และโรงอาหาร iT FOOD
            CENTER
          </DialogDescription>
        </DialogHeader>

        <Separator />

        <div className="space-y-3 text-xs leading-relaxed text-foreground-secondary">
          <div className="rounded-lg border border-border bg-surface-subtle p-3.5">
            <div className="font-semibold text-foreground">
              หมายเหตุ: เวอร์ชันทดสอบระหว่างพัฒนา (Work in Progress)
            </div>
            <p className="mt-1 leading-relaxed text-muted-foreground">
              แผนที่และระบบสำรวจ 3 มิตินี้ยังไม่ใช่เวอร์ชันสมบูรณ์
              รายละเอียดอาคาร พื้นที่ภายใน ร้านค้าโรงอาหาร และจุดเดินสำรวจบางส่วนอาจยังไม่ครบถ้วนหรืออาจแตกต่างจากสถานที่จริง
            </p>
          </div>

          <div className="space-y-2 rounded-lg border border-border bg-surface-subtle p-3.5">
            <div className="flex items-center gap-1.5 font-semibold text-foreground">
              <Globe className="size-3.5 text-primary" />
              <span>แหล่งข้อมูลแผนที่และอาคารรอบคณะ</span>
            </div>
            <ul className="space-y-1.5">
              <li className="flex items-start gap-2">
                <span className="mt-2 size-1.5 shrink-0 rounded-full bg-primary" />
                <span>
                  <strong className="font-medium text-foreground">
                    © OpenStreetMap contributors (ODbL 1.0)
                  </strong>{" "}
                  — โครงข่ายถนน พื้นที่ และบริบทแผนที่โดยรอบ
                </span>
              </li>
              <li className="flex items-start gap-2">
                <span className="mt-2 size-1.5 shrink-0 rounded-full bg-primary" />
                <span>
                  <strong className="font-medium text-foreground">
                    Google Open Buildings 2.5D (CC BY 4.0)
                  </strong>{" "}
                  — รูปทรงและความสูงอาคารเมืองรอบสถาบัน
                </span>
              </li>
            </ul>
          </div>

          <div className="space-y-2 rounded-lg border border-border bg-surface p-3.5">
            <div className="flex items-center gap-1.5 font-semibold text-foreground">
              <Layers className="size-3.5 text-primary" />
              <span>คีย์ลัดการใช้งาน</span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs text-foreground-secondary">
              <div className="flex items-center justify-between rounded-md bg-surface-subtle px-2.5 py-1.5">
                <span>สลับโหมด</span>
                <kbd className="rounded border border-border bg-surface px-1.5 py-0.5 font-mono text-xs font-medium text-foreground">
                  V
                </kbd>
              </div>
              <div className="flex items-center justify-between rounded-md bg-surface-subtle px-2.5 py-1.5">
                <span>ออกโหมดเดิน</span>
                <kbd className="rounded border border-border bg-surface px-1.5 py-0.5 font-mono text-xs font-medium text-foreground">
                  Esc
                </kbd>
              </div>
              <div className="col-span-2 flex items-center justify-between rounded-md bg-surface-subtle px-2.5 py-1.5">
                <span>เปลี่ยนช่วงเวลา (กลางวัน / บ่ายทอง / พลบค่ำ / กลางคืน)</span>
                <kbd className="rounded border border-border bg-surface px-1.5 py-0.5 font-mono text-xs font-medium text-foreground">
                  1–4
                </kbd>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between pt-1 text-xs text-muted-foreground">
            <span>Open-Source · IT KMITL 3D Map</span>
            <a
              href="https://github.com/Jesselpetry/it-kmitl-3d-map"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 font-medium text-primary underline-offset-4 hover:underline"
            >
              GitHub Repo
              <ExternalLink className="size-3" />
            </a>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
