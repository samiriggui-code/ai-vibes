import { existsSync } from "node:fs";

// The film at the top of the page. The files are copied into the site when Vercel builds it
// (tools/video.sh), so the page loads nothing from elsewhere. Without them, it shows nothing.
// No autoplay: there is a narrator, so people choose when the sound starts.
export default function Video({ lang, titre }: { lang: string; titre: string }) {
  const f = `/video/ai-vibes-${lang}`;
  if (!existsSync(`public${f}.mp4`)) return null;
  return (
    <video className="film" controls playsInline preload="none" poster={`${f}.jpg`} aria-label={titre} width={1280} height={720} data-testid="film">
      <source src={`${f}.mp4`} type="video/mp4" />
    </video>
  );
}
