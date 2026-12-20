use serde_json::{json, Value};
use std::fs;
pub fn build() {
    let mut scenes: Value =
        serde_json::from_str(&fs::read_to_string("data/speech.json").unwrap()).unwrap();
    let mut end = 0;
    for (i, c) in scenes.as_array_mut().unwrap().iter_mut().enumerate() {
        let a = c["start"].as_i64().unwrap() * 60;
        let d = c["duration"].as_i64().unwrap() * 60;
        assert_eq!(a, end);
        end = a + d;
        c["first"] = json!(a);
        c["frames"] = json!(d);
        let lines = c["lines"].as_array_mut().unwrap();
        let size = |v: &Value| (v["sec"].as_f64().unwrap() * 60.).ceil() as i64;
        let gap = (d - lines.iter().map(size).sum::<i64>()) as f64 / (lines.len() as f64 + 1.);
        assert!(gap > 5.);
        let mut pos = a as f64 + gap;
        for l in lines {
            let len = size(l);
            l["frame"] = json!(pos.round() as i64);
            l["length"] = json!(len);
            pos += len as f64 + gap;
        }
        c["id"] = json!(i + 1);
    }
    assert_eq!(end, 18000);
    let shots = vec![
        (0, "room"),
        (4, "plug"),
        (9, "phone"),
        (11, "opening"),
        (15, "fusion"),
        (24, "photons"),
        (30, "earth"),
        (40, "site"),
        (48, "piles"),
        (55, "install"),
        (63, "dashboard"),
        (75, "macro"),
        (81, "layers"),
        (86, "silicon"),
        (97, "circuit"),
        (105, "string"),
        (114, "inverter"),
        (118, "mppt"),
        (123, "waves"),
        (135, "transformer"),
        (141, "flux"),
        (152, "loss"),
        (165, "station"),
        (170, "lineup"),
        (174, "pylons"),
        (181, "grid"),
        (195, "town"),
        (201, "stepdown"),
        (211, "phases"),
        (219, "street"),
        (225, "service"),
        (229, "meter"),
        (236, "board"),
        (245, "socket"),
        (251, "adapter"),
        (255, "explode"),
        (265, "pd"),
        (271, "charge"),
        (276, "ions"),
        (285, "resume"),
        (288, "charging"),
        (292, "journey"),
        (296, "final"),
    ];
    fs::write("data/timeline.json",serde_json::to_string_pretty(&json!({"scenes":scenes,"fps":60,"frames":end,"shots":shots,"delivery":[1920,1080],"production":[3840,2160]})).unwrap()).unwrap();
    super::camera::build(&shots);
}
