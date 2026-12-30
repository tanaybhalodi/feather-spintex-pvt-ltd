# Feather Spintex website

A one-page site for a cotton spinning mill. Scrolling moves a film camera through ten realistic rooms, from an open cotton boll to the finished cones and the dispatch bay. The text sits on panels of frosted glass. It is built for phones first and has its own pictures for wide screens.

Plain HTML, CSS and JavaScript. No build step and no libraries.

## Run it

The page loads its pictures with JavaScript, so it needs a small web server:

    python3 -m http.server 8000

Then open http://localhost:8000.

## Files

| File | What it holds |
| --- | --- |
| `index.html` | All the text. Each `<section class="scene">` is one room of the film |
| `css/site.css` | Colors and fonts (at the top), layout, the phone and wide versions |
| `js/shots.js` | The script of the film: camera moves, light shafts and scene changes for every room |
| `js/film.js` | The 3D engine: depth, camera, light, dust, frosted glass |
| `js/page.js` | Scrolling, cards, menu, the thread between the stages |
| `js/pace.js` | Lowers the picture size when a phone cannot keep up |
| `js/form.js` | Inquiry form, catalog notice, draft note |
| `film/` | The rooms. Every room is a set of pictures with a distance map each, once tall for phones and once wide. `share.jpg` is the picture shown with a link |
| `fonts/` | Inter and Montserrat, with their licenses |
| `studio/` | How the rooms are made: Blender scenes in Python and the tools that turn renders into the files in `film/`. The site does not need this folder |

## Before it goes live

1. **Confirm the example figures.** Every unconfirmed figure or claim has `class="confirm"`, and every empty slot has `class="todo"`. The button "details to confirm" in the footer steps through them. Check each one, correct the text, then delete the class. Certifications matter most.
2. **Remove the draft settings.** In `index.html`, delete `class="draft"` from `<body>` and delete the `noindex` line near the top.
3. **Connect the inquiry form.** Put the address of your form service in `INQUIRY_ENDPOINT` at the top of `js/form.js`. Until then the form prepares the inquiry for copying and says that it was not sent.
4. **Add the catalog.** Put the PDF in this folder and swap the "Download Product Catalog" button for a link to it.
5. **Replace the logo.** It is a placeholder drawing in the navigation bar.
6. **Set the link preview.** In `index.html`, write your full web address in front of `film/share.jpg` in the `og:image` line, so WhatsApp and others show the picture.
7. **Leave out `studio/`** when you upload the site to your web host.

## How the film works

Each room was modelled in 3D and rendered with real light, in layers from near to far. Every layer comes with a small picture of distances. `js/film.js` unfolds the layers into 3D surfaces and moves a camera through them, so near things move faster than far ones, on any phone and without a heavy 3D model.

- Older phones, slow connections and data saver get pictures of half the size.
- If a phone cannot keep up, the picture gets coarser until scrolling is smooth again. Phones held at 30 pictures a second by battery saver keep the full sharpness.
- Visitors who ask their device for reduced motion get calm cuts instead of camera moves.
- Without WebGL or JavaScript, the page reads from top to bottom with a still picture of each room.

## Changing a room

You need Python 3.13 with `pip install bpy numpy scipy pillow`.

    cd studio
    python rooms/p_draw.py test 800 8 tall      # quick look, saved in out/prev
    python rooms/p_draw.py plates 13 tall       # final layers for phones, 5 to 10 minutes
    python rooms/p_draw.py plates 13 wide       # final layers for wide screens
    python grade.py full draw-tall draw-wide    # writes the web files into ../film
    python film.py                              # updates ../film/film.json
    node seen.js draw-tall draw-wide            # finds what the camera never sees (needs Playwright)
    python grade.py draw-tall draw-wide         # writes the files again without it, about a third smaller
    python film.py
    python share.py                             # draws ../film/share.jpg again

`python order.py draw-tall` tells in which order the layers of a room should be drawn, `python leads.py draw-tall` how much nearer the page should draw each one. Text and camera moves can be changed without any of this. If a camera move goes further than before, run the last steps from `grade.py full` again.
