import { Bricolage_Grotesque, Instrument_Sans } from 'next/font/google';
import Nav from '@/components/Nav';
import './globals.css';

const heading = Bricolage_Grotesque({ variable: '--font-heading', subsets: ['latin'] });
const body = Instrument_Sans({ variable: '--font-body', subsets: ['latin'] });

export const metadata = {
  title: { default: 'StyleAI', template: '%s | StyleAI' },
  description: 'Ta garde-robe, la météo du jour, une tenue.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="fr" className={`${heading.variable} ${body.variable}`}>
      <body className="flex min-h-dvh flex-col">
        <Nav />
        <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col px-4 py-8 sm:px-8 sm:py-10">
          {children}
        </main>
      </body>
    </html>
  );
}
