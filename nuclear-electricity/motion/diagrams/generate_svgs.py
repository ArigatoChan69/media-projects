"""Generates genuine vector SVG scientific graphs, single-line diagram, and energy conversion card from Rust data."""
import argparse
import json
import os


def svg_three_phase(energy_data: dict, out_path: str):
    waves = energy_data["three_phase_waveforms"]
    w, h = 960, 420
    pad_l, pad_r, pad_t, pad_b = 70, 40, 60, 50
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b
    cy = pad_t + ph / 2.0

    def path_for(key):
        pts = []
        for s in waves:
            x = pad_l + (s["t_ms"] / 40.0) * pw
            y = cy - s[key] * (ph * 0.40)
            pts.append(f"{x:.1f},{y:.1f}")
        return "M " + " L ".join(pts)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" rx="16" fill="#07111F" fill-opacity="0.92" stroke="#00D9FF" stroke-opacity="0.4" stroke-width="2"/>
  <text x="70" y="38" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="22" font-weight="700">GELOMBANG ARUS ULANG-ALIK TIGA FASA • 50 Hz (120° BEZA FASA)</text>
  <line x1="{pad_l}" y1="{cy}" x2="{w - pad_r}" y2="{cy}" stroke="#697783" stroke-dasharray="6,6" stroke-width="1.5"/>
  <path d="{path_for('phase_a')}" fill="none" stroke="#FF354D" stroke-width="4"/>
  <path d="{path_for('phase_b')}" fill="none" stroke="#E8BC65" stroke-width="4"/>
  <path d="{path_for('phase_c')}" fill="none" stroke="#00D9FF" stroke-width="4"/>
  <text x="70" y="{h - 16}" fill="#FF354D" font-family="Inter, sans-serif" font-size="16" font-weight="600">■ Fasa A (0°)</text>
  <text x="230" y="{h - 16}" fill="#E8BC65" font-family="Inter, sans-serif" font-size="16" font-weight="600">■ Fasa B (-120°)</text>
  <text x="410" y="{h - 16}" fill="#00D9FF" font-family="Inter, sans-serif" font-size="16" font-weight="600">■ Fasa C (-240°)</text>
  <text x="{w - 220}" y="{h - 16}" fill="#E6EDF4" font-family="Inter, sans-serif" font-size="15">0 ms → 40 ms (2 Kitaran)</text>
</svg>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def svg_loss_comparison(energy_data: dict, out_path: str):
    cases = energy_data["loss_comparisons"]
    w, h = 960, 400
    rows = []
    for idx, c in enumerate(cases):
        y = 115 + idx * 85
        bar_w = max(8.0, min(520.0, (c["relative_loss_pct"] / 100.0) * 520.0))
        col = "#FF354D" if idx == 0 else ("#FF941F" if idx == 1 else "#00D9FF")
        rows.append(
            f'<text x="50" y="{y}" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="18" font-weight="600">{c["label"]}</text>'
            f'<rect x="50" y="{y + 12}" width="{bar_w:.1f}" height="28" rx="6" fill="{col}"/>'
            f'<text x="{65 + bar_w:.1f}" y="{y + 32}" fill="#E6EDF4" font-family="Inter, sans-serif" font-size="16">I = {c["current_a"]:.1f} A  |  P_loss = {c["relative_loss_pct"]:.2f}%</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" rx="16" fill="#07111F" fill-opacity="0.92" stroke="#FF941F" stroke-opacity="0.45" stroke-width="2"/>
  <text x="50" y="44" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="22" font-weight="700">KEHILANGAN KUASA RINTANGAN: P_loss = I²R (100 MW • R = 10 Ω)</text>
  <text x="50" y="74" fill="#00D9FF" font-family="Inter, sans-serif" font-size="16">Voltan 10× lebih tinggi → Arus 1/10 → Kehilangan kuasa 1/100 (1%)</text>
  {"".join(rows)}
</svg>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def svg_single_line_diagram(out_path: str):
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320">
  <rect width="1200" height="320" rx="16" fill="#07111F" fill-opacity="0.92" stroke="#00D9FF" stroke-opacity="0.4" stroke-width="2"/>
  <text x="40" y="42" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="22" font-weight="700">GAMBAR RAJAH SATU GARIS (SINGLE-LINE DIAGRAM) • 50 Hz</text>
  <line x1="80" y1="165" x2="1120" y2="165" stroke="#00D9FF" stroke-width="4"/>
  <!-- Generator -->
  <circle cx="110" cy="165" r="34" fill="#07111F" stroke="#E8BC65" stroke-width="4"/>
  <text x="110" y="173" text-anchor="middle" fill="#E8BC65" font-family="Inter, sans-serif" font-size="26" font-weight="700">G</text>
  <text x="110" y="226" text-anchor="middle" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="16">20 kV</text>
  <!-- Step-Up -->
  <circle cx="290" cy="165" r="24" fill="#07111F" stroke="#00D9FF" stroke-width="3"/>
  <circle cx="322" cy="165" r="24" fill="#07111F" stroke="#00D9FF" stroke-width="3"/>
  <text x="306" y="226" text-anchor="middle" fill="#00D9FF" font-family="Inter, sans-serif" font-size="16" font-weight="700">275 kV</text>
  <!-- Grid Substation 1 -->
  <circle cx="540" cy="165" r="24" fill="#07111F" stroke="#00D9FF" stroke-width="3"/>
  <circle cx="572" cy="165" r="24" fill="#07111F" stroke="#00D9FF" stroke-width="3"/>
  <text x="556" y="226" text-anchor="middle" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="16">132 kV → 33 kV</text>
  <!-- Distribution Substation -->
  <circle cx="800" cy="165" r="24" fill="#07111F" stroke="#FF941F" stroke-width="3"/>
  <circle cx="832" cy="165" r="24" fill="#07111F" stroke="#FF941F" stroke-width="3"/>
  <text x="816" y="226" text-anchor="middle" fill="#FF941F" font-family="Inter, sans-serif" font-size="16">11 kV → 400/230 V</text>
  <!-- Consumers -->
  <rect x="980" y="105" width="160" height="120" rx="10" fill="#13253D" stroke="#F5F5F2" stroke-width="2"/>
  <text x="1060" y="142" text-anchor="middle" fill="#F5F5F2" font-family="Inter, sans-serif" font-size="15" font-weight="700">KILANG (11kV/400V)</text>
  <text x="1060" y="172" text-anchor="middle" fill="#E8BC65" font-family="Inter, sans-serif" font-size="15" font-weight="700">KEDAI (400/230V)</text>
  <text x="1060" y="202" text-anchor="middle" fill="#00D9FF" font-family="Inter, sans-serif" font-size="15" font-weight="700">RUMAH (230V)</text>
</svg>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    args = p.parse_args()
    bundle_path = os.path.join(args.root, "renders", "cache", "production_bundle.json")
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle = json.load(f)

    diag_dir = os.path.join(args.root, "motion", "diagrams")
    os.makedirs(diag_dir, exist_ok=True)
    svg_three_phase(bundle["energy_data"], os.path.join(diag_dir, "three_phase_50hz.svg"))
    svg_loss_comparison(bundle["energy_data"], os.path.join(diag_dir, "resistive_loss_i2r.svg"))
    svg_single_line_diagram(os.path.join(diag_dir, "single_line_diagram.svg"))
    print(f"[diagrams] Generated vector SVGs in {diag_dir}", flush=True)


if __name__ == "__main__":
    main()
