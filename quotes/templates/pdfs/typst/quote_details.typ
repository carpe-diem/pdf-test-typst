// Insurance Quote Details Page - Typst Template
// This template is processed by Django template engine first, then compiled by Typst

#set page(
  paper: "us-letter",
  margin: (x: 1.5cm, y: 2cm),
  footer: [
    #set text(9pt, fill: rgb("#999999"))
    #grid(
      columns: (1fr, 1fr),
      align: (left, right),
      [© 2025 Counterpart Insurance],
      [Page 2]
    )
  ]
)

#set text(
  font: "Helvetica",
  size: 10pt,
  fill: rgb("#333333")
)

// Watermark for details page too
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

// Page Header with quote info
#block(
  fill: rgb("#1e3a5f"),
  inset: 20pt,
  radius: 5pt,
  width: 100%
)[
  #set text(fill: white)

  #grid(
    columns: (1fr, 1fr),
    gutter: 15pt,

    // Left column
    block[
      #text(size: 9pt)[Quote Number]
      #v(3pt)
      #text(size: 11pt, weight: "bold")[{{ data.quote_number }}]

      #v(10pt)

      #text(size: 9pt)[Issue Date]
      #v(3pt)
      #text(size: 11pt, weight: "bold")[{{ data.issue_date }}]
    ],

    // Right column
    block[
      #text(size: 9pt)[Named Insured]
      #v(3pt)
      #text(size: 11pt, weight: "bold")[{{ data.named_insured }}]

      {% if data.dba %}
      #v(10pt)
      #text(size: 9pt)[DBA]
      #v(3pt)
      #text(size: 11pt, weight: "bold")[{{ data.dba }}]
      {% endif %}
    ]
  )
]

#v(30pt)

// Section 1: Named Insured and Address
#text(
  size: 14pt,
  fill: rgb("#1e3a5f"),
  weight: "bold"
)[Item 1: Named Insured and Address]

#v(8pt)

#line(length: 100%, stroke: 2pt + rgb("#4a9fb8"))

#v(15pt)

#block(
  fill: rgb("#f8f9fa"),
  inset: 15pt,
  radius: 4pt,
  stroke: (left: 4pt + rgb("#4a9fb8"))
)[
  #text(size: 12pt, weight: "bold")[{{ data.named_insured }}]

  {% if data.dba %}
  #v(5pt)
  #text[DBA: {{ data.dba }}]
  {% endif %}

  #v(5pt)

  #block[
    {{ data.address.street }}
    #linebreak()
    {{ data.address.city }}, {{ data.address.state }} {{ data.address.zip }}
  ]
]

#v(25pt)

// Section 2: Policy Period
#text(
  size: 14pt,
  fill: rgb("#1e3a5f"),
  weight: "bold"
)[Item 2: Policy Period]

#v(8pt)

#line(length: 100%, stroke: 2pt + rgb("#4a9fb8"))

#v(15pt)

#block(
  fill: rgb("#f8f9fa"),
  inset: 15pt,
  radius: 4pt,
  stroke: (left: 4pt + rgb("#4a9fb8"))
)[
  *From:* {{ data.policy_period.start }} 12:01 AM
  #linebreak()
  *To:* {{ data.policy_period.end }} 12:01 AM
]

#v(25pt)

// Section 3: Coverage Types
#text(
  size: 14pt,
  fill: rgb("#1e3a5f"),
  weight: "bold"
)[Item 3: Coverage Types]

#v(8pt)

#line(length: 100%, stroke: 2pt + rgb("#4a9fb8"))

#v(15pt)

#block(
  fill: rgb("#f8f9fa"),
  inset: 15pt,
  radius: 4pt,
  stroke: (left: 4pt + rgb("#4a9fb8"))
)[
  {% for coverage in data.coverage_types %}
  #block(inset: (y: 8pt))[
    #text(fill: rgb("#4a9fb8"), size: 15pt)[☑ ]
    {{ coverage }}
  ]
  {% endfor %}
]

#v(25pt)

// Section 4: Coverage Options and Premium
#text(
  size: 14pt,
  fill: rgb("#1e3a5f"),
  weight: "bold"
)[Item 4: Coverage Options and Premium]

#v(8pt)

#line(length: 100%, stroke: 2pt + rgb("#4a9fb8"))

#v(15pt)

// Coverage Table
#table(
  columns: (2.5fr, 1fr, 1fr, 1fr),
  stroke: none,
  fill: (x, y) => if y == 0 { rgb("#e8f4f8") } else { none },
  inset: (x: 8pt, y: 12pt),

  // Header row
  [#text(weight: "bold", fill: rgb("#1e3a5f"))[Insuring Agreement]],
  [#text(weight: "bold", fill: rgb("#1e3a5f"))[Limit]],
  [#text(weight: "bold", fill: rgb("#1e3a5f"))[Retention]],
  [#text(weight: "bold", fill: rgb("#1e3a5f"))[Premium]],

  // Data rows
  {% for option in data.coverage_options %}
  table.hline(stroke: 1pt + rgb("#e0e0e0")),

  [*{{ option.insuring_agreement }}*],
  [#align(right)[\${{ option.limit|floatformat:0 }}]],
  [#align(right)[\${{ option.retention|floatformat:0 }}]],
  [#align(right)[\${{ option.premium|floatformat:0 }}]],
  {% endfor %}

  table.hline(stroke: 2pt + rgb("#1e3a5f")),
)

#v(20pt)

// Total Box
#block(
  fill: rgb("#1e3a5f"),
  inset: 20pt,
  radius: 5pt,
  width: 100%
)[
  #set text(fill: white)

  #grid(
    columns: (1fr, auto),
    gutter: 20pt,

    [Aggregate Limit:],
    [#text(size: 11pt)[\${{ data.aggregate_limit|floatformat:0 }}]],

    [#v(10pt)],
    [#v(10pt)],

    [#line(length: 100%, stroke: 2pt + white.transparentize(70%))],
    [#line(length: 100%, stroke: 2pt + white.transparentize(70%))],

    [#v(10pt)],
    [#v(10pt)],

    [#text(size: 16pt, weight: "bold")[Total Annual Premium:]],
    [#text(size: 16pt, weight: "bold")[\${{ data.total_premium|floatformat:0 }}]],
  )
]
