// Ambient declarations for asset imports that Next.js's bundler handles
// natively at build time, but which plain `tsc --noEmit` needs a type for.

declare module "*.css" {
  const content: { [className: string]: string };
  export default content;
}
