use glam::Vec3;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CameraKeyframe {
    pub frame: u32,
    pub location: [f32; 3],
    pub target: [f32; 3],
    pub lens_mm: f32,
    pub roll_deg: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SceneCameraPath {
    pub scene_id: u32,
    pub keyframes: Vec<CameraKeyframe>,
}

/// Evaluates a smooth Catmull-Rom spline through control points to guarantee inertia & zero snapping.
pub fn catmull_rom(p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3, t: f32) -> Vec3 {
    let t2 = t * t;
    let t3 = t2 * t;
    0.5 * ((2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3)
}

pub fn sample_smooth_path(
    start_frame: u32,
    end_frame: u32,
    pos_pts: &[Vec3],
    tgt_pts: &[Vec3],
    lens_start: f32,
    lens_end: f32,
    max_bank_deg: f32,
    samples: usize,
) -> Vec<CameraKeyframe> {
    let mut out = Vec::with_capacity(samples + 1);
    let n = pos_pts.len();
    for i in 0..=samples {
        let u = i as f32 / samples as f32;
        // Smoothstep easing for cinematic momentum
        let eased = u * u * (3.0 - 2.0 * u);
        let frame = start_frame + ((end_frame - start_frame) as f32 * u).round() as u32;

        let seg_f = eased * (n.saturating_sub(1)) as f32;
        let idx = (seg_f.floor() as usize).min(n.saturating_sub(2));
        let local_t = (seg_f - idx as f32).clamp(0.0, 1.0);

        let p0 = pos_pts[idx.saturating_sub(1)];
        let p1 = pos_pts[idx];
        let p2 = pos_pts[(idx + 1).min(n - 1)];
        let p3 = pos_pts[(idx + 2).min(n - 1)];

        let t0 = tgt_pts[idx.saturating_sub(1)];
        let t1 = tgt_pts[idx];
        let t2 = tgt_pts[(idx + 1).min(n - 1)];
        let t3 = tgt_pts[(idx + 2).min(n - 1)];

        let loc = catmull_rom(p0, p1, p2, p3, local_t);
        let tgt = catmull_rom(t0, t1, t2, t3, local_t);
        let lens = lens_start + (lens_end - lens_start) * eased;
        let roll = (u * std::f32::consts::TAU).sin() * max_bank_deg;

        out.push(CameraKeyframe {
            frame,
            location: loc.to_array(),
            target: tgt.to_array(),
            lens_mm: lens,
            roll_deg: roll,
        });
    }
    out
}

pub fn generate_camera_paths() -> Vec<SceneCameraPath> {
    vec![
        // Scene 01: Macro smartphone -> dive into charging cable -> reverse match-cut tunnel to atom
        SceneCameraPath {
            scene_id: 1,
            keyframes: sample_smooth_path(
                0,
                899,
                &[
                    Vec3::new(0.0, -2.4, 0.9),
                    Vec3::new(0.0, -0.9, 0.35),
                    Vec3::new(0.0, 2.5, 0.4),
                    Vec3::new(0.0, 14.0, 0.8),
                ],
                &[
                    Vec3::new(0.0, 0.0, 0.2),
                    Vec3::new(0.0, 0.2, 0.2),
                    Vec3::new(0.0, 8.0, 0.4),
                    Vec3::new(0.0, 22.0, 0.5),
                ],
                85.0,
                24.0,
                4.0,
                16,
            ),
        },
        // Scene 02: Above clouds FPV dive towards coastal nuclear power station at sunrise
        SceneCameraPath {
            scene_id: 2,
            keyframes: sample_smooth_path(
                900,
                2099,
                &[
                    Vec3::new(-75.0, -85.0, 58.0),
                    Vec3::new(-40.0, -52.0, 28.0),
                    Vec3::new(-18.0, -34.0, 14.0),
                    Vec3::new(14.0, -28.0, 11.0),
                ],
                &[
                    Vec3::new(0.0, 0.0, 10.0),
                    Vec3::new(0.0, 0.0, 12.0),
                    Vec3::new(-2.0, 0.0, 11.0),
                    Vec3::new(-8.0, 0.0, 9.0),
                ],
                20.0,
                32.0,
                8.0,
                20,
            ),
        },
        // Scene 03: Microscopic uranium-235 fission slow-mo orbit & zoom-out
        SceneCameraPath {
            scene_id: 3,
            keyframes: sample_smooth_path(
                2100,
                3599,
                &[
                    Vec3::new(-9.5, -8.5, 3.2),
                    Vec3::new(-3.0, -7.8, 2.2),
                    Vec3::new(4.5, -8.5, 2.8),
                    Vec3::new(8.5, -11.5, 4.2),
                ],
                &[
                    Vec3::new(0.0, 0.0, 0.0),
                    Vec3::new(0.0, 0.0, 0.0),
                    Vec3::new(0.5, 0.0, 0.0),
                    Vec3::new(0.0, 0.0, 0.0),
                ],
                65.0,
                45.0,
                3.0,
                18,
            ),
        },
        // Scene 04: PWR 3-circuit cutaway tracking from primary loop into steam generator
        SceneCameraPath {
            scene_id: 4,
            keyframes: sample_smooth_path(
                3600,
                5099,
                &[
                    Vec3::new(-11.0, -14.0, 4.5),
                    Vec3::new(-3.5, -11.0, 5.0),
                    Vec3::new(3.0, -9.5, 6.2),
                    Vec3::new(9.5, -13.0, 7.5),
                ],
                &[
                    Vec3::new(-5.0, 0.0, 4.0),
                    Vec3::new(0.0, 0.0, 4.8),
                    Vec3::new(3.5, 0.0, 5.5),
                    Vec3::new(4.0, 0.0, 5.0),
                ],
                35.0,
                28.0,
                2.0,
                18,
            ),
        },
        // Scene 05: Multi-stage steam turbine FPV fly-through + condenser reveal
        SceneCameraPath {
            scene_id: 5,
            keyframes: sample_smooth_path(
                5100,
                6599,
                &[
                    Vec3::new(-7.2, -3.2, 2.8),
                    Vec3::new(-2.8, -2.5, 1.9),
                    Vec3::new(2.2, -3.6, 2.4),
                    Vec3::new(6.8, -6.2, 1.2),
                ],
                &[
                    Vec3::new(-1.5, 0.0, 1.6),
                    Vec3::new(1.5, 0.0, 1.6),
                    Vec3::new(3.5, 0.0, 1.4),
                    Vec3::new(1.0, 0.0, -1.0),
                ],
                18.0,
                28.0,
                6.0,
                20,
            ),
        },
        // Scene 06: Synchronous generator exploded view + magnetic field orbital
        SceneCameraPath {
            scene_id: 6,
            keyframes: sample_smooth_path(
                6600,
                8099,
                &[
                    Vec3::new(-6.5, -9.5, 3.8),
                    Vec3::new(1.5, -10.5, 3.4),
                    Vec3::new(6.8, -8.8, 3.8),
                    Vec3::new(9.5, -4.5, 2.8),
                ],
                &[
                    Vec3::new(1.2, 0.0, 1.5),
                    Vec3::new(1.8, 0.0, 1.5),
                    Vec3::new(2.2, 0.0, 1.5),
                    Vec3::new(2.5, 0.0, 1.5),
                ],
                36.0,
                32.0,
                3.0,
                18,
            ),
        },
        // Scene 07: Step-up transformer 20kV -> 275kV cutaway & bushing rise
        SceneCameraPath {
            scene_id: 7,
            keyframes: sample_smooth_path(
                8100,
                9599,
                &[
                    Vec3::new(-8.5, -10.5, 3.5),
                    Vec3::new(-1.5, -8.5, 3.8),
                    Vec3::new(4.2, -9.2, 5.2),
                    Vec3::new(6.0, -7.0, 8.8),
                ],
                &[
                    Vec3::new(0.0, 0.0, 2.8),
                    Vec3::new(0.0, 0.0, 3.0),
                    Vec3::new(0.8, 0.0, 4.2),
                    Vec3::new(1.5, 0.0, 6.2),
                ],
                35.0,
                26.0,
                2.5,
                18,
            ),
        },
        // Scene 08: High-voltage FPV flight across tropical Malaysian corridor & towers
        SceneCameraPath {
            scene_id: 8,
            keyframes: sample_smooth_path(
                9600,
                11399,
                &[
                    Vec3::new(-165.0, -28.0, 36.0),
                    Vec3::new(-95.0, -10.0, 24.0),
                    Vec3::new(-20.0, 7.5, 19.0),
                    Vec3::new(65.0, -9.0, 22.0),
                    Vec3::new(145.0, -22.0, 34.0),
                ],
                &[
                    Vec3::new(-100.0, 2.0, 20.0),
                    Vec3::new(-30.0, 0.0, 18.0),
                    Vec3::new(45.0, 4.0, 18.0),
                    Vec3::new(125.0, 0.0, 20.0),
                    Vec3::new(190.0, 4.0, 18.0),
                ],
                16.0,
                22.0,
                10.0,
                24,
            ),
        },
        // Scene 09: Step-down substation switchyard flyover
        SceneCameraPath {
            scene_id: 9,
            keyframes: sample_smooth_path(
                11400,
                12899,
                &[
                    Vec3::new(-28.0, -24.0, 16.0),
                    Vec3::new(-8.0, -16.0, 9.0),
                    Vec3::new(12.0, -14.0, 7.5),
                    Vec3::new(26.0, -22.0, 14.0),
                ],
                &[
                    Vec3::new(0.0, 0.0, 3.0),
                    Vec3::new(2.0, 0.0, 3.5),
                    Vec3::new(6.0, 0.0, 3.0),
                    Vec3::new(0.0, 0.0, 3.0),
                ],
                24.0,
                30.0,
                5.0,
                18,
            ),
        },
        // Scene 10: Suburban distribution network & 3-way split
        SceneCameraPath {
            scene_id: 10,
            keyframes: sample_smooth_path(
                12900,
                14099,
                &[
                    Vec3::new(-22.0, -18.0, 12.0),
                    Vec3::new(-5.0, -12.0, 6.5),
                    Vec3::new(8.0, -10.0, 5.0),
                    Vec3::new(20.0, -18.0, 13.0),
                ],
                &[
                    Vec3::new(0.0, 0.0, 3.0),
                    Vec3::new(0.0, 0.0, 2.5),
                    Vec3::new(3.0, 0.0, 2.0),
                    Vec3::new(0.0, 2.0, 2.0),
                ],
                32.0,
                26.0,
                3.5,
                16,
            ),
        },
        // Scene 11: Automated industrial factory floor & induction motor macro
        SceneCameraPath {
            scene_id: 11,
            keyframes: sample_smooth_path(
                14100,
                15299,
                &[
                    Vec3::new(-14.0, -12.0, 6.5),
                    Vec3::new(-4.0, -7.5, 3.2),
                    Vec3::new(4.5, -6.5, 2.8),
                    Vec3::new(11.0, -9.0, 4.5),
                ],
                &[
                    Vec3::new(0.0, 0.0, 2.0),
                    Vec3::new(0.0, 0.0, 1.8),
                    Vec3::new(2.5, 0.0, 1.8),
                    Vec3::new(4.0, 0.0, 2.2),
                ],
                35.0,
                42.0,
                2.5,
                16,
            ),
        },
        // Scene 12: Malaysian commercial shoplot cafe & convenience store
        SceneCameraPath {
            scene_id: 12,
            keyframes: sample_smooth_path(
                15300,
                16199,
                &[
                    Vec3::new(-10.0, -11.5, 3.6),
                    Vec3::new(-2.0, -6.5, 2.4),
                    Vec3::new(4.0, -5.5, 2.2),
                    Vec3::new(9.0, -8.5, 3.8),
                ],
                &[
                    Vec3::new(0.0, 0.0, 2.0),
                    Vec3::new(0.0, 1.0, 1.8),
                    Vec3::new(2.0, 1.0, 1.8),
                    Vec3::new(0.0, 0.0, 2.4),
                ],
                28.0,
                35.0,
                2.0,
                14,
            ),
        },
        // Scene 13: Malaysian terrace house at blue hour -> meter -> DB -> phone charger
        SceneCameraPath {
            scene_id: 13,
            keyframes: sample_smooth_path(
                16200,
                17399,
                &[
                    Vec3::new(-11.0, -12.5, 4.5),
                    Vec3::new(-3.5, -7.5, 2.6),
                    Vec3::new(2.2, -4.8, 1.8),
                    Vec3::new(3.8, -2.6, 1.4),
                ],
                &[
                    Vec3::new(0.0, 0.0, 2.2),
                    Vec3::new(0.0, 0.0, 1.8),
                    Vec3::new(2.8, 0.2, 1.2),
                    Vec3::new(3.8, 0.2, 1.1),
                ],
                32.0,
                55.0,
                1.5,
                16,
            ),
        },
        // Scene 14: Continuous pullback from charging smartphone -> house -> illuminated city
        SceneCameraPath {
            scene_id: 14,
            keyframes: sample_smooth_path(
                17400,
                17999,
                &[
                    Vec3::new(0.0, -2.0, 1.2),
                    Vec3::new(-6.0, -14.0, 6.0),
                    Vec3::new(-24.0, -45.0, 24.0),
                    Vec3::new(-55.0, -95.0, 58.0),
                ],
                &[
                    Vec3::new(0.0, 0.0, 0.8),
                    Vec3::new(0.0, 0.0, 2.0),
                    Vec3::new(0.0, 10.0, 4.0),
                    Vec3::new(0.0, 25.0, 6.0),
                ],
                50.0,
                20.0,
                2.0,
                16,
            ),
        },
    ]
}
