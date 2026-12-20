use serde_json::json;
use std::fs;
pub fn build(shots: &[(i32, &str)]) {
    let mut out = vec![];
    for (k, (start, n)) in shots.iter().enumerate() {
        let len = (shots.get(k + 1).map(|v| v.0).unwrap_or(300) - start) * 60;
        for f in 0..len {
            let t = f as f64 / len as f64;
            let path = t * t * (3. - 2. * t) * 0.65 + t * 0.35;
            out.push(json!([n, f, len, path]));
        }
    }
    fs::write("data/camera_paths.json", json!(out).to_string()).unwrap();
}
