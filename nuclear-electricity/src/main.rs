mod audio;
mod camera;
mod config;
mod energy;
mod export;
mod geometry;
mod render;
mod timeline;
mod validation;

use anyhow::Result;
use clap::{Parser, Subcommand};
use std::path::PathBuf;
use tracing::info;

#[derive(Parser)]
#[command(
    name = "nuclear-electricity",
    about = "THE JOURNEY OF ELECTRICITY (Dari Sekecil Atom Hingga Menerangi Dunia) — Rust Production Controller"
)]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// Inspect hardware, Blender, FFmpeg, Rust toolchain and estimate render time
    Inspect,
    /// Generate deterministic manifests, camera splines, geometry data & build all 14 Blender scenes
    Build {
        /// Optional single scene number (1..14)
        #[arg(long)]
        scene: Option<u32>,
    },
    /// Render representative 1080p preview frames for all 14 scenes and a contact sheet
    Preview {
        /// Optional single scene number (1..14)
        #[arg(long)]
        scene: Option<u32>,
        /// EEVEE Next TAA samples
        #[arg(long, default_value_t = 4)]
        samples: u32,
    },
    /// Render scene animation(s) to native 1080p60 H.264 segments
    Render {
        /// Scene number (1..14)
        #[arg(long)]
        scene: Option<u32>,
        /// Render all 14 scenes sequentially
        #[arg(long)]
        all: bool,
        /// Skip scenes already completed in renders/manifest.json
        #[arg(long)]
        resume: bool,
        /// Optional start frame override
        #[arg(long)]
        start: Option<u32>,
        /// Optional end frame override
        #[arg(long)]
        end: Option<u32>,
        /// EEVEE Next samples
        #[arg(long, default_value_t = 4)]
        samples: u32,
        /// Optional output MP4 path override
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Generate Malaysian Malay narration, soundscape, subtitles and composite final masters
    Composite,
    /// Verify rendered media files with FFprobe and write reports/render_report.json
    Verify,
    /// Export final deliverables (clean cut, subtitled cut, subtitles, thumbnail)
    Export,
}

fn main() -> Result<()> {
    tracing_subscriber::fmt()
        .with_max_level(tracing::Level::INFO)
        .init();

    let cli = Cli::parse();
    let root = config::project_root();

    match cli.command {
        Commands::Inspect => {
            let report = render::inspect_environment(&root)?;
            println!("{}", serde_json::to_string_pretty(&report)?);
        }
        Commands::Build { scene } => {
            render::build_blender_scenes(&root, scene)?;
            info!("Build complete.");
        }
        Commands::Preview { scene, samples } => {
            render::render_previews(&root, scene, samples)?;
            info!("Preview rendering complete.");
        }
        Commands::Render {
            scene,
            all,
            resume,
            start,
            end,
            samples,
            out,
        } => {
            if all {
                for sid in 1..=14 {
                    render::render_scene_animation(&root, sid, None, None, samples, resume, None)?;
                }
            } else if let Some(sid) = scene {
                render::render_scene_animation(&root, sid, start, end, samples, resume, out)?;
            } else {
                anyhow::bail!("Specify either --scene <1..14> or --all");
            }
        }
        Commands::Composite => {
            audio::build_audio_and_subtitles(&root)?;
            export::composite_and_export(&root)?;
        }
        Commands::Verify => {
            let report = validation::verify_outputs(&root)?;
            println!("{}", serde_json::to_string_pretty(&report)?);
        }
        Commands::Export => {
            export::composite_and_export(&root)?;
            let report = validation::verify_outputs(&root)?;
            println!("{}", serde_json::to_string_pretty(&report)?);
        }
    }

    Ok(())
}
