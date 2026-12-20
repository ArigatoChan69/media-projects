use std::process::Command;
pub fn frames(path: &str, expected: i64) -> bool {
    let Ok(out) = Command::new("ffprobe")
        .args([
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames,r_frame_rate",
            "-of",
            "csv=p=0",
            path,
        ])
        .output()
    else {
        return false;
    };
    out.status.success()
        && String::from_utf8_lossy(&out.stdout).trim() == format!("60/1,{}", expected)
}
