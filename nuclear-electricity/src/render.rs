use anyhow::{Context, Result};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::Command;
use tracing::info;

use crate::camera::generate_camera_paths;
use crate::config::{ensure_dir, ProjectConfig};
use crate::energy::generate_energy_data;
use crate::geometry::{
    generate_generator_field_lines, generate_transmission_corridor, generate_turbine_stages,
};
use crate::timeline::{build_timeline, validate_timeline, SceneSpec};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HardwareReport {
    pub os: String,
    pub cpu_cores: usize,
    pub ram_summary: String,
    pub disk_summary: String,
    pub gpu_summary: String,
    pub blender_version: String,
    pub rust_version: String,
    pub ffmpeg_version: String,
    pub recommended_engine: String,
    pub estimated_sec_per_frame: f64,
    pub estimated_full_18000_hours: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct SceneRenderState {
    pub scene_id: u32,
    pub slug: String,
    pub blend_path: String,
    pub preview_path: Option<String>,
    pub video_path: Option<String>,
    pub rendered_frames: u32,
    pub total_frames: u32,
    pub completed: bool,
    pub elapsed_sec: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct RenderManifest {
    pub scenes: BTreeMap<u32, SceneRenderState>,
}

impl RenderManifest {
    pub fn load(path: &Path) -> Self {
        if let Ok(text) = std::fs::read_to_string(path) {
            if let Ok(m) = serde_json::from_str(&text) {
                return m;
            }
        }
        Self::default()
    }

    pub fn save(&self, path: &Path) -> Result<()> {
        if let Some(p) = path.parent() {
            ensure_dir(p)?;
        }
        let json = serde_json::to_string_pretty(self)?;
        std::fs::write(path, json)?;
        Ok(())
    }
}

fn run_capture(cmd: &str, args: &[&str]) -> String {
    Command::new(cmd)
        .args(args)
        .output()
        .ok()
        .map(|o| {
            let s = String::from_utf8_lossy(&o.stdout).trim().to_string();
            if s.is_empty() {
                String::from_utf8_lossy(&o.stderr).trim().to_string()
            } else {
                s
            }
        })
        .unwrap_or_else(|| "NOT FOUND".into())
}

pub fn inspect_environment(root: &Path) -> Result<HardwareReport> {
    let os = run_capture("uname", &["-srm"]);
    let cpu_cores = std::thread::available_parallelism()
        .map(|n| n.get())
        .unwrap_or(1);
    let ram_summary = run_capture("free", &["-h"])
        .lines()
        .nth(1)
        .unwrap_or("unknown")
        .to_string();
    let disk_summary = run_capture("df", &["-h", "."])
        .lines()
        .nth(1)
        .unwrap_or("unknown")
        .to_string();
    let gpu_raw = run_capture("nvidia-smi", &["--query-gpu=name,memory.total", "--format=csv,noheader"]);
    let gpu_summary = if gpu_raw == "NOT FOUND" || gpu_raw.contains("failed") || gpu_raw.is_empty() {
        "CPU-only headless (llvmpipe software OpenGL for EEVEE Next)".into()
    } else {
        gpu_raw
    };
    let blender_version = run_capture("blender", &["--version"])
        .lines()
        .next()
        .unwrap_or("NOT FOUND")
        .to_string();
    let rust_version = run_capture("rustc", &["--version"]);
    let ffmpeg_version = run_capture("ffmpeg", &["-version"])
        .lines()
        .next()
        .unwrap_or("NOT FOUND")
        .to_string();

    let est_sec_per_frame = if gpu_summary.starts_with("CPU-only") {
        1.6
    } else {
        0.15
    };
    let est_hours = (18000.0 * est_sec_per_frame) / 3600.0;

    let report = HardwareReport {
        os,
        cpu_cores,
        ram_summary,
        disk_summary,
        gpu_summary,
        blender_version,
        rust_version,
        ffmpeg_version,
        recommended_engine: "BLENDER_EEVEE_NEXT".into(),
        estimated_sec_per_frame: est_sec_per_frame,
        estimated_full_18000_hours: (est_hours * 100.0).round() / 100.0,
    };

    ensure_dir(&root.join("reports"))?;
    std::fs::write(
        root.join("reports/hardware_report.json"),
        serde_json::to_string_pretty(&report)?,
    )?;

    Ok(report)
}

#[derive(Debug, Serialize, Deserialize)]
pub struct ProductionBundle {
    pub config: ProjectConfig,
    pub timeline: Vec<SceneSpec>,
    pub cameras: Vec<crate::camera::SceneCameraPath>,
    pub transmission: crate::geometry::TransmissionCorridorData,
    pub turbine_stages: Vec<crate::geometry::TurbineStageData>,
    pub generator_field_lines: Vec<crate::geometry::MagneticFieldLine>,
    pub energy_data: crate::energy::EnergyVisualizationData,
}

pub fn generate_manifests(root: &Path) -> Result<ProductionBundle> {
    let config = ProjectConfig::default();
    let timeline = build_timeline();
    validate_timeline(&timeline)?;

    let bundle = ProductionBundle {
        config,
        timeline,
        cameras: generate_camera_paths(),
        transmission: generate_transmission_corridor(),
        turbine_stages: generate_turbine_stages(),
        generator_field_lines: generate_generator_field_lines(),
        energy_data: generate_energy_data(),
    };

    ensure_dir(&root.join("renders/cache"))?;
    let bundle_path = root.join("renders/cache/production_bundle.json");
    std::fs::write(&bundle_path, serde_json::to_string_pretty(&bundle)?)?;
    info!("Wrote production bundle to {}", bundle_path.display());

    // Also write per-scene manifest JSON into scenes/<slug>/manifest.json
    for s in &bundle.timeline {
        let dir = root.join("scenes").join(&s.slug);
        ensure_dir(&dir)?;
        let cam = bundle.cameras.iter().find(|c| c.scene_id == s.id);
        let scene_json = serde_json::json!({
            "scene": s,
            "camera": cam,
            "config": &bundle.config,
        });
        std::fs::write(
            dir.join("manifest.json"),
            serde_json::to_string_pretty(&scene_json)?,
        )?;
    }

    Ok(bundle)
}

pub fn build_blender_scenes(root: &Path, only_scene: Option<u32>) -> Result<()> {
    let bundle = generate_manifests(root)?;
    let script = root.join("blender/build_project.py");
    let bundle_path = root.join("renders/cache/production_bundle.json");

    let mut args: Vec<String> = vec![
        "--background".into(),
        "--python".into(),
        script.to_string_lossy().into(),
        "--".into(),
        "--bundle".into(),
        bundle_path.to_string_lossy().into(),
        "--root".into(),
        root.to_string_lossy().into(),
    ];
    if let Some(sid) = only_scene {
        args.push("--scene".into());
        args.push(sid.to_string());
    }

    info!("Building Blender scenes via {}", script.display());
    let status = Command::new("blender")
        .args(&args)
        .status()
        .context("Failed to execute blender")?;
    if !status.success() {
        anyhow::bail!("Blender build_project.py exited with status {}", status);
    }

    // Initialize/update render manifest
    let manifest_path = root.join("renders/manifest.json");
    let mut manifest = RenderManifest::load(&manifest_path);
    for s in &bundle.timeline {
        let blend_path = root
            .join("scenes")
            .join(&s.slug)
            .join(format!("scene_{:02}.blend", s.id));
        manifest
            .scenes
            .entry(s.id)
            .or_insert_with(|| SceneRenderState {
                scene_id: s.id,
                slug: s.slug.clone(),
                blend_path: blend_path.to_string_lossy().into(),
                preview_path: None,
                video_path: None,
                rendered_frames: 0,
                total_frames: s.frame_count(),
                completed: false,
                elapsed_sec: 0.0,
            });
    }
    manifest.save(&manifest_path)?;
    Ok(())
}

pub fn render_previews(root: &Path, only_scene: Option<u32>, samples: u32) -> Result<()> {
    let timeline = build_timeline();
    let manifest_path = root.join("renders/manifest.json");
    let mut manifest = RenderManifest::load(&manifest_path);
    let script = root.join("blender/render_scene.py");
    ensure_dir(&root.join("renders/previews"))?;

    for s in &timeline {
        if let Some(target) = only_scene {
            if s.id != target {
                continue;
            }
        }
        let blend_path = root
            .join("scenes")
            .join(&s.slug)
            .join(format!("scene_{:02}.blend", s.id));
        if !blend_path.exists() {
            anyhow::bail!(
                "Missing blend file {}. Run `build` first.",
                blend_path.display()
            );
        }
        let out_png = root
            .join("renders/previews")
            .join(format!("scene_{:02}_{}.png", s.id, s.slug));

        info!(
            "Rendering preview for Scene {:02} ({}) at frame {}",
            s.id,
            s.title,
            s.preview_frame()
        );
        let t0 = std::time::Instant::now();
        let status = Command::new("blender")
            .args([
                "--background",
                &blend_path.to_string_lossy(),
                "--python",
                &script.to_string_lossy(),
                "--",
                "--mode",
                "preview",
                "--frame",
                &s.preview_frame().to_string(),
                "--samples",
                &samples.to_string(),
                "--out",
                &out_png.to_string_lossy(),
            ])
            .status()
            .context("Failed to execute blender preview render")?;

        if !status.success() {
            anyhow::bail!("Preview render failed for scene {:02}", s.id);
        }

        let dt = t0.elapsed().as_secs_f64();
        info!("Scene {:02} preview rendered in {:.2}s -> {}", s.id, dt, out_png.display());
        let entry = manifest.scenes.entry(s.id).or_default();
        entry.scene_id = s.id;
        entry.slug = s.slug.clone();
        entry.blend_path = blend_path.to_string_lossy().into();
        entry.preview_path = Some(out_png.to_string_lossy().into());
        entry.total_frames = s.frame_count();
        manifest.save(&manifest_path)?;
    }

    // Build contact sheet if all 14 previews exist
    let all_exist = timeline.iter().all(|s| {
        root.join("renders/previews")
            .join(format!("scene_{:02}_{}.png", s.id, s.slug))
            .exists()
    });
    if all_exist {
        build_contact_sheet(root, &timeline)?;
    }
    Ok(())
}

pub fn build_contact_sheet(root: &Path, timeline: &[SceneSpec]) -> Result<PathBuf> {
    let out = root.join("renders/previews/contact_sheet_14scenes.png");
    let mut args: Vec<String> = vec!["-y".into()];
    for s in timeline {
        let p = root
            .join("renders/previews")
            .join(format!("scene_{:02}_{}.png", s.id, s.slug));
        args.push("-i".into());
        args.push(p.to_string_lossy().into());
    }
    // Scale each to 480x270 and tile 4x4 (14 panels + 2 blank)
    let mut filter = String::new();
    for (i, s) in timeline.iter().enumerate() {
        filter.push_str(&format!(
            "[{i}:v]scale=480:270,drawtext=text='S{:02} {}':fontcolor=white:fontsize=18:box=1:boxcolor=0x07111FCC:x=10:y=10[v{i}];",
            s.id,
            s.title.replace('\'', "")
        ));
    }
    for i in 0..timeline.len() {
        filter.push_str(&format!("[v{i}]"));
    }
    filter.push_str("xstack=inputs=14:layout=0_0|480_0|960_0|1440_0|0_270|480_270|960_270|1440_270|0_540|480_540|960_540|1440_540|480_810|960_810:fill=0x07111F[out]");

    args.extend([
        "-filter_complex".into(),
        filter,
        "-map".into(),
        "[out]".into(),
        "-frames:v".into(),
        "1".into(),
        out.to_string_lossy().into(),
    ]);

    let status = Command::new("ffmpeg")
        .args(&args)
        .status()
        .context("Failed to run ffmpeg contact sheet")?;
    if !status.success() {
        anyhow::bail!("FFmpeg contact sheet generation failed");
    }
    info!("Generated 14-scene contact sheet: {}", out.display());
    Ok(out)
}

pub fn render_scene_animation(
    root: &Path,
    scene_id: u32,
    start_override: Option<u32>,
    end_override: Option<u32>,
    samples: u32,
    resume: bool,
    out_override: Option<PathBuf>,
) -> Result<PathBuf> {
    let timeline = build_timeline();
    let s = timeline
        .iter()
        .find(|x| x.id == scene_id)
        .ok_or_else(|| anyhow::anyhow!("Unknown scene id {}", scene_id))?;

    let manifest_path = root.join("renders/manifest.json");
    let mut manifest = RenderManifest::load(&manifest_path);

    let out_mp4 = out_override.unwrap_or_else(|| {
        root.join("renders/scenes")
            .join(format!("scene_{:02}_{}.mp4", s.id, s.slug))
    });

    if resume && out_mp4.exists() {
        if let Some(st) = manifest.scenes.get(&s.id) {
            if st.completed && start_override.is_none() && end_override.is_none() {
                info!("Scene {:02} already completed (resume skip): {}", s.id, out_mp4.display());
                return Ok(out_mp4);
            }
        }
    }

    ensure_dir(out_mp4.parent().unwrap_or(root))?;
    let blend_path = root
        .join("scenes")
        .join(&s.slug)
        .join(format!("scene_{:02}.blend", s.id));
    if !blend_path.exists() {
        anyhow::bail!("Missing blend file {}. Run `build` first.", blend_path.display());
    }

    let f_start = start_override.unwrap_or(s.start_frame);
    let f_end = end_override.unwrap_or(s.end_frame);
    let tmp_dir = PathBuf::from(format!("/tmp/ne_render_s{:02}_{}_{}", s.id, f_start, f_end));
    ensure_dir(&tmp_dir)?;

    let script = root.join("blender/render_scene.py");
    info!(
        "Rendering Scene {:02} frames {}..={} ({} frames, {} samples)",
        s.id,
        f_start,
        f_end,
        f_end - f_start + 1,
        samples
    );
    let t0 = std::time::Instant::now();
    let status = Command::new("blender")
        .args([
            "--background",
            &blend_path.to_string_lossy(),
            "--python",
            &script.to_string_lossy(),
            "--",
            "--mode",
            "animation",
            "--start",
            &f_start.to_string(),
            "--end",
            &f_end.to_string(),
            "--samples",
            &samples.to_string(),
            "--out",
            &tmp_dir.to_string_lossy(),
        ])
        .status()
        .context("Failed to run blender animation render")?;

    if !status.success() {
        anyhow::bail!("Blender animation render failed for scene {:02}", s.id);
    }

    // Encode PNG sequence to native 60fps H.264 High Profile yuv420p Rec.709
    let pattern = tmp_dir.join("frame_%06d.png");
    let enc_status = Command::new("ffmpeg")
        .args([
            "-y",
            "-framerate",
            "60",
            "-start_number",
            &f_start.to_string(),
            "-i",
            &pattern.to_string_lossy(),
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-r",
            "60",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            &out_mp4.to_string_lossy(),
        ])
        .status()
        .context("Failed to run ffmpeg encode")?;

    if !enc_status.success() {
        anyhow::bail!("FFmpeg segment encode failed for scene {:02}", s.id);
    }

    // Clean up temporary PNGs to preserve disk space
    let _ = std::fs::remove_dir_all(&tmp_dir);

    let dt = t0.elapsed().as_secs_f64();
    let is_full = start_override.is_none() && end_override.is_none();
    if is_full {
        let entry = manifest.scenes.entry(s.id).or_default();
        entry.scene_id = s.id;
        entry.slug = s.slug.clone();
        entry.video_path = Some(out_mp4.to_string_lossy().into());
        entry.rendered_frames = f_end - f_start + 1;
        entry.total_frames = s.frame_count();
        entry.completed = true;
        entry.elapsed_sec = dt;
        manifest.save(&manifest_path)?;
    }

    info!("Encoded {} in {:.2}s", out_mp4.display(), dt);
    Ok(out_mp4)
}
