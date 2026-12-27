// Host-side oracle for scripted raw-button samples. Link the unmodified
// upstream Rust stopwatch library. Each invocation starts with fresh state.
use std::io::{self, Read, Write};
use stopwatch::{Button, Controls, Debouncer, Screen};

fn main() -> io::Result<()> {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input)?;
    assert_eq!(input.len() % 16, 0);
    let mut out = io::BufWriter::new(io::stdout().lock());
    let (mut large, mut small) = (Debouncer::default(), Debouncer::default());
    let mut controls = Controls::default();
    for pair in input.chunks_exact(16) {
        let now = u64::from_le_bytes(pair[..8].try_into().unwrap());
        let raw = u64::from_le_bytes(pair[8..].try_into().unwrap());
        let a = large.poll(raw & 1 != 0, now);
        let b = small.poll(raw & 2 != 0, now);
        // Apply both accepted presses in timestamp order, large button first on ties.
        let mut edges = [(a, Button::StartPause), (b, Button::LapReset)];
        if let (Some(t), Some(u)) = (a, b) {
            if u < t { edges.swap(0, 1); }
        }
        for (stamp, button) in edges {
            if let Some(t) = stamp { controls.press(button, t); }
        }
        controls.tick(now, raw & 2 != 0);
        let screen = match controls.screen() {
            Screen::Timer => 0,
            Screen::Sleep => 1,
            Screen::Blackout { .. } => 2,
            Screen::Battery => 3,
        };
        let watch = &controls.watch;
        let flags = u32::from(watch.running()) | (screen << 1);
        out.write_all(&watch.elapsed_us(now).to_le_bytes())?;
        out.write_all(&watch.lap_us.unwrap_or(0).to_le_bytes())?;
        out.write_all(&watch.lap_count.to_le_bytes())?;
        out.write_all(&flags.to_le_bytes())?;
    }
    out.flush()
}
