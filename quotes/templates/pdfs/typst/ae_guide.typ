// A&E Appetite Guide - Modern Filled Version
// Beautiful, modern design with gradients and visual hierarchy

#set page(
  paper: "us-letter",
  margin: (x: 0cm, y: 0cm),
  fill: rgb("#f8f9fa")
)

#set text(
  font: "Helvetica",
  size: 10.5pt,
  fill: rgb("#2c3e50")
)

// Compact modern header
#place(
  top,
  block(
    width: 100%,
    height: 70pt,
    [
      // Deep blue to teal gradient background
      #rect(
        fill: gradient.linear(
          rgb("#0f2744"),
          rgb("#1e3a5f"),
          rgb("#2d5a7b"),
          angle: 45deg
        ),
        width: 100%,
        height: 70pt
      )

      // Decorative accent bar
      #place(
        left + top,
        rect(
          fill: rgb("#4a9fb8"),
          width: 6pt,
          height: 70pt
        )
      )

      // Header content - compact
      #place(
        dx: 50pt,
        dy: 22pt,
        [
          #set text(fill: white)
          #text(size: 20pt, weight: "bold")[A&E Appetite Guide]
          #h(10pt)
          #text(size: 10pt, fill: rgb("#a8d5e2"))[Architecture & Engineering Professional Liability]
        ]
      )
    ]
  )
)

// Main content starts after header
#v(85pt)

// Content area with modern card layout
#block(
  width: 100%,
  inset: (x: 60pt),
  [
    // Field 1: Firm Name - Compact
    #block(
      width: 100%,
      [
        #rect(
          fill: white,
          width: 100%,
          radius: 6pt,
          stroke: 1pt + rgb("#e0e6ed"),
          inset: (x: 18pt, y: 12pt),
          [
            #box(
              fill: gradient.linear(rgb("#4a9fb8"), rgb("#5eafc7"), angle: 45deg),
              radius: 50%,
              width: 24pt,
              height: 24pt,
              [
                #place(center + horizon, text(size: 12pt, fill: white, weight: "bold")[1])
              ]
            )
            #h(12pt)
            #box(
              baseline: 15%,
              [
                #text(size: 10pt, weight: "bold", fill: rgb("#1e3a5f"))[Firm Name: ]
                #text(size: 11pt, fill: rgb("#2c3e50"), weight: "bold")[{{ firm_name }}]
              ]
            )
          ]
        )
      ]
    )

    #v(16pt)

    // Field 2: Annual Revenue - Compact
    #block(
      width: 100%,
      [
        #rect(
          fill: white,
          width: 100%,
          radius: 6pt,
          stroke: 1pt + rgb("#e0e6ed"),
          inset: (x: 18pt, y: 12pt),
          [
            #box(
              fill: gradient.linear(rgb("#4a9fb8"), rgb("#5eafc7"), angle: 45deg),
              radius: 50%,
              width: 24pt,
              height: 24pt,
              [
                #place(center + horizon, text(size: 12pt, fill: white, weight: "bold")[2])
              ]
            )
            #h(12pt)
            #box(
              baseline: 15%,
              [
                #text(size: 10pt, weight: "bold", fill: rgb("#1e3a5f"))[Annual Revenue: ]
                #text(size: 11pt, fill: rgb("#2c3e50"), weight: "bold")[\${{ annual_revenue|floatformat:0 }}]
              ]
            )
          ]
        )
      ]
    )

    #v(16pt)

    // Field 3: Project Type - Compact
    #block(
      width: 100%,
      [
        #rect(
          fill: white,
          width: 100%,
          radius: 6pt,
          stroke: 1pt + rgb("#e0e6ed"),
          inset: (x: 18pt, y: 12pt),
          [
            #box(
              fill: gradient.linear(rgb("#4a9fb8"), rgb("#5eafc7"), angle: 45deg),
              radius: 50%,
              width: 24pt,
              height: 24pt,
              [
                #place(center + horizon, text(size: 12pt, fill: white, weight: "bold")[3])
              ]
            )
            #h(12pt)
            #box(
              baseline: 15%,
              [
                #text(size: 10pt, weight: "bold", fill: rgb("#1e3a5f"))[Primary Project Type: ]
                #text(size: 11pt, fill: rgb("#2c3e50"), weight: "bold")[{{ project_type }}]
              ]
            )
          ]
        )
      ]
    )

    #v(16pt)

    // Field 4: Number of Professionals - Compact
    #block(
      width: 100%,
      [
        #rect(
          fill: white,
          width: 100%,
          radius: 6pt,
          stroke: 1pt + rgb("#e0e6ed"),
          inset: (x: 18pt, y: 12pt),
          [
            #box(
              fill: gradient.linear(rgb("#4a9fb8"), rgb("#5eafc7"), angle: 45deg),
              radius: 50%,
              width: 24pt,
              height: 24pt,
              [
                #place(center + horizon, text(size: 12pt, fill: white, weight: "bold")[4])
              ]
            )
            #h(12pt)
            #box(
              baseline: 15%,
              [
                #text(size: 10pt, weight: "bold", fill: rgb("#1e3a5f"))[Licensed Professionals: ]
                #text(size: 11pt, fill: rgb("#2c3e50"), weight: "bold")[{{ num_professionals }}]
              ]
            )
          ]
        )
      ]
    )
  ]
)

// Compact footer with gradient
#place(
  bottom,
  block(
    width: 100%,
    [
      // Decorative gradient bar
      #rect(
        fill: gradient.linear(
          rgb("#4a9fb8"),
          rgb("#1e3a5f"),
          angle: 90deg
        ),
        width: 100%,
        height: 3pt
      )

      // Footer content
      #rect(
        fill: rgb("#1e3a5f"),
        width: 100%,
        height: 30pt,
        [
          #set text(size: 8pt, fill: white)
          #place(
            dx: 50pt,
            dy: 11pt,
            [
              #text(weight: "bold")[A&E Appetite Guide]
              #h(5pt)
              #text(fill: rgb("#a8d5e2"))[•]
              #h(5pt)
              #text(fill: rgb("#a8d5e2"))[Completed Form]
            ]
          )
          #place(
            dx: 400pt,
            dy: 11pt,
            [
              #text(size: 7pt, fill: rgb("#7fb3d5"))[© 2025 Professional Liability]
            ]
          )
        ]
      )
    ]
  )
)
