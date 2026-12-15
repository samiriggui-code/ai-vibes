"use client";
import { useEffect, useRef } from "react";

// On a phone the menu scrolls sideways: bring the open screen into view.
export function Menu({ children }: { children: React.ReactNode }) {
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const a = nav.current?.querySelector<HTMLElement>("[aria-current]");
    if (a && nav.current) nav.current.scrollLeft = a.offsetLeft - 16;
  }, []);
  return <nav ref={nav} className="menu" aria-label="Écrans">{children}</nav>;
}
