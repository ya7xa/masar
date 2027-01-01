export function LogoMark({ className }: { className?: string }) {
  // Original mark: a path winding up to a destination point.
  return (
    <svg viewBox="0 0 32 32" aria-hidden="true" className={className}>
      <rect width="32" height="32" rx="8" className="fill-primary" />
      <path
        d="M8 23c3-9 7-3 9-8s3-6 7-6"
        fill="none"
        strokeWidth="3"
        strokeLinecap="round"
        className="stroke-surface-2"
      />
      <circle cx="24" cy="9" r="2.5" className="fill-gold" />
    </svg>
  );
}
