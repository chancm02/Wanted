import type { Metadata } from "next";
import { SiteNav } from "@/components/site-nav";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000"),
  title: {
    default: "Wanted",
    template: "%s | Wanted"
  },
  description: "A human-powered demand network and reverse marketplace.",
  applicationName: "Wanted",
  keywords: [
    "Wanted",
    "reverse marketplace",
    "demand network",
    "human-powered marketplace",
    "Finders",
    "Provider offers"
  ],
  openGraph: {
    title: "Wanted",
    description: "Post what you want. People and businesses compete to make it happen.",
    siteName: "Wanted",
    type: "website"
  },
  robots: {
    index: true,
    follow: true
  }
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a
          className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-white focus:px-4 focus:py-3 focus:text-sm focus:font-semibold focus:text-ink focus:shadow-panel"
          href="#main-content"
        >
          Skip to content
        </a>
        <SiteNav />
        <main id="main-content">{children}</main>
      </body>
    </html>
  );
}
