// =========================================================================
// tools/templates/cover-foil.typ  --  a cover for TONER FOIL on dark paper
// =========================================================================
// Made for Nightshift Blue covers (2026-12-17): printed in solid black on
// a LASER printer, then gold toner-reactive foil is laid on and run
// through a laminator; the foil sticks only to the toner.
//
// ONE-SIDED: the inside of the cover stays blank, so only the OUTSIDE is
// printed (back cover on the left, front on the right, as imposed).
//
// FOIL-FRIENDLY DESIGN: large type, heavy weights, no hairlines and no
// large solid areas (foil goes speckly on solid areas of textured paper).
//
//   page 1  front    emblem, title, subtitle, author
//   page 2  inside   blank (not printed)
//   page 3  inside   blank (not printed)
//   page 4  back     the number at the foot
// =========================================================================

#let cover-foil(meta, art: none) = {
  set page(width: 3.5in, height: 5in, margin: (x: 0.3in, y: 0.45in))
  set text(font: "Libertinus Serif", fill: black)
  set par(justify: false)

  // ------------------------------------------------------------ 1. FRONT
  v(1fr)
  align(center)[
    #if art != none { image(art, format: "svg", height: 1.45in) ; v(0.22in) }
    #text(size: 24pt, style: "italic", weight: "bold")[#meta.title]
    #v(0.1in)
    #text(size: 12pt, style: "italic", weight: "semibold")[#meta.subtitle]
    #v(0.32in)
    #text(size: 11pt, tracking: 0.14em, weight: "bold")[#upper(meta.author)]
  ]
  v(1.2fr)

  // --------------------------------------------- 2-3. INSIDE, not printed
  pagebreak(); pagebreak()

  // ------------------------------------------------------------ 4. BACK
  pagebreak()
  v(1fr)
  align(center, text(size: 11pt, tracking: 0.14em, weight: "bold")[#upper(meta.number)])
}
