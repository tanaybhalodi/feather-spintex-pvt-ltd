# Feather Spintex website

A one-page site for a cotton spinning mill. Scrolling travels down through a live 3D world and tells one story: a cone of yarn, a cotton boll that opens and is picked, a gin and a press that make the bale, six stages from the blow room to the packed carton, the mill in figures, testing, sustainability, four yarns and a quote form. What one part makes, the next part takes over: nothing is full before its cotton has arrived. The text sits on frosted glass. It is built for phones first.

Plain HTML, CSS and JavaScript with a local copy of three.js. No build step.

## Run it

The page loads its scripts as modules, so it needs a small web server:

    python3 -m http.server 8000

Then open http://localhost:8000.

## Files

| File | What it holds |
| --- | --- |
| `index.html` | All the text. Each `<section class="scene">` is one part of the journey. The comment at the top explains the settings on it |
| `css/site.css` | Colors and fonts (at the top), the glass, buttons, and the phone and wide layouts |
| `js/site.js` | Scroll position, cards, counters, menu and links |
| `js/form.js` | The inquiry form |
| `js/views.js` | Where every scene stands, its background colors, and the camera for wide and for tall screens |
| `js/world.js` | Draws the world: the opening with the cone and its string, and the loose cotton. Loads the other scenes one after the other |
| `js/stages.js`, `card.js`, `draw.js`, `rove.js`, `spin.js`, `wind.js` | The cotton boll, the bale and the six stages |
| `js/harvest.js` | From the plant to the bale: more plants, the gin and the press |
| `js/mill.js`, `test.js`, `green.js`, `yarns.js`, `end.js` | The figures, testing, sustainability, the four yarns and the cones behind the form |
| `js/links.js` | The cotton that travels from one stage to the next |
| `js/kit.js`, `parts.js`, `fiber.js`, `yarn.js`, `cone.js`, `cloth.js`, `plant.js`, `carton.js` | Shared tools: light and drawing, machine parts, cotton, strands, wound yarn, fabric, leaves, cardboard |
| `js/three.module.min.js` | three.js r170, MIT license |
| `img/` | Still pictures for devices without 3D, `share.jpg` for link previews, the grain of the glass, and the land on the globe (Natural Earth, public domain) |
| `fonts/` | Inter and Montserrat, with their licenses |

## Before it goes live

1. **Confirm the example figures.** Every unconfirmed figure or claim in `index.html` has `class="confirm"`, and every empty slot has `class="todo"`. Search for both, correct the text, then delete the class. Certifications matter most.
2. **Let search engines in.** Delete the `noindex` line near the top of `index.html`.
3. **Connect the inquiry form.** Put the address of your form service in `INQUIRY_ENDPOINT` at the top of `js/form.js`. Until then the form prepares the inquiry for copying and says that it was not sent.
4. **Add the catalog.** Put the PDF in this folder and swap the two buttons marked `data-catalog` for links to it.
5. **Replace the logo.** It is a placeholder drawing: `<symbol id="feather">` in `index.html`, and `mark` in `js/carton.js` for the cartons.
6. **Set the link preview.** In `index.html`, write your full web address in front of `img/share.jpg` in the `og:image` line, so WhatsApp and others show the picture.

## Changing things

- **A figure:** change both the number in the text and `data-count`.
- **A yarn's count range:** change the text and `style="--a:20;--b:80"` next to it. The scale runs from Ne 20 to Ne 80.
- **How long a part lasts:** change `--h` on its section. The 3D follows by itself.
- **Background colors:** `SKY` in `js/views.js`. The color of the glass is `data-glass` on the section.
- **A still picture:** if a scene changes, replace its `img/still-*.webp` (900 pixels wide) and write its width divided by its height in `--r`.

## How it behaves

- The first screen is ready first. Every other scene is built in small steps while the page is idle, the nearest one first.
- A device that cannot keep up gets a slightly coarser picture and fewer loose tufts of cotton, step by step, until it runs smoothly.
- If a phone takes the graphics away while another app is open, the page draws everything again when the visitor comes back.
- With reduced motion the journey still follows the scroll, but nothing drifts or spins by itself.
- Without WebGL or JavaScript the same page shows a still picture of every part.
