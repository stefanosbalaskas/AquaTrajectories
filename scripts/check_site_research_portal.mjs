// Research website smoke test. Read-only and deterministic; no network access.
import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";

const site = path.resolve("site");
const pages = [
  "index.html",
  "articles/aquaTrajectories.html",
  "articles/quickstart-five-minutes.html",
  "articles/plan-your-experiment.html",
  "articles/scientific-teaching.html",
  "articles/research-laboratory.html",
  "articles/real-fish-data-walkthrough.html",
  "research-geometry.html",
  "research-webr.html",
  "research-multiview.html",
  "research-data-inspector.html",
  "scientific-tracking-lab.html",
  "math-workbench.html",
  "plot-playground.html",
  "experiment-protocol-builder.html",
  "articles/capabilities-and-validation.html",
  "articles/video-to-results.html",
  "articles/experiment-starter-kit.html",
  "articles/identity-occlusion-tutorial.html",
  "articles/research-evidence-dashboard.html",
  "articles/cloud-validation.html",
  "articles/v030-qualification.html",
  "articles/function-atlas.html",
  "articles/reproducible-research-release.html",
  "articles/all-plot-functions.html",
  "articles/publication-visualization-v2.html",
  "synthetic-explorer.html"
];
const extras = [
  "AquaTrajectories-research-starter-v1.zip",
  "AquaTrajectories-v0.1.1.bib",
  "AquaTrajectories-v0.3.0.bib",
  "starter-README.txt",
  "starter-tracks.csv",
  "starter-events.csv",
  "starter-sync-markers.csv",
  "starter-reference-boxes.csv",
  "starter-reference-tracks.csv",
  "starter-physical-xyz-targets.csv",
  "starter-camera-inventory.csv",
  "starter-study-design.csv",
  "synthetic-explorer.js",
  "synthetic-lab.js",
  "plot-gallery-filter.js",
  "scientific-teaching-core.mjs",
  "scientific-tracking-lab.mjs",
  "math-workbench.mjs",
  "plot-playground.mjs",
  "experiment-protocol-builder.mjs",
  "scientific-teaching.css",
  "research-lab.css",
  "native-v0.1.1-tracks.R",
  "native-v0.1.1-kinematics.R",
  "research-geometry-core.mjs",
  "research-geometry.mjs",
  "research-webr.mjs",
  "research-multiview.mjs",
  "research-local-core.mjs",
  "research-inspector.mjs",
  "synthetic-experiment-protocol.md",
  "synthetic-session-manifest.csv",
  "synthetic-explorer.css",
  "cloud-validation-eligibility.svg"
];
const read = p => fs.readFileSync(path.join(site,p), "utf8");
for(const f of [...pages,...extras]) {
  assert.ok(fs.existsSync(path.join(site,f)), "Missing generated site resource: "+f);
  assert.ok(fs.statSync(path.join(site,f)).size > 0,"Empty site resource: "+f);
}
const home=read("index.html");
const qualification=read("articles/v030-qualification.html").replace(/\s+/g," ");
assert.match(home,/Explore aquatic movement with AquaTrajectories 0\.3\.0/);
assert.match(home,/aqt-v030-metrics/);
assert.match(home,/releases\/tag\/v0\.3\.0/);
assert.doesNotMatch(home,/Version 0\.3\.0 publication is pending/);
assert.match(home,/19\/19/);
assert.match(home,/articles\/v030-qualification\.html/);
for(const claim of [/8,768 instrumented records/,/205 documented exports/,/fff8b9e13a3d7fb595f8f7554951514bdb610fc5/,/Keypoint Draft/,/0\/6 accepted/,/CUDA numerical qualification was not executed/,/latest published GitHub release is v0\.3\.0/]) assert.match(qualification,claim,"Missing exact qualification boundary: "+claim);
assert.match(home,/Latest published and engineering-qualified release:/i);
assert.doesNotMatch(home,/official v0\.1\.2 release/i, "Homepage must not promote historical v0.1.2 as current");
// Scientific-safeguard homepage content must be qualified on the exact site artifact.
for (const claim of [/v0\.3\.0 · 205 documented R exports/,/16 reference categories/,/100% measured R expression coverage/,/Evidence safeguards/,/aqt_compare_specifications\.html/,/aqt_measurement_contract\.html/,/aqt_inference_readiness\.html/,/aqt_evidence_report\.html/]) {
  assert.match(home, claim, "Missing scientific-safeguard or release-boundary content: " + claim);
}
for (const fn of ["aqt_compare_specifications", "aqt_measurement_contract", "aqt_inference_readiness", "aqt_evidence_report"]) {
  assert.ok(fs.existsSync(path.join(site, "reference", fn + ".html")), "Missing safeguard reference page: " + fn);
}
assert.match(home,/releases\/tag\/v0\.3\.0/, "Homepage must point to current published GitHub release");
assert.match(home,/M10/, "Homepage must distinguish exact-version real-data replay");
assert.match(home,/65\/65/, "Homepage must report bounded M10 R/Python checks");
assert.match(home,/10\.5281\/zenodo\.24262905/i);
assert.match(home,/10\.5281\/zenodo\.25429639/);
assert.match(qualification,/10\.5281\/zenodo\.25429639/);
assert.match(read("AquaTrajectories-v0.3.0.bib"),/doi = \{10\.5281\/zenodo\.25429639\}/);
assert.match(read("AquaTrajectories-v0.3.0.bib"),/version = \{0\.3\.0\}/);
assert.match(home,/quickstart-five-minutes/);
assert.match(home,/articles\/reproducible-research-release\.html/);
assert.match(home,/experiment-starter-kit/);
assert.match(home,/capabilities-and-validation/);
// New development evidence is separately scoped to the exact integration commit.
// Pandoc wraps prose at arbitrary column boundaries. Normalize whitespace only;
// preserve exact claim text and all link/asset checks.
const cloud=read("articles/cloud-validation.html").replace(/\s+/g," ");
for(const claim of [/0\.3\.0\.9000/,/205 documented exports/,/8,768 instrumented records/,/48 actual CPU inferences/,/0\/6 accepted frames/,/No frame was accepted/,/one independent specimen/,/not detection precision/i]) {
  assert.match(cloud,claim,"Missing bounded development evidence: "+claim);
}
assert.match(home,/articles\/cloud-validation\.html/);
assert.match(home,/cloud-validation-eligibility\.svg/);
assert.match(read("articles/research-evidence-dashboard.html"),/cloud-validation\.html/);
for(const fn of ["aqt_habitat_scene","aqt_habitat_register","aqt_habitat_render_gaussians","aqt_habitat_body_reconstruct","aqt_habitat_physical_gate"]) {
  assert.ok(fs.existsSync(path.join(site,"reference",fn+".html")),"Missing habitat reference: "+fn);
}
assert.match(read("articles/function-atlas.html").replace(/\s+/g," "),/205 exported functions/);
assert.match(read("cloud-validation-eligibility.svg"),/0\/6 accepted/);

const releaseGuide=read("articles/reproducible-research-release.html");
for(const claim of [/100\.0000%/,/17 rows/,/24 workloads/,/10 cm/,/macOS/,/Windows/,/Linux/,/v0\.2\.1/,/65\/65/]) {
  assert.match(releaseGuide, claim, "Missing exact-source release evidence: "+claim);
}
assert.match(read("articles/quickstart-five-minutes.html"),/v0\.3\.0/);
for(const page of ["articles/capabilities-and-validation.html","articles/scientific-status.html","articles/research-evidence-dashboard.html"]) {
  assert.match(read(page),/v0\.2\.1/, "Expected historical v0.2.1 evidence description: "+page);
}
const dashboard=read("articles/research-evidence-dashboard.html");
for(const claim of [/v0\.2\.1/,/188/,/100\.0000%/,/65\/65/,/frozen/i,/underwater XYZ/i]) {
  assert.match(dashboard,claim,"Research evidence dashboard missing bounded current-release statement: "+claim);
}
const start=read("articles/aquaTrajectories.html");
assert.match(start,/v0\.3\.0/);
assert.doesNotMatch(start, /ref\s*=\s*(?:(?:<[^>]*>)*[\s"]*)?v0\.1\.0/, "Get-started guide still asks for old release");
const demo=read("synthetic-explorer.html");
for(const id of ["occlusion-demo","idswitch-demo","learningStatus","frame","fishfilters","lessonPreset","cameraXY","cameraXZ","speedChart","focusFish","quizYes","quizNo","exportCsv","exportSvg"]) {
 assert.ok(demo.includes('id="'+id+'"'),"Missing accessible explorer feature: "+id);
}
assert.match(read("synthetic-explorer.js"),/isMissing/);
assert.match(read("synthetic-explorer.js"),/segmentOpen/);
assert.match(read("synthetic-lab.js"),/AQTExplorerExtension/);
assert.match(demo,/synthetic-lab\.js/);
const csv=read("starter-tracks.csv").trim().split(/\r?\n/);
assert.equal(csv.length,61,"Expected 60 synthetic observations and a header");
assert.ok(csv.some(x=>x.includes("fish03")&&x.includes("FALSE")), "Missing observation fixture absent");
assert.ok(csv[0].includes("observed"));
const xyz=read("starter-physical-xyz-targets.csv").trim().split(/\r?\n/);
assert.equal(xyz.length,1, "XYZ target template must NOT fake surveyed coordinates");

// Audit all locally linked documents and assets in the new generated pages.
// Absolute external links, anchors, data URIs and mailto are deliberately out of scope.
for(const page of pages) {
 const html=read(page);
 assert.match(html,/<h1[ >]/i, "Page lacks an H1: "+page);
 const pageDir=path.posix.dirname(page);
 for(const m of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
   const u=m[1].split(/[?#]/)[0];
   if(!u||/^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(u))continue;
   const normalized=path.posix.normalize(path.posix.join(pageDir,decodeURIComponent(u)));
   assert.ok(!normalized.startsWith("../"), "Unsafe relative link "+page+" -> "+u);
   const p=path.join(site,normalized);
   if(u.endsWith("/"))assert.ok(fs.existsSync(path.join(p,"index.html")), "Broken internal directory "+page+" -> "+u);
   else assert.ok(fs.existsSync(p), "Broken internal file "+page+" -> "+u);
 }
}

// Validate the actual downloadable, uncompressed ZIP central directory.
// Prevents advertising an incomplete or corrupt research starter archive.
const zipped=fs.readFileSync(path.join(site,"AquaTrajectories-research-starter-v1.zip"));
const readU16=(i)=>zipped.readUInt16LE(i), readU32=(i)=>zipped.readUInt32LE(i);
let tail=-1;for(let i=zipped.length-22;i>=Math.max(0,zipped.length-65557);i--){
 if(readU32(i)===0x06054b50){tail=i;break}
}
assert.ok(tail>=0,"Missing ZIP end-of-directory");
const nEntries=readU16(tail+10), directoryOffset=readU32(tail+16);
assert.equal(nEntries,9,"Unexpected ZIP starter file count");
let off=directoryOffset;const entries=new Set();
for(let i=0;i<nEntries;i++){
 assert.equal(readU32(off),0x02014b50,"Bad ZIP central directory");
 assert.equal(readU16(off+10),0,"Non-store compressed ZIP entry");
 const size=readU32(off+24),len=readU16(off+28),extra=readU16(off+30),comment=readU16(off+32);
 const name=zipped.toString("utf8",off+46,off+46+len);
 entries.add(name);
 assert.ok(size>0,"Empty ZIP entry "+name);
 off+=46+len+extra+comment;
}
assert.ok(entries.has("starter-tracks.csv")&&entries.has("starter-README.txt"));
// Ensure Publication Visualization 2.0 actually executes R chunks and publishes
// all four native QC-aware figures; a syntactically valid but unknitted Rmd
// must fail this gate rather than silently shipping raw chunk markup.
const publicationV2=read("articles/publication-visualization-v2.html");
assert.ok(!publicationV2.includes("~{r"),
  "Publication V2 contains literal R Markdown chunk delimiters");
assert.match(publicationV2, /<table\b/i,
  "Publication V2 presets were not evaluated into an HTML table");
const publicationImages=[...publicationV2.matchAll(/<img\b[^>]*\bsrc="([^"]+)"/gi)]
  .map(m=>m[1]);
for (const figure of ["paths","speed","coverage","reasons"]) {
  const match=publicationImages.find(src=>
    src.includes("/figure-html/viz2-"+figure+"-") && /\.(?:png|svg)$/.test(src));
  assert.ok(match, "Missing actual rendered Publication V2 figure: "+figure);
  const file=path.join(site,"articles",match);
  assert.ok(fs.existsSync(file) && fs.statSync(file).size > 1000,
    "Missing/empty Publication V2 plot image file: "+match);
}

const gallery=read("articles/all-plot-functions.html");
const galleryFunctions=Array.from(new Set(
  [...gallery.matchAll(/id="fig-(plot-[a-z0-9-]+)"/g)].map(m=>m[1])));
assert.equal(galleryFunctions.length,22,"Gallery must cover all 22 native plot exports");
assert.match(gallery,/16 native base-R outputs/);
assert.ok(gallery.includes('option value="rgl"'),"3D mode filter missing");
const cards=[...gallery.matchAll(/class="aqt-plot-entry"/g)].length;
assert.equal(cards,22,"Every plot function must have a visible card");
const nativeCards=[...gallery.matchAll(/data-mode="native"/g)].length;
const rglCards=[...gallery.matchAll(/data-mode="rgl"/g)].length;
assert.equal(nativeCards,16,"Expected 16 native figure cards");
assert.equal(rglCards,6,"Expected six explicitly marked rgl input preview cards");
const figures=[...gallery.matchAll(/<img[^>]*>/gi)];
assert.ok(figures.length>=23,"22 figure outputs plus the site logo must be present");
const figureAlts=figures.map(m=>m[0]).join(" ");
assert.match(figureAlts,/Actual plot rendered by aqt_plot_paths/);
assert.match(figureAlts,/Clearly labeled two-dimensional input projection for optional rgl function aqt_plot_voxel3d/);
assert.match(gallery,/plot-gallery-filter\.js/);
const planner=read("articles/plan-your-experiment.html");
for(const id of ["one-camera","two-cameras","existing-recordings","before-recording"]) {
 assert.ok(planner.includes('id="'+id+'"'),"Experiment guide missing "+id);
}
assert.match(home,/plan-your-experiment/);
assert.match(home,/synthetic-explorer/);
assert.ok(home.includes('<meta name="description" content="AquaTrajectories v0.3.0 qualified release:'),"Homepage concise description missing");
assert.equal((home.match(/name="viewport"/g)||[]).length,1);
assert.equal([...gallery.matchAll(/id="code-plot-[a-z0-9-]+"/g)].length,22);
assert.equal([...gallery.matchAll(/data-code-link="true"/g)].length,22);
assert.equal(gallery.split("https://github.com/stefanosbalaskas/AquaTrajectories/blob/v0.1.1/R/").length-1,22,"Expected 22 pinned release source links");
for(const file of ["scientific-tracking-lab.html","math-workbench.html","plot-playground.html","experiment-protocol-builder.html"]){
  const source=read(file);
  assert.match(source,/synthetic/i,"Lab missing synthetic-data disclaimer: "+file);
  assert.match(source,/type="module"/,"Lab missing executable teaching script: "+file);
}
const plotted=read("articles/all-plot-functions.html");
for(const mode of ["paths","ensemble","school"]){
  assert.ok(plotted.includes("../plot-playground.html?mode="+mode),"Missing parameter playground link: "+mode);
}
const exampleManifest=read("synthetic-session-manifest.csv").trim().split(/\r?\n/);
assert.equal(exampleManifest.length,9,"Expected header plus eight blank-valued planning rows");
assert.ok(exampleManifest[0].includes("source_sha256"));

const researchPages=["research-geometry.html","research-webr.html","research-multiview.html","research-data-inspector.html"];
for(const page of researchPages){
 const html=read(page);
 assert.match(html,/synthetic|source/i,"Research lab lacks a limitation label "+page);
 assert.match(html,/type="module"/,"Research lab lacks executable client module "+page);
}
assert.match(home,/research-geometry.html/);
assert.match(home,/research-webr.html/);
assert.match(home,/research-multiview.html/);
assert.match(home,/research-data-inspector.html/);
assert.ok(read("research-webr.mjs").includes("https://webr.r-wasm.org/v0.6.1/webr.mjs"),"Pinned webR CDN import missing");
assert.match(read("research-webr.mjs"),/PostMessage/);
assert.match(read("research-webr.html"),/id="loadNative"/);
assert.ok(read("native-v0.1.1-tracks.R").includes("aqt_tracks <- function"),"Archived R tracks source absent");
assert.ok(read("native-v0.1.1-kinematics.R").includes("aqt_kinematics <- function"),"Archived R kinematics source absent");
for(const name of ["research-multiview.mjs","research-inspector.mjs"]){
 const content=read(name);
 for(const forbidden of ["fetch(", "XMLHttpRequest", "sendBeacon"]) assert.ok(!content.includes(forbidden),"Local research module must not upload files: "+name);
}
console.log("AQT_WEBSITE_RESEARCH_SMOKE_PASS: 11 core pages, 15 assets, 22 plotted functions, internal links and synthetic data guarantees");
