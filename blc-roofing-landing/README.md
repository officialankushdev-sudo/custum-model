# BLC Roofing: Meta-ads landing page

A single fast page that turns Facebook/Instagram ad clicks into booked **free roof inspections**.
Built from `prd.md`, and checked against the `MISTAKES-TO-AVOID.md` list.

**Lighthouse (mobile, local build):** Performance 100 · Accessibility 100 · Best Practices 100 · SEO 100
(First paint 0.9 s, Largest paint 1.0 s, layout shift 0, whole page 143 KB).

## Files

```
site.config.json   ← the ONLY file you edit for phone, domain, webhook, pixel, hours
build.mjs          ← node build.mjs → writes the deployable site to dist/
src/index.html     page markup ({{TOKENS}} are filled from site.config.json)
src/styles.css     design system + animations (inlined into the page at build)
src/script.js      slider, animations, form, Meta Pixel (inlined at build)
src/privacy.html   privacy policy (Meta requires one for lead ads / pixel)
src/assets/img/    before/after illustrations, favicon, og-image.jpg (share preview)
```

## Build and preview

```bash
node build.mjs
```

```bash
python3 -m http.server 8080 -d dist
```

Deploy `dist/` to Netlify, Cloudflare Pages or Vercel (build command `node build.mjs`, output folder `dist`). No npm install needed.

## What's on the page (PRD sections 1–10)

1. Sticky nav: logo, section links, click-to-call, red "Book Free Inspection".
2. Hero: headline, one line, two CTAs, three trust chips, animated roof (shingle courses lay down, gutter, Class 4 badge pops).
3. Trust strip (4 differentiators).
4. Services 2×2 grid (stacks on mobile).
5. "Roofing Nerd" dark block with a looping hail-impact animation (only runs while on screen).
6. Before/after drag slider (touch, mouse and keyboard), nudges once to show it's draggable.
7. "No Surprises" 4-step process.
8. Crew + Instagram block.
9. FAQ (also published as FAQPage schema for Google).
10. Lead form (5 fields) + HQ address, hours, directions + footer.
Mobile: sticky bottom bar with **Call Now** and **Free Inspection** (48 px+ buttons), hidden while the form is on screen.

## Meta ads setup

- **Pixel:** put your Pixel ID in `metaPixelId`. It loads after the page is idle, so it never slows the first paint.
- **Events fired:** `PageView`; `Lead` (only after the webhook confirms the lead was received); `Contact` on every phone tap; `FindLocation` on directions; custom `FormStart`, `CTAClick`, `ViewBeforeAfter`, `LeadSendFailed`.
  Optimize the campaign for **Lead**.
- **Conversions API (recommended, iOS tracking is lossy):** each lead sent to your webhook includes `meta_event_id`, `fbp`, `fbc`, `user_agent`. Send a server `Lead` event from Zapier/Make/n8n with the same `event_id` and Meta de-duplicates it.
- **Attribution:** `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term` and `fbclid` are kept for the visit and sent with each lead, so you can see which ad produced which job.
  Suggested ad URL parameters: `utm_source=facebook&utm_medium=paid&utm_campaign={{campaign.name}}&utm_content={{ad.name}}`.
- **Share preview:** `og-image.jpg` (1200×630) shows when the link is shared in Messenger, DMs or posts.

## Lead form behavior

- Fields: name, phone (auto-formats), address/city, service dropdown, optional notes. Inline errors.
- Spam protection: hidden honeypot field + "submitted too fast" check.
- Posts JSON to `webhookUrl`. Success shows "Got it, {name}!" only when the server answers OK.
  If the webhook is empty, fails or times out (15 s), the visitor sees "please call us" with the phone link. **A lead is never silently lost.**
- Your webhook must accept browser requests (CORS). Zapier Catch Hook, Make and n8n (set "Allowed Origins") all work.
  Route it to an instant SMS/email to the sales team plus a confirmation text to the homeowner (PRD: under 60 s).

## Launch checklist: must do before spending on ads

`node build.mjs` prints a warning for each of the first four until they're fixed.

- [ ] `siteUrl`: the real domain (used by canonical, og:image, schema, sitemap).
- [ ] `phoneDisplay` / `phoneE164`: the real number. (555 is a placeholder.)
- [ ] `webhookUrl`: then send a test lead and confirm it reaches your phone/CRM.
- [ ] `metaPixelId`: then check events in Meta Events Manager → Test Events.
- [ ] `hoursWeekday` / `hoursWeekend` / `hoursSchema`: the real business hours (current values are a guess).
- [ ] `facebookUrl`, `googleReviewsUrl`: add if you have them (they feed the schema `sameAs`).
- [ ] **Swap the illustrations for real photos.** The before/after slider currently shows a drawn illustration, labeled "(illustration)". Put real WebP photos (under 200 KB, 1200×750) in `src/assets/img/` and edit the `PROJECTS` list in `src/script.js`. Add Ravenna, Norton and Bath as separate entries only when each has its own photo pair; the project tabs then appear automatically.
- [ ] Instagram tiles are icons, not posts. Replace with real post thumbnails if you want.
- [ ] Verify these claims before publishing: "Malarkey" shingles / any certification, "about 2 recycled tires per roof", "community events every month", "magnet-swept for nails", "meet your adjuster on the roof". Remove anything you can't stand behind.
- [ ] No star ratings are shown on purpose. Add a Google rating strip only with your live rating, count and link.
- [ ] Have the privacy policy reviewed, and check SMS consent wording with whoever sends your texts.
- [ ] Test on a real phone: tap Call Now, submit a test lead, check the thank-you screen.
