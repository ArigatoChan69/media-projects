use anyhow::{Context, Result};
use std::path::Path;
use std::process::Command;
use tracing::info;

use crate::config::ensure_dir;
use crate::timeline::build_timeline;

pub fn composite_and_export(root: &Path) -> Result<()> {
    let timeline = build_timeline();
    let scenes_dir = root.join("renders/scenes");
    ensure_dir(&root.join("output/final"))?;
    ensure_dir(&root.join("output/clean"))?;
    ensure_dir(&root.join("output/subtitles"))?;
    ensure_dir(&root.join("output/thumbnails"))?;

    let mut present_segments = Vec::new();
    for s in &timeline {
        let seg = scenes_dir.join(format!("scene_{:02}_{}.mp4", s.id, s.slug));
        if seg.exists() {
            present_segments.push(seg);
        }
    }

    if present_segments.len() != 14 {
        info!(
            "Only {}/14 full scene segments are rendered so far; skipping full 300s final assembly to avoid incomplete/placeholder export.",
            present_segments.len()
        );
        return Ok(());
    }

    let concat_list = root.join("renders/cache/concat_list.txt");
    let mut list_content = String::new();
    for seg in &present_segments {
        list_content.push_str(&format!("file '{}'\n", seg.display()));
    }
    std::fs::write(&concat_list, list_content)?;

    let master_audio = root.join("assets/audio/master_mix_300s.wav");
    let ass_subs = root.join("output/subtitles/Nuclear_Electricity_MS.ass");
    let clean_out = root.join("output/clean/Nuclear_Electricity_Clean_1080p60.mp4");
    let final_out = root.join("output/final/Nuclear_Electricity_Marzuki_1080p60.mp4");

    // 1. Clean 1080p60 master with normalized audio (no burned-in subtitles)
    info!("Assembling clean 300s master: {}", clean_out.display());
    let st_clean = Command::new("ffmpeg")
        .args([
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            &concat_list.to_string_lossy(),
            "-i",
            &master_audio.to_string_lossy(),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "17",
            "-r",
            "60",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "320k",
            "-t",
            "300",
            "-movflags",
            "+faststart",
            &clean_out.to_string_lossy(),
        ])
        .status()
        .context("Failed to assemble clean 300s master")?;
    if !st_clean.success() {
        anyhow::bail!("FFmpeg clean master assembly failed");
    }

    // 2. Final 1080p60 master with burned-in kinetic Malay ASS subtitles + motion graphics overlays
    info!("Compositing final 300s documentary with kinetic subtitles: {}", final_out.display());
    let vf = format!("ass='{}'", ass_subs.to_string_lossy().replace('\\', "/"));
    let st_final = Command::new("ffmpeg")
        .args([
            "-y",
            "-i",
            &clean_out.to_string_lossy(),
            "-vf",
            &vf,
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "17",
            "-r",
            "60",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "copy",
            "-t",
            "300",
            "-movflags",
            "+faststart",
            &final_out.to_string_lossy(),
        ])
        .status()
        .context("Failed to composite final 300s documentary")?;
    if !st_final.success() {
        anyhow::bail!("FFmpeg final documentary composite failed");
    }

    Ok(())
}
