use glam::Vec3;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CatenarySpan {
    pub tower_a: [f32; 3],
    pub tower_b: [f32; 3],
    pub sag_meters: f32,
    pub points: Vec<[f32; 3]>,
}

/// Computes a physically accurate hyperbolic cosine catenary curve between two insulator attachment points.
pub fn compute_catenary(a: Vec3, b: Vec3, sag: f32, segments: usize) -> CatenarySpan {
    let mut points = Vec::with_capacity(segments + 1);
    let span_len = (b - a).length().max(1.0);
    // Approximate catenary parameter c from sag ≈ L^2 / (8c) => c = L^2 / (8*sag)
    let c = (span_len * span_len) / (8.0 * sag.max(0.05));
    let half = span_len * 0.5;
    let cosh_half = (half / c).cosh();

    for i in 0..=segments {
        let t = i as f32 / segments as f32;
        let base = a.lerp(b, t);
        let x = (t - 0.5) * span_len;
        let drop = c * (cosh_half - (x / c).cosh());
        points.push([base.x, base.y, base.z - drop]);
    }

    CatenarySpan {
        tower_a: a.to_array(),
        tower_b: b.to_array(),
        sag_meters: sag,
        points,
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TransmissionCorridorData {
    pub tower_positions: Vec<[f32; 3]>,
    pub conductor_spans: Vec<CatenarySpan>,
    pub earth_wire_spans: Vec<CatenarySpan>,
}

pub fn generate_transmission_corridor() -> TransmissionCorridorData {
    let tower_positions: Vec<Vec3> = vec![
        Vec3::new(-180.0, 0.0, 2.0),
        Vec3::new(-120.0, 6.0, 5.5),
        Vec3::new(-60.0, -4.0, 3.0),
        Vec3::new(0.0, 2.0, 0.0),     // River valley tower
        Vec3::new(60.0, 8.0, 6.0),
        Vec3::new(120.0, -2.0, 9.0),
        Vec3::new(180.0, 4.0, 7.0),
    ];

    // Three-phase double-circuit crossarm offsets (x=0, y=lateral, z=height)
    let arm_offsets = [
        Vec3::new(0.0, -4.5, 22.0),
        Vec3::new(0.0, 4.5, 22.0),
        Vec3::new(0.0, -5.5, 17.5),
        Vec3::new(0.0, 5.5, 17.5),
        Vec3::new(0.0, -4.5, 13.0),
        Vec3::new(0.0, 4.5, 13.0),
    ];
    let earth_offset = Vec3::new(0.0, 0.0, 26.5);

    let mut conductor_spans = Vec::new();
    let mut earth_wire_spans = Vec::new();

    for w in tower_positions.windows(2) {
        let p0 = w[0];
        let p1 = w[1];
        for off in &arm_offsets {
            conductor_spans.push(compute_catenary(p0 + *off, p1 + *off, 3.2, 24));
        }
        earth_wire_spans.push(compute_catenary(
            p0 + earth_offset,
            p1 + earth_offset,
            2.1,
            20,
        ));
    }

    TransmissionCorridorData {
        tower_positions: tower_positions.iter().map(|v| v.to_array()).collect(),
        conductor_spans,
        earth_wire_spans,
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TurbineStageData {
    pub stage_index: u32,
    pub x_pos: f32,
    pub hub_radius: f32,
    pub tip_radius: f32,
    pub blade_count: u32,
    pub twist_deg: f32,
}

pub fn generate_turbine_stages() -> Vec<TurbineStageData> {
    // Realistic expanding high-pressure to low-pressure steam turbine stages
    (0..7)
        .map(|i| {
            let t = i as f32 / 6.0;
            TurbineStageData {
                stage_index: i + 1,
                x_pos: -4.2 + i as f32 * 1.35,
                hub_radius: 0.55 + t * 0.15,
                tip_radius: 1.05 + t * 1.45,
                blade_count: 28 + (i * 4),
                twist_deg: 24.0 + t * 18.0,
            }
        })
        .collect()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MagneticFieldLine {
    pub angle_deg: f32,
    pub points: Vec<[f32; 3]>,
}

pub fn generate_generator_field_lines() -> Vec<MagneticFieldLine> {
    let mut lines = Vec::new();
    for k in 0..12 {
        let angle_deg = k as f32 * 30.0;
        let theta = angle_deg.to_radians();
        let mut pts = Vec::with_capacity(25);
        for s in 0..=24 {
            let u = s as f32 / 24.0;
            let phi = u * std::f32::consts::PI;
            let r = 0.85 + 1.15 * phi.sin();
            let x = (u - 0.5) * 3.8;
            let y = r * theta.cos();
            let z = r * theta.sin();
            pts.push([x, y, z]);
        }
        lines.push(MagneticFieldLine {
            angle_deg,
            points: pts,
        });
    }
    lines
}
