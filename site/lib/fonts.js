import { Sofia_Sans_Condensed, Instrument_Sans } from "next/font/google";

// next/font downloads the fonts at build time and serves them from this site:
// visitors' browsers never contact Google.
const display = Sofia_Sans_Condensed({ subsets: ["latin"], weight: ["800"], variable: "--display" });
const text = Instrument_Sans({ subsets: ["latin"], variable: "--text" });

export const fontClass = `${display.variable} ${text.variable}`;
