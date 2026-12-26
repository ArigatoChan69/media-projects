use anyhow::{Context, Result};
use serde::{Deserialize, Serialize};
use std::path::Path;
use std::process::Command;
use tracing::info;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MediaCheck {
    pub file: String,
    pub exists: bool,
    pub width: u32,
    pub height: u32,
    pub fps: String,
    pub nb_frames: u64,
    pub duration_sec: f64,
    pub video_codec: String,
    pub pix_fmt: String,
    pub audio_codec: Option<String>,
    pub audio_sample_rate: Option<u32>,
    pub audio_channels: Option<u32>,
    pub passed: bool,
    pub notes: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VerificationReport {
    pub generated_at: String,
    pub checks: Vec<MediaCheck>,
    pub all_full_deliverables_present: bool,
    pub missing_deliverables: Vec<String>,
}

pub fn probe_media(path: &Path, expected_duration: Option<f64>) -> MediaCheck {
    if !path.exists() {
        return MediaCheck {
            file: path.to_string_lossy().into(),
            exists: false,
            width: 0,
            height: 0,
            fps: "0/1".into(),
            nb_frames: 0,
            duration_sec: 0.0,
            video_codec: String::new(),
            pix_fmt: String::new(),
            audio_codec: None,
            audio_sample_rate: None,
            audio_channels: None,
            passed: false,
            notes: vec!["File does not exist".into()],
        };
    }

    let output = Command::new("ffprobe")
        .args([
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            &path.to_string_lossy(),
        ])
        .output();

    let Ok(out) = output else {
        return MediaCheck {
            file: path.to_string_lossy().into(),
            exists: true,
            width: 0,
            height: 0,
            fps: String::new(),
            nb_frames: 0,
            duration_sec: 0.0,
            video_codec: String::new(),
            pix_fmt: String::new(),
            audio_codec: None,
            audio_sample_rate: None,
            audio_channels: None,
            passed: false,
            notes: vec!["ffprobe invocation failed".into()],
        };
    };

    let json: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap_or_default();
    let streams = json["streams"].as_array().cloned().unwrap_or_default();
    let v = streams.iter().find(|s| s["codec_type"] == "video");
    let a = streams.iter().find(|s| s["codec_type"] == "audio");

    let width = v.and_then(|s| s["width"].as_u64()).unwrap_or(0) as u32;
    let height = v.and_then(|s| s["height"].as_u64()).unwrap_or(0) as u32;
    let fps = v
        .and_then(|s| s["avg_frame_rate"].as_str())
        .unwrap_or("0/1")
        .to_string();
    let nb_frames = v
        .and_then(|s| s["nb_frames"].as_str())
        .and_then(|x| x.parse::<u64>().ok())
        .unwrap_or(0);
    let duration_sec = json["format"]["duration"]
        .as_str()
        .and_then(|x| x.parse::<f64>().ok())
        .unwrap_or(0.0);
    let video_codec = v
        .and_then(|s| s["codec_name"].as_str())
        .unwrap_or("")
        .to_string();
    let pix_fmt = v
        .and_then(|s| s["pix_fmt"].as_str())
        .unwrap_or("")
        .to_string();
    let audio_codec = a.and_then(|s| s["codec_name"].as_str()).map(|s| s.to_string());
    let audio_sample_rate = a
        .and_then(|s| s["sample_rate"].as_str())
        .and_then(|x| x.parse::<u32>().ok());
    let audio_channels = a.and_then(|s| s["channels"].as_u64()).map(|c| c as u32);

    let mut notes = Vec::new();
    let mut passed = true;
    if width != 1920 || height != 1080 {
        passed = false;
        notes.push(format!("Expected 1920x1080, got {}x{}", width, height));
    }
    if video_codec != "h264" {
        passed = false;
        notes.push(format!("Expected h264, got {}", video_codec));
    }
    if pix_fmt != "yuv420p" {
        passed = false;
        notes.push(format!("Expected yuv420p, got {}", pix_fmt));
    }
    if fps != "60/1" {
        passed = false;
        notes.push(format!("Expected 60/1 fps, got {}", fps));
    }
    if let Some(exp) = expected_duration {
        if (duration_sec - exp).abs() > 0.25 {
            passed = false;
            notes.push(format!("Expected ~{:.2}s, got {:.2}s", exp, duration_sec));
        }
    }

    MediaCheck {
        file: path.to_string_lossy().into(),
        exists: true,
        width,
        height,
        fps,
        nb_frames,
        duration_sec,
        video_codec,
        pix_fmt,
        audio_codec,
        audio_sample_rate,
        audio_channels,
        passed,
        notes,
    }
}

pub fn verify_outputs(root: &Path) -> Result<VerificationReport> {
    let candidates: Vec<(std::path::PathBuf, Option<f64>)> = vec![
        (root.join("output/final/Nuclear_Electricity_Marzuki_1080p60.mp4"), Some(300.0)),
        (root.join("output/clean/Nuclear_Electricity_Clean_1080p60.mp4"), Some(300.0)),
        (root.join("output/final/Nuclear_Electricity_Trailer_30s.mp4"), Some(30.0)),
    ];

    let mut checks = Vec::new();
    let mut missing = Vec::new();
    for (p, exp) in candidates {
        let chk = probe_media(&p, exp);
        if !chk.exists {
            missing.push(p.to_string_lossy().into());
        }
        checks.push(chk);
    }

    // Check non-video required deliverables
    for rel in [
        "output/subtitles/Nuclear_Electricity_MS.srt",
        "output/subtitles/Nuclear_Electricity_MS.ass",
        "narration/voiceover/Nuclear_Electricity_Narration.wav",
        "output/thumbnails/Nuclear_Electricity_Thumbnail.png",
    ] {
        let p = root.join(rel);
        if !p.exists() {
            missing.push(p.to_string_lossy().into());
        }
    }

    let report = VerificationReport {
        generated_at: "2026-12-26".into(),
        all_full_deliverables_present: missing.is_empty() && checks.iter().all(|c| c.passed),
        missing_deliverables: missing,
        checks,
    };

    let out_path = root.join("reports/render_report.json");
    std::fs::write(&out_path, serde_json::to_string_pretty(&report)?)
        .context("Failed to write reports/render_report.json")?;
    info!("Wrote verification report to {}", out_path.display());
    Ok(report)
}
