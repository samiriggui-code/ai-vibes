// The landing page is still prerendered as plain HTML at build time. The site is no
// longer a pure static export because the "Signer" page needs a few server routes
// (app/api/): GitHub sign-in and the signing commit.
export default {
  trailingSlash: true,
  images: { unoptimized: true },
};
