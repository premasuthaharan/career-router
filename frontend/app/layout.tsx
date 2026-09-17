import type { Metadata } from "next";
import { Archivo_Black, Plus_Jakarta_Sans, Caveat } from "next/font/google";
import "./globals.css";

const archivoBlack = Archivo_Black({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-archivo-black",
});

const jakarta = Plus_Jakarta_Sans({
  weight: ["400", "500", "600", "800"],
  subsets: ["latin"],
  variable: "--font-jakarta",
});

const caveat = Caveat({
  weight: "600",
  subsets: ["latin"],
  variable: "--font-caveat",
});

export const metadata: Metadata = {
  title: "[Product Name] — AI Safety Career Router",
  description:
    "Say where you are and where you want to go in AI safety, and get a gap analysis, a staged route, and open programs.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${archivoBlack.variable} ${jakarta.variable} ${caveat.variable} h-full`}
    >
      <body className="min-h-full flex flex-col font-body">{children}</body>
    </html>
  );
}
