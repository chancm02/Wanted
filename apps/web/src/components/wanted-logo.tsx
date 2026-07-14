import Link from "next/link";

type WantedLogoProps = {
  href?: "/" | null;
  size?: "sm" | "md" | "lg";
  showTagline?: boolean;
  showWordmark?: boolean;
};

const markSizes = {
  sm: "size-9 text-base",
  md: "size-11 text-lg",
  lg: "size-16 text-3xl"
};

const wordmarkSizes = {
  sm: "text-lg",
  md: "text-xl",
  lg: "text-4xl"
};

export function WantedLogo({
  href = "/",
  size = "md",
  showTagline = false,
  showWordmark = true
}: Readonly<WantedLogoProps>) {
  const content = (
    <>
      <span
        aria-hidden="true"
        className={`${markSizes[size]} relative grid shrink-0 place-items-center overflow-hidden rounded-lg bg-ink font-black text-white shadow-brand`}
      >
        <span className="absolute inset-x-2 top-2 h-1 rounded-full bg-signal" />
        <span className="absolute bottom-2 right-2 size-2 rounded-full bg-gold" />
        <span className="relative tracking-normal">W</span>
      </span>
      {showWordmark ? (
        <span className="grid gap-0.5">
          <span
            className={`${wordmarkSizes[size]} font-black leading-none tracking-normal text-ink`}
          >
            Wanted
          </span>
          {showTagline ? (
            <span className="text-xs font-semibold uppercase tracking-normal text-neutral-600">
              Demand network
            </span>
          ) : null}
        </span>
      ) : null}
    </>
  );

  if (!href) {
    return <div className="inline-flex items-center gap-3">{content}</div>;
  }

  return (
    <Link
      aria-label="Wanted"
      href={href}
      className="inline-flex min-h-11 items-center gap-3 rounded-lg transition hover:opacity-90"
    >
      {content}
    </Link>
  );
}
