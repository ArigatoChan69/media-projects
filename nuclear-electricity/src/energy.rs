use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ThreePhaseSample {
    pub t_ms: f32,
    pub phase_a: f32,
    pub phase_b: f32,
    pub phase_c: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LossComparison {
    pub label: String,
    pub voltage_kv: f32,
    pub power_mw: f32,
    pub current_a: f32,
    pub resistance_ohm: f32,
    pub loss_mw: f32,
    pub relative_loss_pct: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EnergyVisualizationData {
    pub grid_frequency_hz: f32,
    pub three_phase_waveforms: Vec<ThreePhaseSample>,
    pub loss_comparisons: Vec<LossComparison>,
    pub voltage_progression_kv: Vec<(String, f32)>,
}

pub fn generate_energy_data() -> EnergyVisualizationData {
    let freq = 50.0_f32;
    let mut waves = Vec::with_capacity(201);
    for i in 0..=200 {
        // Two full cycles of 50 Hz = 40 ms
        let t_ms = i as f32 * 0.2;
        let omega_t = std::f32::consts::TAU * freq * (t_ms / 1000.0);
        let deg120 = 120.0_f32.to_radians();
        waves.push(ThreePhaseSample {
            t_ms,
            phase_a: omega_t.sin(),
            phase_b: (omega_t - deg120).sin(),
            phase_c: (omega_t - 2.0 * deg120).sin(),
        });
    }

    // Illustrative 100 MW transfer at unity power factor over R = 10 ohm line
    let p_mw = 100.0_f32;
    let r_ohm = 10.0_f32;
    let make_case = |label: &str, v_kv: f32, base_loss: f32| -> LossComparison {
        // I = P / (sqrt(3) * V) for 3-phase line current
        let i_a = (p_mw * 1e6) / (3.0_f32.sqrt() * v_kv * 1e3);
        let loss_mw = (3.0 * i_a * i_a * r_ohm) / 1e6;
        LossComparison {
            label: label.into(),
            voltage_kv: v_kv,
            power_mw: p_mw,
            current_a: (i_a * 10.0).round() / 10.0,
            resistance_ohm: r_ohm,
            loss_mw: (loss_mw * 1000.0).round() / 1000.0,
            relative_loss_pct: ((loss_mw / base_loss) * 10000.0).round() / 100.0,
        }
    };

    let base_i = (p_mw * 1e6) / (3.0_f32.sqrt() * 20.0_f32 * 1e3);
    let base_loss = (3.0 * base_i * base_i * r_ohm) / 1e6;

    let loss_comparisons = vec![
        make_case("Generator Output (20 kV)", 20.0, base_loss),
        make_case("10x Higher Voltage (200 kV -> 1/100 Loss)", 200.0, base_loss),
        make_case("Grid Transmission (275 kV)", 275.0, base_loss),
    ];

    let voltage_progression_kv = vec![
        ("Generator".into(), 20.0),
        ("Transmission".into(), 275.0),
        ("Subtransmission".into(), 132.0),
        ("Primary Distribution".into(), 33.0),
        ("Secondary Distribution".into(), 11.0),
        ("Low Voltage (Phase-Phase)".into(), 0.400),
        ("Low Voltage (Phase-Neutral)".into(), 0.230),
    ];

    EnergyVisualizationData {
        grid_frequency_hz: freq,
        three_phase_waveforms: waves,
        loss_comparisons,
        voltage_progression_kv,
    }
}
