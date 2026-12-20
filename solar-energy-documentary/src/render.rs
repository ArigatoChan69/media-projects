use super::validation;
use serde_json::Value;
use std::{
    env, fs,
    io::Write,
    process::{Command, Stdio},
    time::Instant,
};
pub fn run(width: i64) {
    let base = format!("/var/tmp/sun/{}", width);
    fs::create_dir_all(&base).unwrap();
    let doc: Value =
        serde_json::from_str(&fs::read_to_string("data/timeline.json").unwrap()).unwrap();
    let mut list = String::new();
    for c in doc["scenes"].as_array().unwrap() {
        let id = c["id"].as_i64().unwrap();
        let start = c["first"].as_i64().unwrap();
        let n = c["frames"].as_i64().unwrap();
        let path = format!("{}/{:02}.mp4", base, id);
        list += &format!("file '{}'\n", path);
        if validation::frames(&path, n) {
            continue;
        }
        if id
            > env::var("LAST")
                .unwrap_or("11".into())
                .parse::<i64>()
                .unwrap()
        {
            return;
        }
        let timer = Instant::now();
        let tmp = format!("{}/rendering.mp4", base);
        let mem = fs::read_to_string("/proc/meminfo").unwrap();
        let mem = mem.lines().find(|l| l.starts_with("MemAvailable")).unwrap();
        eprintln!("{}: rendering {}..{} | {}", id, start, start + n, mem);
        let mut gen = Command::new("/var/tmp/sun/cahaya")
            .args([
                start.to_string(),
                (start + n).to_string(),
                width.to_string(),
            ])
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let small = width < 1920;
        let status = Command::new("ffmpeg")
            .args([
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "yuv420p",
                "-s",
                &format!("{}x{}", width, width * 9 / 16),
                "-r",
                "60",
                "-i",
                "-",
                "-c:v",
                "libx264",
                "-preset",
                if small { "ultrafast" } else { "veryfast" },
                "-threads",
                "3",
                "-crf",
                if small { "22" } else { "16" },
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-g",
                "120",
                "-video_track_timescale",
                "60000",
                &tmp,
            ])
            .stdin(Stdio::from(gen.stdout.take().unwrap()))
            .status()
            .unwrap();
        assert!(gen.wait().unwrap().success() && status.success() && validation::frames(&tmp, n));
        fs::rename(tmp, &path).unwrap();
        let mut log = fs::OpenOptions::new()
            .append(true)
            .create(true)
            .open("qa/performance.tsv")
            .unwrap();
        writeln!(
            log,
            "{}\t{}\t{}\t{:.3}\t{}\t{}",
            width,
            id,
            n,
            timer.elapsed().as_secs_f64(),
            fs::metadata(&path).unwrap().len(),
            mem
        )
        .unwrap();
    }
    fs::write(format!("{}/list.txt", base), list).unwrap();
}
