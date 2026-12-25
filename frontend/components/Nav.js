'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

const LINKS = [
  ['/', 'Aujourd’hui'],
  ['/wardrobe', 'Garde-robe'],
  ['/chat', 'Styliste'],
];

export default function Nav() {
  const pathname = usePathname();
  return (
    <header className="border-b border-line">
      <nav
        aria-label="Navigation principale"
        className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 px-4 sm:px-8"
      >
        <Link href="/" className="title py-3 text-xl">
          StyleAI
        </Link>
        <ul className="flex gap-4 text-sm sm:gap-6 sm:text-base">
          {LINKS.map(([href, text]) => (
            <li key={href}>
              <Link
                href={href}
                aria-current={pathname === href ? 'page' : undefined}
                className="flex min-h-12 items-center border-b-2 border-transparent text-soft hover:text-ink aria-[current]:border-pine aria-[current]:text-ink"
              >
                {text}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  );
}
