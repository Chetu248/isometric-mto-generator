import type { Metadata } from "next";
import { Space_Grotesk, Inter, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";

/**
 * Three-typeface system per the blueprint design direction:
 *   - Space Grotesk: display face, used sparingly for headings/titles
 *   - Inter: body/UI face for all general copy and controls
 *   - IBM Plex Mono: data face for all numeric/technical values (table
 *     cells, drawing metadata, confidence scores) — echoes the annotation
 *     lettering style used on real isometric drawings.
 */
const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  variable: "--font-display",
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-body",
  display: "swap",
});

const ibmPlexMono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Isometric Drawing → MTO Generator",
  description:
    "Upload an isometric piping drawing and generate a structured, validated Material Take Off using Gemini Vision.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${spaceGrotesk.variable} ${inter.variable} ${ibmPlexMono.variable} font-body`}
      >
        {children}
      </body>
    </html>
  );
}
