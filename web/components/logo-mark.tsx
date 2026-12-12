/** StayOut racing S. Keep the paths and literal colours in sync with app/icon.svg for share previews. */
export function LogoMark({ size = 32, className }: { size?: number; className?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" className={className} aria-hidden>
      <rect width="32" height="32" rx="7" fill="#121316" />
      <path d="M28 5H16C7 5 4 16.5 12.5 17.5L19.5 18.5C21.5 18.8 20.5 22 18 22H14L12 27H18C27 27 30 15.5 21.5 14.5L14.5 13.5C12.5 13.2 13.5 10 16 10H26Z" fill="#fffaf1" />
      <path d="M9 22H14L12 27H7ZM6 17H11L9 22H4Z" fill="#ff3028" />
    </svg>
  );
}
