// Reflow the HTML into A4 sheets on desktop. Keep the source flow for print and mobile.
(() => {
    // Keep the source flow for headless PDF generation; the screen reflow is only
    // for interactive reading. Chrome headless does not reliably fire beforeprint.
    const pdfMode = /HeadlessChrome/i.test(navigator.userAgent) || location.search.includes("pdf");
    if (pdfMode) return;

    const desktop = matchMedia("screen and (min-width: 801px)");
    const original = [...document.querySelectorAll("body > section.paper-page")];
    const marker = document.createComment("Tese");
    original[0].before(marker);
    let rendered = [];

    function restore() {
        if (!rendered.length) return;
        rendered.forEach(page => page.remove());
        marker.after(...original);
        rendered = [];
    }

    function paginate() {
        if (!desktop.matches || rendered.length) return;
        const sheets = [];
        for (const [index, source] of original.entries()) {
            const content = source.querySelector(":scope > .page-content");
            if (!content) {
                continue;
            }
            let sheet;
            let body;
            function nextSheet() {
                sheet = source.cloneNode(false);
                body = content.cloneNode(false);
                if (sheets.at(-1)?.dataset.source === String(index)) {
                    body.removeAttribute("id");
                    sheet.removeAttribute("id");
                }
                sheet.dataset.source = index;
                sheet.classList.add("a4-sheet");
                sheet.append(body);
                source.before(sheet);
                sheets.push(sheet);
            }
            function fits() {
                return body.getBoundingClientRect().height <= body.clientHeight + 1
                    && body.scrollHeight <= body.clientHeight + 1;
            }
            function add(node) {
                const copy = node.cloneNode(true);
                body.append(copy);
                if (fits()) return;
                copy.remove();
                if (body.children.length) {
                    const tail = body.lastElementChild;
                    const heading = tail.matches("h1,h2,h3,h4") ? tail : null;
                    if (heading) heading.remove();
                    nextSheet();
                    if (heading) body.append(heading);
                }
                body.append(copy);
                if (fits()) return;

                if (node.matches("table") && node.tBodies.length === 1) {
                    copy.remove();
                    let table;
                    function beginTable(continued) {
                        table = node.cloneNode(false);
                        if (continued) table.removeAttribute("id");
                        if (node.caption && !continued) table.append(node.caption.cloneNode(true));
                        if (node.tHead) table.append(node.tHead.cloneNode(true));
                        table.append(node.tBodies[0].cloneNode(false));
                        body.append(table);
                    }
                    beginTable(false);
                    const rows = [...node.tBodies[0].rows];
                    const footer = node.tFoot?.cloneNode(true);
                    for (const [index, row] of rows.entries()) {
                        const rowCopy = row.cloneNode(true);
                        table.tBodies[0].append(rowCopy);
                        const last = index === rows.length - 1;
                        if (last && footer) table.append(footer);
                        if (fits()) continue;
                        if (last && footer) footer.remove();
                        rowCopy.remove();
                        nextSheet();
                        beginTable(true);
                        table.tBodies[0].append(rowCopy);
                        if (last && footer) table.append(footer);
                    }
                    return;
                }
                if (node.matches("div,ul,ol") && node.children.length > 1) {
                    copy.remove();
                    for (const [index, child] of [...node.children].entries()) {
                        const wrapper = node.cloneNode(false);
                        wrapper.removeAttribute("id");
                        if (wrapper.matches("ol")) wrapper.start = node.start + index;
                        wrapper.append(child.cloneNode(true));
                        add(wrapper);
                    }
                }
            }
            nextSheet();
            for (const child of content.children) add(child);
        }
        original.forEach(page => page.remove());
        rendered = sheets;
    }

    desktop.addEventListener("change", () => desktop.matches ? paginate() : restore());
    addEventListener("beforeprint", restore);
    addEventListener("afterprint", paginate);
    if (document.readyState === "complete") paginate();
    else addEventListener("load", paginate, {once: true});
})();
