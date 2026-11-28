import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'GLOBAL FX INTELLIGENCE & CRASH MONITOR | Command Center',
  description: 'Sovereign Currency Monitor & Real-Time Parallel Market Intelligence',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-[#06080d] text-slate-100 flex flex-col justify-between">
        {children}
      </body>
    </html>
  );
}
