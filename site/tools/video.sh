#!/bin/sh
# Copies the film of the landing into the site at build time, so the page serves it itself.
# Each file must be exactly the one that was watched and approved (SHA-256); anything else is
# dropped, and the page then shows no film instead of an unknown one. Never stops the build.
CDN=https://d2ol7oe51mr4n9.cloudfront.net/user_3NVugEnkY3YjpiEw4BCmc9gUWNK
mkdir -p public/video
film() {
  if curl -fsS --max-time 120 -o "public/video/$1" "$CDN/$2" && echo "$3  public/video/$1" | sha256sum -c - ; then return; fi
  rm -f "public/video/$1"
  echo "film: $1 is missing or is not the approved file, left out"
}
film ai-vibes-fr.jpg bba641c0-6bfd-4b3a-b2e7-fd97f7f78001.jpg eb329ab8072b61a7517305311d0c12cc0e900f14f72aac65128411e8cbe69032
film ai-vibes-en.jpg 91d0dc30-ef13-4718-9bf4-24bebf1d880c.jpg 03fd1fda2a3993b9d52c17f8929d63f75b1f9f768325d122f304102e972534f5
film ai-vibes-fr.mp4 a8528dec-63a6-400c-86b1-a5f84883430a.mp4 18eabcf711299f567f59657dedbc8baed8eadf9eb92a0380777c583cae436080
film ai-vibes-en.mp4 fcf6d5ac-caf8-4234-95e0-ddcd465f2bab.mp4 f4277ffe98e056dc340634a6dde97865e4940ea00f87f8658a7fe9f59fe0027f
exit 0
