# Feather Spintex website

A one-page site with layered parallax scrolling that follows cotton from bale to cone. Plain HTML, CSS and JavaScript, with no build step and no libraries.

## Run it

Open `index.html` in a browser, or serve the folder:

    python3 -m http.server 8000

## Files

| File | What it holds |
| --- | --- |
| `index.html` | All the text and the page structure |
| `styles.css` | Colors and fonts (at the top), then one block per section |
| `script.js` | Menu, parallax, the drawn thread, counters, inquiry form |
| `img/` | Pictures, already split into depth layers. They are computer-made illustrations, not photographs |

## Before it goes live

1. **Confirm the example figures.** Every unconfirmed figure or claim has `class="confirm"`, and every empty slot has `class="todo"`. Check each one, correct the text, then delete the class. Certifications matter most.
2. **Remove the draft settings.** In `index.html`, delete `class="draft"` from `<body>` and delete the `noindex` line near the top.
3. **Connect the inquiry form.** Put your form service's address in `INQUIRY_ENDPOINT` at the top of `script.js`. Until then the form prepares the inquiry for copying and says it was not sent.
4. **Add the catalog.** Put the PDF in this folder and swap the "Download Product Catalog" button for a link to it. The note in `script.js` shows the line to use.
5. **Replace the logo.** It is a placeholder drawing in the navigation bar.

## How the parallax works

Each moving layer has a `data-speed` value in the HTML. Bigger numbers drift further, and a minus sign reverses the direction. Phones use half the drift. Visitors who ask their device for reduced motion get a still page.
