import type { Metadata, Viewport } from "next";
import { Kanit, Plus_Jakarta_Sans } from "next/font/google";
import { TooltipProvider } from "@/components/ui/tooltip";
import "./globals.css";

const plusJakartaSans = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-plus-jakarta",
  display: "swap",
});

const kanit = Kanit({
  subsets: ["thai", "latin"],
  weight: ["400", "500", "600"],
  variable: "--font-kanit",
  display: "swap",
});

function resolveSiteUrl(): string {
  const explicit = process.env.NEXT_PUBLIC_SITE_URL?.trim();
  if (explicit) return explicit;
  const vercelProd = process.env.VERCEL_PROJECT_PRODUCTION_URL?.trim();
  if (vercelProd) return `https://${vercelProd}`;
  const vercelUrl = process.env.VERCEL_URL?.trim();
  if (vercelUrl) return `https://${vercelUrl}`;
  return "http://localhost:3000";
}

const SITE_URL = resolveSiteUrl();
const SITE_TITLE = "IT KMITL 3D Map — แผนที่ 3 มิติ คณะเทคโนโลยีสารสนเทศ สจล.";
const SITE_DESCRIPTION =
  "สำรวจแผนที่ 3 มิติแบบอินเทอร์แอกทีฟของคณะเทคโนโลยีสารสนเทศ สถาบันเทคโนโลยีพระจอมเกล้าเจ้าคุณทหารลาดกระบัง โถงชั้น 1 และโรงอาหาร iT FOOD CENTER พร้อมโหมดเดินเล่น สลับแสง 4 ช่วงเวลา และปรับกราฟิกสูงสุดระดับ 2K (เวอร์ชันทดสอบระหว่างพัฒนา)";

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#ffffff",
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: SITE_TITLE,
    template: "%s | IT KMITL 3D Map",
  },
  description: SITE_DESCRIPTION,
  applicationName: "IT KMITL 3D Map",
  keywords: [
    "IT KMITL",
    "KMITL",
    "คณะเทคโนโลยีสารสนเทศ สจล.",
    "แผนที่ 3 มิติ",
    "iT FOOD CENTER",
    "ลาดกระบัง",
    "IT KMITL 3D Map",
    "Interactive 3D Campus Map",
    "Open Source",
  ],
  authors: [
    {
      name: "IT KMITL 3D Map Contributors",
      url: "https://github.com/Jesselpetry/it-kmitl-3d-map",
    },
  ],
  creator: "IT KMITL 3D Map",
  publisher: "IT KMITL 3D Map (Open Source)",
  alternates: {
    canonical: "/",
  },
  openGraph: {
    type: "website",
    locale: "th_TH",
    url: "/",
    siteName: "IT KMITL 3D Map",
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    images: [
      {
        url: "/images/og-image.png",
        width: 1200,
        height: 630,
        alt: "แผนที่ 3 มิติ คณะเทคโนโลยีสารสนเทศ สจล. — IT KMITL 3D Map Interactive Web Explorer",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: SITE_TITLE,
    description: SITE_DESCRIPTION,
    images: ["/images/og-image.png"],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  category: "education",
};

const JSON_LD = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  name: "IT KMITL 3D Map",
  alternateName: "แผนที่ 3 มิติ คณะเทคโนโลยีสารสนเทศ สจล.",
  description: SITE_DESCRIPTION,
  applicationCategory: "EducationalApplication",
  operatingSystem: "Any (WebGL Browser)",
  inLanguage: ["th", "en"],
  isAccessibleForFree: true,
  url: SITE_URL,
  image: `${SITE_URL}/images/og-image.png`,
  codeRepository: "https://github.com/Jesselpetry/it-kmitl-3d-map",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="th"
      className={`${plusJakartaSans.variable} ${kanit.variable} h-full antialiased`}
    >
      <body className="h-full w-full overflow-hidden bg-background text-foreground">
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(JSON_LD) }}
        />
        <TooltipProvider delayDuration={300}>{children}</TooltipProvider>
      </body>
    </html>
  );
}
