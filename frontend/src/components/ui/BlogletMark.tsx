/**
 * The Bloglet mark: a lowercase "b" whose bowl is a speech bubble with a
 * "someone is writing" ellipsis, on a rounded tile.
 * Colours come from the design tokens, so it follows the light/dark theme.
 * Static copy (for favicon and no-JS fallback): static/assets/bloglet-logo.svg
 */
export function BlogletMark({ className, size = 32 }: { className?: string; size?: number }) {
  return (
    <svg className={className} width={size} height={size} viewBox="0 0 64 64" aria-hidden="true" focusable="false">
      <rect width="64" height="64" rx="16" fill="var(--accent)" />
      <g fill="var(--on-accent)">
        <rect x="15" y="11" width="9" height="40" rx="4.5" />
        <circle cx="36" cy="36" r="14" />
        <path d="M42 47 L51 54 L48 42 Z" />
      </g>
      <g fill="var(--accent)">
        <circle cx="30" cy="36" r="2.4" />
        <circle cx="36.5" cy="36" r="2.4" />
        <circle cx="43" cy="36" r="2.4" />
      </g>
    </svg>
  );
}
