# Frontend UI Design Rules

Given the product philosophy—a minimal, opinionated Digital Project Secretary—the UI should feel like Linear, Notion, GitHub, Raycast, and Arc Browser. The interface should disappear behind the work and reinforce the application's focus on structured knowledge and consistency.

## Design Philosophy

- **Consistency over Creativity:** Every screen must belong to the same application. Never redesign a component just because it appears in a different feature.
- **Design Systems First:** Never create one-off components. Every UI element must use an existing component, extend it, or become a reusable component.
- **Follow the Design Tokens:** Never hardcode colors, spacing, typography, radius, shadows, or transitions. Use the design tokens defined in `index.css`.
- **One Primary Action Per Screen:** E.g. "Create Project", "Save". Avoid competing primary buttons.
- **Limit Visual Hierarchy:** Use only Primary, Secondary, Muted.
- **Whitespace Is a Feature:** Generous spacing improves readability. Never fill empty space just because it exists.
- **Prefer Simple Layouts:** Use predictable layouts. Avoid decorative arrangements.
- **Every Component Has One Purpose:** Buttons trigger actions, cards group info. Avoid multi-purpose components.
- **Use Progressive Disclosure:** Reveal complexity only when needed.
- **Don't Rely on Color Alone:** Important state must be understandable through icon, label, text, position.

## Typography

- **Use One Font Family:** One sans-serif font (Geist/Inter). Monospace only for code/IDs/technical values.
- **Limit Font Sizes:** Use strict scale (`xs`, `sm`, `base`, `lg`, `xl`, `2xl`, `3xl`). Avoid arbitrary sizes.
- **Use Font Weight for Hierarchy:** Hierarchy comes primarily from weight, size, spacing, not colors.
- **Avoid Long Paragraphs:** Prefer bullets, sections, and scannable descriptions.

## Colors

- **Neutral First:** Most of the UI should use neutral colors.
- **Semantic Colors Only:** Green=success, Red=danger. Never reuse semantic colors for decoration.
- **One Brand Color:** Use `#27272A` (zinc-800) token as the primary brand color. No extra accent colors.

## Components

- **One Radius Scale:** Use consistent corner radii (defined in tokens).
- **One Shadow Scale:** Shadows indicate elevation only. No decorative shadows.
- **Icons Follow One Style:** Use a single icon library (lucide-react). Keep stroke width and size consistent.
- **Buttons Are Predictable:** Primary, Secondary, Danger look identical everywhere.
- **Inputs Behave Identically:** Same height, padding, focus, validation, disabled states.
- **Empty States Are Helpful:** Answer: What happened? Why? What should I do next?

## Layout

- **Use an 8px Grid:** Every spacing value must be a multiple of the spacing scale.
- **Alignment Before Decoration:** Perfect alignment matters more than decorative elements.
- **Keep Page Structure Consistent:** Standard flow: Header -> Toolbar -> Content -> Optional Sidebar.
- **Avoid Nested Scroll Areas:** Prefer one primary scrolling region.

## Motion & Interaction

- **Motion Has Purpose:** Animate appearance, disappearance, state change, hierarchy. No decorative motion.
- **Keep Motion Fast:** 120–200ms.
- **Minimize Clicks:** Optimize the most common workflows.
- **Destructive Actions Require Confirmation:** Always confirm deleting, archiving, removing.
- **Keyboard First:** Every important action accessible via keyboard.
- **Immediate Feedback:** Loading, success, error states must be visible instantly.

## Accessibility & Performance

- **Never Sacrifice Accessibility:** Contrast, focus indicators, keyboard navigation, screen reader support.
- **Touch Targets:** Comfortable clicking on touch devices.
- **Design for Speed:** Fast interfaces feel more premium. Avoid heavy gradients, illustrations, complex effects.
- **Skeletons Over Spinners:** Prefer skeleton loading for page content. Spinners only for short isolated actions.

## Product Philosophy

- **Information Before Decoration:** Content must be more prominent than visual effects.
- **Opinionated UI:** Choose sensible defaults. Don't expose every possible customization.
- **The Three Questions:** Within 5 seconds, users should know: 1. Where am I? 2. What can I do here? 3. What should I do next?

**The Golden Rule:**
> If a design decision makes the interface look more impressive but less predictable, choose predictability.
