# Craft rules

`screens` follows these rules in each stage that draws or writes the look: the directions of stage 2, the style guide draft of stage 3, and the screens of stage 4. They hold on a canvas and in local mode.

## What wins over these rules

- A reference of the brief (a site, a screenshot, a brand asset, an existing UI), or a line of Decisions. When the user asks for a look that this file lists, draw it, and record the decision in Decisions.
- The landed style guide (`design.style` is `true`). These rules then apply only to what the task adds.
- On a canvas: the Design type's instructions and its design system. These rules then hold only for what they leave open.

## Default looks to avoid

A model draws these looks when nothing tells it otherwise. They make a screen look generated. Use one only when a reference of the brief, a line of Decisions, the landed style guide, or the design system on a canvas asks for it:

- Text filled with a gradient.
- A purple or violet gradient, or a cyan glow on a dark background.
- A cream or beige background as the only source of character.
- A card inside a card.
- A colored bar on one side of a rounded box.
- An icon in a rounded tile above every heading.
- A small uppercase label above a heading.
- Section numbers such as `01`, `02`, `03`.
- A glow shadow, or a thin border together with a wide soft shadow.
- The same space between all elements. Use the steps of the spacing scale to show which elements belong together.
- Gray text on a colored surface.
- An emoji as an icon.
- A monospace font only to look technical.

## Choices that need a reason

- **Fonts.** Do not take a family only because it is the usual default, such as Inter, Roboto, Geist, or Space Grotesk. The Direction section of the style guide names the reason for each family in a few words.
- **Accent color.** Use one accent color, for the main action and little else. A second accent color needs a role of its own in the Colors section.
