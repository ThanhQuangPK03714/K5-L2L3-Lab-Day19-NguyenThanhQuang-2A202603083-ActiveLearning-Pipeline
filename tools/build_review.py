"""Build the local, decision-neutral annotation review page and zoom crops."""
from __future__ import annotations

import csv
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "docs/qa"
ASSETS = QA / "review_assets"
MANIFEST = QA / "corrections_proposed.json"
FOCUS = ["d19_051", "d19_060", "d19_125", "d19_157", "d19_237", "d19_084", "d19_272"]
UNRESOLVED = {"NEEDS_REVIEW", "PROPOSED_PENDING_COACH"}
COLORS = {"car": "#20b8ff", "truck": "#ff9c2a", "pedestrian": "#fb4d83"}


def load_xml(round_name):
    path = ROOT / "labels" / f"{round_name}.xml"
    tree = ET.parse(path)
    return {Path(i.get("name")).stem: [
        {"class": b.get("label"), "box": [float(b.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")]}
        for b in i.findall("box")] for i in tree.getroot().findall(".//image")}


def source_path(image_id, round_name):
    split = "test" if round_name == "test" else "pool"
    return ROOT / "data" / split / "images" / f"{image_id}.jpg"


def draw_boxes(image, boxes, candidate=None):
    image = image.copy().convert("RGB")
    draw = ImageDraw.Draw(image)
    for row in boxes:
        x1, y1, x2, y2 = row["box"]
        color = COLORS.get(row["class"], "#20b8ff")
        draw.rectangle((x1, y1, x2, y2), outline=color, width=2)
        draw.text((x1 + 1, max(0, y1 - 12)), row["class"], fill=color)
    if candidate:
        coords = candidate.get("proposed_coordinates_xyxy")
        action = candidate.get("action")
        if coords and action in ("ADD_BOX", "UPDATE_BOX"):
            box = [float(coords[k]) for k in ("xtl", "ytl", "xbr", "ybr")]
            color = COLORS.get(candidate.get("proposed_class") or candidate.get("current_class"), "#f5ef45")
            draw.rectangle(box, outline=color, width=3)
            draw.text((box[0] + 1, max(0, box[1] - 13)), "PROPOSED", fill=color)
        if coords and action == "REMOVE_BOX":
            box = [float(coords[k]) for k in ("xtl", "ytl", "xbr", "ybr")]
            draw.rectangle(box, outline="#ff476f", width=3)
            draw.text((box[0] + 1, max(0, box[1] - 13)), "PROPOSED REMOVE", fill="#ff476f")
    return image


def crop_image(image, boxes, case):
    all_coords = [r["box"] for r in boxes]
    proposed = case.get("proposed_coordinates_xyxy")
    if proposed:
        all_coords.append([float(proposed[k]) for k in ("xtl", "ytl", "xbr", "ybr")])
    if case["image_id"] == "d19_137":
        all_coords.append([255, 120, 286, 166])
    if case["image_id"] == "d19_249":
        all_coords = [[75, 55, 405, 280]]
    if not all_coords:
        all_coords = [[0, 0, image.width, image.height]]
    x1 = min(b[0] for b in all_coords); y1 = min(b[1] for b in all_coords)
    x2 = max(b[2] for b in all_coords); y2 = max(b[3] for b in all_coords)
    pad_x = max(18, (x2-x1) * 0.6); pad_y = max(18, (y2-y1) * 0.6)
    bounds = (max(0, int(x1-pad_x)), max(0, int(y1-pad_y)), min(image.width, int(x2+pad_x)), min(image.height, int(y2+pad_y)))
    crop = image.crop(bounds)
    scale = min(4, max(1, 700 / max(crop.size)))
    return crop.resize((int(crop.width*scale), int(crop.height*scale)), Image.Resampling.LANCZOS)


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cases = [entry.copy() for entry in manifest if entry.get("status") in UNRESOLVED]
    cases.sort(key=lambda c: (0 if c["image_id"] in FOCUS else 1, FOCUS.index(c["image_id"]) if c["image_id"] in FOCUS else c["image_id"]))
    xml_data = {r: load_xml(r) for r in ("test", "round0", "round1", "round2")}
    ASSETS.mkdir(parents=True, exist_ok=True)
    cards = []
    for case in cases:
        image_id = case["image_id"]
        round_name = case.get("round")
        src = source_path(image_id, round_name)
        im = Image.open(src).convert("RGB")
        current = xml_data[round_name].get(image_id, [])
        base = f"{image_id}_{round_name}"
        files = {"original": f"review_assets/{base}_original.jpg",
                 "current": f"review_assets/{base}_current.jpg",
                 "proposed": f"review_assets/{base}_proposed.jpg",
                 "crop": f"review_assets/{base}_crop.jpg"}
        im.save(QA / files["original"], quality=92)
        draw_boxes(im, current).save(QA / files["current"], quality=92)
        display_case = dict(case)
        if case.get("action") == "REMOVE_BOX" and not display_case.get("proposed_coordinates_xyxy"):
            display_case["proposed_coordinates_xyxy"] = case.get("current_coordinates_xyxy")
        draw_boxes(im, current, display_case).save(QA / files["proposed"], quality=92)
        crop_image(im, current, case).save(QA / files["crop"], quality=92)
        for annotation in current:
            annotation["height_px"] = round(annotation["box"][3] - annotation["box"][1], 2)
        coords = case.get("current_coordinates_xyxy")
        current_height = round(float(coords["ybr"])-float(coords["ytl"]), 2) if coords else None
        prop = case.get("proposed_coordinates_xyxy")
        if case.get("action") == "REMOVE_BOX" and not prop:
            prop = coords
            case["review_proposed_coordinates_xyxy"] = prop
        if case.get("action") == "NEEDS_REVIEW" and not coords:
            coords = next((b["box"] for b in current), None)
            if coords:
                coords = dict(zip(("xtl", "ytl", "xbr", "ybr"), coords))
                case["review_current_coordinates_xyxy"] = coords
                current_height = round(float(coords["ybr"])-float(coords["ytl"]), 2)
        prop_height = round(float(prop["ybr"])-float(prop["ytl"]), 2) if prop else None
        if image_id in ("d19_051", "d19_060"):
            guideline = "§1–3: truck subtype; box encloses visible extent; minimum height 16 px. Candidate is exactly at threshold."
        elif image_id in ("d19_125", "d19_157"):
            guideline = "§1–3: standalone trailers are excluded; for a trailer obscuring a tow vehicle, label only the tow vehicle if its class is identifiable."
        elif image_id == "d19_272":
            guideline = "§1–3: cargo/service body without side windows maps to truck; passenger/windowed van maps to car. Apply subtype policy consistently."
        elif image_id in ("d19_084", "d19_237"):
            guideline = "§2–3: box visible extent only; clipped objects stop at image edge; annotate separately identifiable objects. Overlap alone does not establish duplication."
        else:
            guideline = "§1–3: class definitions, visible extent, 16 px minimum, and identifiable partially occluded objects."
        case["review_assets"] = files
        case["current_annotations"] = current
        case["coordinate_height_px"] = {"current_box": current_height, "proposed_box": prop_height}
        case["guideline_relevance"] = guideline
        case["review_decision"] = "NEEDS_REVIEW"
        case["reviewer_explanation"] = ""
        cards.append(case)
    json_data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    page = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Day 19 annotation review</title>
<style>body{margin:0;background:#111722;color:#eaf0f7;font:15px/1.5 system-ui}header{position:sticky;top:0;background:#182333;padding:14px 4vw;z-index:2;border-bottom:1px solid #344357}h1{margin:0;font-size:22px}.bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap}main{max-width:1450px;margin:auto;padding:20px}.card{background:#1a2635;border:1px solid #344357;border-radius:12px;padding:18px;margin:18px 0}.imgs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.imgs img{width:100%;height:auto;background:#0b1018;border-radius:6px}.imgs figure{margin:0}.imgs figcaption{color:#9fb1c7;font-size:13px}dt{font-weight:700;color:#9fc5ef;margin-top:10px}dd{margin:0;white-space:pre-wrap}.meta{display:grid;grid-template-columns:1fr 1fr;gap:10px}.decision{display:flex;gap:16px;flex-wrap:wrap;padding:14px 0}.decision label{padding:7px 12px;background:#24364a;border-radius:8px}textarea,input{background:#111a26;color:white;border:1px solid #50627a;padding:9px;border-radius:6px}.explain{width:min(100%,700px);min-height:54px}button{background:#47a6f4;border:0;padding:10px 16px;border-radius:7px;font-weight:700;cursor:pointer}.hint{color:#b8c6d7}.tag{color:#ffdb77} @media(max-width:800px){.imgs{grid-template-columns:1fr 1fr}.meta{grid-template-columns:1fr}}</style></head><body>
<header><div class="bar"><h1>Day 19 — unresolved annotation review</h1><span id="count"></span><label>Reviewer <input id="reviewer"></label><label>Authority <input id="authority"></label><button onclick="exportDecisions()">Export decisions JSON</button></div><div class="hint">Decisions start as NEEDS_REVIEW. This page does not approve anything until a reviewer selects a decision and exports it.</div></header><main id="cases"></main>
<script>const cases=__DATA__;document.getElementById('count').textContent=cases.length+' cases';
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function coords(c){return c?`(${c.xtl}, ${c.ytl}) – (${c.xbr}, ${c.ybr})`:"—"}
function render(){document.getElementById('cases').innerHTML=cases.map((c,i)=>`<article class="card"><h2>${esc(c.image_id)} <small>${esc(c.round)}</small> <span class="tag">${esc(c.status)}</span></h2><div class="imgs">${[['Original',c.review_assets.original],['Current annotation',c.review_assets.current],['Suggested annotation',c.review_assets.proposed],['Zoom crop',c.review_assets.crop]].map(([t,p])=>`<figure><img src="${esc(p)}"><figcaption>${t}</figcaption></figure>`).join('')}</div><div class="meta"><dl><dt>Current annotation(s)</dt><dd>${esc(JSON.stringify(c.current_annotations))}</dd><dt>Current target box / height</dt><dd>${esc(coords(c.review_current_coordinates_xyxy||c.current_coordinates_xyxy))} / ${esc(c.coordinate_height_px.current_box??'n/a')} px</dd><dt>Proposed annotation</dt><dd>${esc(c.action)}; class=${esc(c.proposed_class||c.current_class||'unchanged/uncertain')}; ${esc(coords(c.review_proposed_coordinates_xyxy||c.proposed_coordinates_xyxy))}; height=${esc(c.coordinate_height_px.proposed_box??'n/a')} px</dd></dl><dl><dt>Relevant guideline</dt><dd>${esc(c.guideline_relevance)}<br>${esc(c.guideline||'docs/GUIDELINE.md')}</dd><dt>Why change or retain</dt><dd>${esc(c.reason||'No rationale recorded.')}</dd><dt>Confidence</dt><dd>${esc(c.confidence||'unspecified')} — ${esc(c.confidence_rationale||'')}</dd></dl></div><div class="decision" data-index="${i}"><b>Decision:</b>${['APPROVE','REJECT','NEEDS_REVIEW'].map(v=>`<label><input type="radio" name="decision-${i}" value="${v}" ${v==='NEEDS_REVIEW'?'checked':''}> ${v}</label>`).join('')}</div><label>Reviewer explanation<br><textarea class="explain" data-explain="${i}" placeholder="Reason for decision"></textarea></label></article>`).join('')}
function exportDecisions(){const reviewer=document.getElementById('reviewer').value.trim(),authority=document.getElementById('authority').value.trim();if(!reviewer||!authority){alert('Enter reviewer and approval authority before exporting.');return}const now=new Date().toISOString();const out={schema_version:1,reviewer,authority,exported_at:now,decisions:cases.map((c,i)=>({image_id:c.image_id,round:c.round,action:c.action,proposed_class:c.proposed_class||null,proposed_coordinates_xyxy:c.proposed_coordinates_xyxy||null,decision:document.querySelector(`input[name="decision-${i}"]:checked`).value,explanation:document.querySelector(`[data-explain="${i}"]`).value,decided_at:now}))};const blob=new Blob([JSON.stringify(out,null,2)+'\n'],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='day19_review_decisions.json';a.click();URL.revokeObjectURL(a.href)}render();</script></body></html>'''.replace("__DATA__", json_data)
    (QA / "review.html").write_text(page, encoding="utf-8")
    print(f"Built {QA / 'review.html'} with {len(cards)} unresolved cases; decisions default to NEEDS_REVIEW.")


if __name__ == "__main__":
    main()
