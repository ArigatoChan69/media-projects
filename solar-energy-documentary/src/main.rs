mod camera;
mod electrical;
mod render;
mod solar_array;
mod timeline;
mod validation;
fn main() {
    if let Some(s) = std::env::args().nth(1) {
        render::run(s.parse().unwrap());
        return;
    }
    solar_array::layout();
    timeline::build();
    electrical::build();
}
