use serde_json::json;
use std::fs;
pub fn build() {
    let calc = |volts: f64| 1e6 / (3f64.sqrt() * volts);
    let mut phase = vec![];
    for i in 0..600 {
        phase
            .push([0., 1., 2.].map(|k| (std::f64::consts::TAU * (i as f64 / 600. - k / 3.)).sin()));
    }
    assert!((calc(11000.) / calc(132000.) - 12.).abs() < 1e-9);
    fs::write("data/electrical_data.json",json!({"P":1e6,"PF":1.0,"r_per_phase":1,"amps":[calc(11000.),calc(132000.)],"loss_ratio":144,"voltage":[800,33000,132000,33000,11000,400,230],"hz":50,"period_ms":20,"ac":phase,"watts_pd":9.*2.22}).to_string()).unwrap();
}
