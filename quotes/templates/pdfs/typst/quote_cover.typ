// Insurance Quote Cover Page - Typst Template
// This template is processed by Django template engine first, then compiled by Typst

#set page(
  paper: "us-letter",
  margin: 0pt,
)

#set text(
  font: "Helvetica",
  size: 11pt,
  fill: rgb("#333333")
)

// Large diagonal "SAMPLE" watermark
#place(
  center + horizon,
  rotate(
    -45deg,
    text(
      size: 120pt,
      fill: rgb("#cccccc").transparentize(80%),
      weight: "bold",
      tracking: 10pt
    )[SAMPLE]
  )
)

// Navy blue header
#block(
  fill: rgb("#1e3a5f"),
  inset: (x: 50pt, y: 60pt),
  width: 100%,
  height: 200pt,
)[
  #set text(fill: white)

  // Logo/Company Name
  #text(size: 18pt, weight: "bold", tracking: 2pt)[
    COUNTERPART INSURANCE
  ]

  #v(40pt)

  // Main Title
  #text(size: 48pt, weight: "bold")[
    Management Liability
  ]
  #linebreak()
  #text(size: 48pt, weight: "bold")[
    Quote
  ]

  #v(20pt)

  // Subtitle
  #text(size: 20pt)[
    Comprehensive Protection for Your Business
  ]
]

// Content area
#block(
  inset: (x: 50pt, top: 60pt, bottom: 60pt),
  width: 100%
)[
  // Quote Number Box
  #block(
    fill: rgb("#e8f4f8"),
    inset: 30pt,
    radius: 5pt,
    stroke: (left: 5pt + rgb("#4a9fb8"))
  )[
    #text(
      size: 14pt,
      fill: rgb("#666666"),
      tracking: 1pt,
      weight: "regular"
    )[QUOTE NUMBER]

    #v(10pt)

    #text(
      size: 32pt,
      fill: rgb("#1e3a5f"),
      weight: "bold"
    )[{{ data.quote_number }}]
  ]

  #v(40pt)

  // Info Grid
  #grid(
    columns: (1fr, 1fr),
    gutter: 20pt,

    // Issue Date
    block(
      fill: rgb("#f8f9fa"),
      inset: 20pt,
      radius: 5pt
    )[
      #text(
        size: 12pt,
        fill: rgb("#666666"),
        tracking: 1pt
      )[ISSUE DATE]

      #v(8pt)

      #text(
        size: 18pt,
        fill: rgb("#1e3a5f"),
        weight: 600
      )[{{ data.issue_date }}]
    ],

    // Total Premium
    block(
      fill: rgb("#f8f9fa"),
      inset: 20pt,
      radius: 5pt
    )[
      #text(
        size: 12pt,
        fill: rgb("#666666"),
        tracking: 1pt
      )[TOTAL PREMIUM]

      #v(8pt)

      #text(
        size: 18pt,
        fill: rgb("#1e3a5f"),
        weight: 600
      )[\${{ data.total_premium|floatformat:0 }}]
    ],

    // Insured
    block(
      fill: rgb("#f8f9fa"),
      inset: 20pt,
      radius: 5pt
    )[
      #text(
        size: 12pt,
        fill: rgb("#666666"),
        tracking: 1pt
      )[INSURED]

      #v(8pt)

      #text(
        size: 18pt,
        fill: rgb("#1e3a5f"),
        weight: 600
      )[{{ data.named_insured }}]
    ],

    // Aggregate Limit
    block(
      fill: rgb("#f8f9fa"),
      inset: 20pt,
      radius: 5pt
    )[
      #text(
        size: 12pt,
        fill: rgb("#666666"),
        tracking: 1pt
      )[AGGREGATE LIMIT]

      #v(8pt)

      #text(
        size: 18pt,
        fill: rgb("#1e3a5f"),
        weight: 600
      )[\${{ data.aggregate_limit|floatformat:0 }}]
    ],
  )

  #v(40pt)

  // Coverage Highlights
  #text(
    size: 24pt,
    fill: rgb("#1e3a5f"),
    weight: "bold"
  )[Coverage Highlights]

  #v(20pt)

  {% for coverage_type in data.coverage_types %}
  #block(
    inset: (y: 15pt),
    stroke: (bottom: 1pt + rgb("#e0e0e0"))
  )[
    #text(fill: rgb("#4a9fb8"), weight: "bold")[✓ ]
    #text(size: 16pt)[{{ coverage_type }}]
  ]
  {% endfor %}

  #v(40pt)

  // Underwriters Section
  #block(
    fill: rgb("#1e3a5f"),
    inset: 25pt,
    radius: 5pt,
    width: 100%
  )[
    #set text(fill: white)

    #text(size: 16pt)[Underwritten By:]

    #v(15pt)

    {% for underwriter in data.underwriters %}
    #text(size: 18pt, weight: 600)[{{ underwriter }}]
    #v(10pt)
    {% endfor %}
  ]

  #v(60pt)

  // Footer Note
  #align(center)[
    #text(size: 12pt, fill: rgb("#999999"))[
      This quote is valid for 30 days from the issue date and is subject to underwriting approval.
    ]
  ]
]
