import type { MetadataRoute } from "next";

const routes = [
  "/",
  "/status",
  "/app",
  "/app/create-want",
  "/app/discover",
  "/app/hunts",
  "/app/providers",
  "/app/demand",
  "/app/rewards",
  "/app/monetization",
  "/app/operations",
  "/app/production",
  "/app/expansion",
  "/app/foundation"
];

export default function sitemap(): MetadataRoute.Sitemap {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";

  return routes.map((route) => ({
    url: `${siteUrl}${route}`,
    lastModified: new Date("2026-07-14T00:00:00.000Z"),
    changeFrequency: route === "/" ? "weekly" : "daily",
    priority: route === "/" ? 1 : 0.7
  }));
}
