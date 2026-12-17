// =========================================================================
// tools/templates/cover-minimal.typ  --  a MINIMAL cover, for dark papers
// =========================================================================
// For covers printed on dark stock (e.g. French Paper Construction
// "Nightshift Blue"), where the full cover would be too busy and only a
// few words can be made to show. Four pages, imposed like any cover:
//
//   page 1  front         title, subtitle, author. Nothing else.
//   page 2  inside front  blank
//   page 3  inside back   blank
//   page 4  back          the number ("No. 03") at the foot, centred
//
// `ink` is the one colour used for all text (a parameter so the same file
// can be test-printed in yellow, black, etc.).
// =========================================================================

#let cover-minimal(meta, ink: rgb("#ffe600")) = {
  set page(width: 3.5in, height: 5in, margin: (x: 0.36in, y: 0.5in))
  set text(font: "Libertinus Serif", fill: ink)
  set par(justify: false)

  // ------------------------------------------------------------ 1. FRONT
  // Title block a little above the optical centre; author below it.
  v(1fr)
  align(center)[
    #text(size: (meta.at("cover_title_size", default: 22) - 3) * 1pt, style: "italic", weight: "semibold")[#meta.title]
    #v(0.12in)
    #text(size: 10pt, style: "italic")[#meta.subtitle]
    #v(0.45in)
    #text(size: 9pt, tracking: 0.18em, weight: "semibold")[#upper(meta.author)]
  ]
  v(1.4fr)

  // ----------------------------------------------- 2-3. INSIDE, blank
  pagebreak()
  pagebreak()

  // ------------------------------------------------------------ 4. BACK
  pagebreak()
  v(1fr)
  align(center, text(size: 9pt, tracking: 0.18em, weight: "semibold")[#upper(meta.number)])
}
