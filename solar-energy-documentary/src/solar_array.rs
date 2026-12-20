use serde_json::json;
use std::fs;
pub fn layout() {
    let mut points = vec![];
    for j in 0..200 {
        for i in 0..400 {
            let x = (i as f64 - 199.5) * 1.16 + (i / 40 - 5) as f64 * 5.;
            let y = (j as f64 - 99.5) * 4.6 + (j / 20 - 5) as f64 * 6.;
            points.push([x, y, 1.25]);
        }
    }
    assert_eq!(points.len(), 80000);
    fs::write("data/site.json",json!({"positions":points,"rating":620,"capacity_mwp":49.6,"terrain":[[-330,-580,0],[330,-580,0],[330,580,0],[-330,580,0]]}).to_string()).unwrap();
}
