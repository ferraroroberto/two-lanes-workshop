// Draws window.DECK (slides_en.js or slides_es.js) and moves through it. No server, no build
// step and no request: the deck has to open from the file system, so no module either.
"use strict";

const HIDDEN = "••••";
// A presenter clicker sends Page Down and Page Up; some send the arrows.
const FORWARD = ["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"];
const BACK = ["ArrowLeft", "ArrowUp", "PageUp", "Backspace"];

function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) fill(node, text);
    return node;
}

// Text between backticks is a command or a path.
function fill(node, text) {
    text.split("`").forEach((part, index) => {
        if (!part) return;
        node.appendChild(index % 2 ? element("code", "", part) : document.createTextNode(part));
    });
}

// A slot whose drawing is not in assets/ yet says which file it is waiting for.
function illustration(name, wide) {
    const figure = element("figure", wide ? "art wide" : "art");
    const image = document.createElement("img");
    image.alt = "";
    image.addEventListener("error", () => {
        const empty = element("div", "placeholder");
        empty.append(element("span", "", window.DECK.ui.illustration), element("code", "", `assets/${name}`),
            element("span", "", wide ? "3840 × 2160" : "800 × 800"));
        image.replaceWith(empty);
    });
    image.src = `assets/${name}`;
    figure.appendChild(image);
    return figure;
}

function listing(slide) {
    const list = element(slide.numbered ? "ol" : "ul");
    slide.bullets.forEach((bullet) => list.appendChild(element("li", "", bullet)));
    return list;
}

function labelled(blocks) {
    const list = element("dl");
    blocks.forEach((block) => list.append(element("dt", "", block.label), element("dd", "", block.text)));
    return list;
}

function render(slide) {
    const section = element("section", `slide ${slide.kind}`);
    section.id = slide.id;
    const body = element("div", "body");
    const head = element("p", "kicker");
    if (slide.kicker) head.appendChild(element("span", "", slide.kicker));
    head.appendChild(element("span", "time", slide.time));
    body.append(head, element("h1", "", slide.title));
    if (slide.text) body.appendChild(element("p", "text", slide.text));
    if (slide.password) {
        const passwords = window.DECK_PASSWORDS || {};
        body.appendChild(element("p", "secret", passwords[slide.password] || HIDDEN));
    }
    if (slide.bullets) body.appendChild(listing(slide));
    if (slide.blocks) body.appendChild(labelled(slide.blocks));
    section.appendChild(body);
    if (slide.image) section.appendChild(illustration(slide.image, slide.wide));
    return section;
}

// The slide number stays in the address, so a reload keeps the place.
function show(sections, index) {
    const current = Math.min(Math.max(index, 0), sections.length - 1);
    sections.forEach((section, number) => section.classList.toggle("current", number === current));
    document.getElementById("counter").textContent = `${current + 1} / ${sections.length}`;
    history.replaceState(null, "", `#${current + 1}`);
}

function currentSlide() {
    return (Number.parseInt(location.hash.slice(1), 10) || 1) - 1;
}

function keyTarget(key, last) {
    if (FORWARD.includes(key)) return currentSlide() + 1;
    if (BACK.includes(key)) return currentSlide() - 1;
    if (key === "Home") return 0;
    return key === "End" ? last : null;
}

function start() {
    const sections = window.DECK.slides.map(render);
    document.getElementById("deck").append(...sections);

    document.addEventListener("keydown", (event) => {
        if (event.ctrlKey || event.altKey || event.metaKey) return;
        const target = keyTarget(event.key, sections.length - 1);
        if (target === null) return;
        event.preventDefault();
        show(sections, target);
    });

    for (const [id, step] of [["previous", -1], ["next", 1]]) {
        const button = document.getElementById(id);
        button.addEventListener("click", () => {
            show(sections, currentSlide() + step);
            button.blur();
        });
    }

    window.addEventListener("hashchange", () => show(sections, currentSlide()));
    show(sections, currentSlide());
}

start();
