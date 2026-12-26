use serde::{Deserialize, Serialize};
use std::path::{Path, PathBuf};

pub const PROJECT_TITLE: &str = "THE JOURNEY OF ELECTRICITY";
pub const MALAY_TITLE: &str = "DARI SEKECIL ATOM HINGGA MENERANGI DUNIA";
pub const CREATOR_CREDIT: &str = "A FILM BY MARZUKI";

pub const DURATION_SECONDS: u32 = 300;
pub const FPS: u32 = 60;
pub const TOTAL_FRAMES: u32 = DURATION_SECONDS * FPS; // 18,000
pub const WIDTH: u32 = 1920;
pub const HEIGHT: u32 = 1080;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ColorPalette {
    pub background: String,
    pub electric_cyan: String,
    pub thermal_amber: String,
    pub mechanical_gold: String,
    pub cold_water: String,
    pub steam_white: String,
    pub typography_white: String,
    pub signal_red: String,
    pub steel_grey: String,
    pub tropical_green: String,
}

impl Default for ColorPalette {
    fn default() -> Self {
        Self {
            background: "#07111F".into(),
            electric_cyan: "#00D9FF".into(),
            thermal_amber: "#FF941F".into(),
            mechanical_gold: "#E8BC65".into(),
            cold_water: "#287DFF".into(),
            steam_white: "#E6EDF4".into(),
            typography_white: "#F5F5F2".into(),
            signal_red: "#FF354D".into(),
            steel_grey: "#697783".into(),
            tropical_green: "#2B5E3A".into(),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RenderConfig {
    pub engine: String,
    pub samples: u32,
    pub hero_samples: u32,
    pub use_raytracing: bool,
    pub use_motion_blur: bool,
    pub resolution_x: u32,
    pub resolution_y: u32,
    pub fps: u32,
    pub seed: u64,
}

impl Default for RenderConfig {
    fn default() -> Self {
        Self {
            engine: "BLENDER_EEVEE_NEXT".into(),
            samples: 4,
            hero_samples: 8,
            use_raytracing: false,
            use_motion_blur: true,
            resolution_x: WIDTH,
            resolution_y: HEIGHT,
            fps: FPS,
            seed: 20261226,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProjectConfig {
    pub title: String,
    pub malay_title: String,
    pub creator: String,
    pub duration_seconds: u32,
    pub fps: u32,
    pub total_frames: u32,
    pub width: u32,
    pub height: u32,
    pub grid_frequency_hz: u32,
    pub palette: ColorPalette,
    pub render: RenderConfig,
}

impl Default for ProjectConfig {
    fn default() -> Self {
        Self {
            title: PROJECT_TITLE.into(),
            malay_title: MALAY_TITLE.into(),
            creator: CREATOR_CREDIT.into(),
            duration_seconds: DURATION_SECONDS,
            fps: FPS,
            total_frames: TOTAL_FRAMES,
            width: WIDTH,
            height: HEIGHT,
            grid_frequency_hz: 50,
            palette: ColorPalette::default(),
            render: RenderConfig::default(),
        }
    }
}

pub fn project_root() -> PathBuf {
    std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

pub fn ensure_dir(path: &Path) -> anyhow::Result<()> {
    if !path.exists() {
        std::fs::create_dir_all(path)?;
    }
    Ok(())
}
