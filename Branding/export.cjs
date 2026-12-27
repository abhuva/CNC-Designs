// Run after the site build. Playwright is needed only for these optional exports.
const {chromium} = require("playwright");
const {readFileSync, writeFileSync} = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");

const file = name => path.join(__dirname, name);
const url = name => pathToFileURL(file(name)).href;
const master = readFileSync(file("EigenArts.svg"), "utf8");

async function exportLogos(browser) {
  const page = await browser.newPage({reducedMotion: "reduce"});
  await page.goto(url("../site/index.html"));
  await page.locator(".brand").hover();
  const capy = await page.locator(".brand.settled .climber").evaluate(svg => {
    const pose = svg.cloneNode(true);
    // Keep only the resting animal. Freeze its pose without scripts or CSS.
    pose.querySelectorAll(".shadow,.fruit-shadow,.loose-fruit,.awake,.upper-back,.rump,.pads")
      .forEach(element => element.remove());
    for (const element of pose.querySelectorAll("*")) {
      element.removeAttribute("style");
      element.removeAttribute("class");
    }
    const group = document.createElementNS(svg.namespaceURI, "g");
    group.id = "capybara";
    group.setAttribute("transform", "translate(0 -226)");
    group.setAttribute("fill-rule", "nonzero");
    for (const attr of ["fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"])
      group.setAttribute(attr, svg.getAttribute(attr));
    group.append(...pose.childNodes);
    return new XMLSerializer().serializeToString(group);
  });

  const mark = await page.evaluate(source => {
    const svg = new DOMParser().parseFromString(source, "image/svg+xml").documentElement;
    svg.setAttribute("viewBox", "72 80 412 412");
    svg.setAttribute("width", "412");
    svg.setAttribute("height", "412");
    svg.querySelector("title").textContent = "EigenArts mark";
    svg.querySelector("#igen").remove();
    svg.querySelector("#Arts").remove();
    return new XMLSerializer().serializeToString(svg);
  }, master);
  const black = source => source.replace(/#170950|#ff6800/g, "#000000");
  const playful = master.replace('height="444" viewBox="72 76 1392 444"', 'height="456" viewBox="72 64 1392 456"')
    .replace("</svg>", "  " + capy + "\n</svg>");
  const icon = mark.replace("#170950", "#ffffff").replace("<title>",
    '<rect x="72" y="80" width="412" height="412" rx="88" fill="#170950"/>\n  <title>');
  function write(name, data) {
    const clean = data.replace(/&#10; */g, " ").replace(/^[ \t]+$/gm, "")
      .replace(/\r?\n(?:\r?\n)+/g, "\n").trimEnd();
    writeFileSync(file(name), clean + "\n");
  }
  write("../website/assets/mark.svg", icon);
  const variants = {
    "EigenArts": master,
    "EigenArts-black": black(master),
    "EigenArts-mark": mark,
    "EigenArts-mark-black": black(mark),
    "EigenArts-capybara": playful,
  };
  for (const [name, source] of Object.entries(variants)) {
    if (name !== "EigenArts") write(name + ".svg", source);
    await page.goto(url(name + ".svg"));
    const {width, height} = await page.evaluate(() => {
      if (document.querySelector("parsererror, image, script, text"))
        throw new Error("Expected an independent vector illustration");
      const {width, height} = document.documentElement.viewBox.baseVal;
      return {width, height};
    });
    const scale = width === height ? 5 : 3;
    await page.setViewportSize({width: width * scale, height: height * scale});
    await page.evaluate(() => {
      document.documentElement.setAttribute("width", "100%");
      document.documentElement.setAttribute("height", "100%");
    });
    await page.screenshot({path: file(name + ".png"), omitBackground: true});
  }
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try { await exportLogos(browser); }
  finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
