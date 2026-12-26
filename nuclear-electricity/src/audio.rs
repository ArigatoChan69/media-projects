use anyhow::{Context, Result};
use std::path::Path;
use std::process::Command;
use tracing::info;

pub fn build_audio_and_subtitles(root: &Path) -> Result<()> {
    let script = root.join("motion/generate_audio_and_subs.py");
    if !script.exists() {
        anyhow::bail!("Missing audio/subtitle generator script: {}", script.display());
    }
    info!("Generating Malaysian Malay narration, soundscape, SRT, and kinetic ASS subtitles...");
    let status = Command::new("python3")
        .args([&script.to_string_lossy(), "--root", &root.to_string_lossy()])
        .status()
        .context("Failed to execute generate_audio_and_subs.py")?;
    if !status.success() {
        anyhow::bail!("Audio/subtitle generation exited with status {}", status);
    }
    Ok(())
}
