// Linux host for the unmodified stopwatch library from original/src/lib.rs.
use Button::{LapReset, StartPause};
use std::ffi::{CString, c_char};
use stopwatch::{
    Button, Controls, Debouncer, Screen, format_time,
    render::{PIXELS, Renderer, Rows},
};

#[repr(C)]
#[derive(Default)]
struct Event {
    us: u64,
    value: i32,
}

unsafe extern "C" {
    fn sw_init(title: *const c_char, arg: *const c_char) -> i32;
    fn sw_close();
    fn sw_next(ev: *mut Event) -> i32;
    fn sw_report(
        total: u64,
        running: i32,
        laps: u32,
        lap: u64,
        screen: i32,
        label: *const u8,
        n: usize,
    );
    fn sw_frame(fb: *const u16, n: usize, visible: i32);
    fn sw_due(total: u64, running: i32, laps: u32, screen: i32) -> i32;
    fn sw_battery() -> i32;
    fn sw_ns() -> u64;
    fn sw_result(logic: u64, frames: u64, checksum: u64, fb: *const u16, n: usize);
}

#[derive(Default)]
struct Inputs {
    left: Debouncer,
    right: Debouncer,
}

impl Inputs {
    fn poll(&mut self, c: &mut Controls, mask: i32, now: u64) {
        let a = self.left.poll(mask & 1 != 0, now);
        let b = self.right.poll(mask & 2 != 0, now);
        match (a, b) {
            (Some(t), Some(u)) if u < t => {
                c.press(LapReset, u);
                c.press(StartPause, t);
            }
            _ => {
                if let Some(t) = a {
                    c.press(StartPause, t);
                }
                if let Some(u) = b {
                    c.press(LapReset, u);
                }
            }
        }
        c.tick(now, mask & 2 != 0);
    }
}

fn bench(fb: &mut [u16]) {
    let mut c = Controls::default();
    let mut checksum = 0u64;
    let begin = unsafe { sw_ns() };
    for i in 0..2_000_000u64 {
        let t = i * 127;
        if i % 997 == 0 {
            c.press(StartPause, t);
        } else if i % 211 == 0 {
            c.press(LapReset, t);
        }
        c.tick(t, false);
        checksum +=
            c.watch.elapsed_us(t) + c.watch.lap_us.unwrap_or(0) + u64::from(c.watch.lap_count);
    }
    let middle = unsafe { sw_ns() };
    let mut r = Renderer::default();
    let mut rows = Rows::default();
    c = Controls::default();
    c.press(StartPause, 0);
    for i in 0..1500u64 {
        let t = i * 20_000;
        if i % 125 == 124 {
            c.press(LapReset, t);
        }
        c.tick(t, false);
        rows.clear();
        r.draw(fb, &mut rows, &c.watch, t, || {});
        checksum += u64::from(fb[((i * 443) % 217156) as usize]);
    }
    let end = unsafe { sw_ns() };
    unsafe {
        sw_result(
            middle - begin,
            end - middle,
            checksum,
            fb.as_ptr(),
            fb.len(),
        );
    }
}

fn session(mode: i32, fb: &mut [u16]) {
    let mut c = Controls::default();
    let mut keys = Inputs::default();
    let mut r = Renderer::default();
    let mut rows = Rows::default();
    let mut ev = Event::default();
    loop {
        // The C harness fills this local struct synchronously and retains no pointers.
        let op = unsafe { sw_next(&mut ev) } as u8;
        let t = ev.us;
        match op {
            b'A' => c.press(StartPause, t),
            b'B' => c.press(LapReset, t),
            b'T' => c.tick(t, ev.value != 0),
            b'P' | b'G' => keys.poll(&mut c, ev.value, t),
            b'Z' => {
                c = Controls::default();
                keys = Inputs::default();
                r = Renderer::default();
                fb.fill(0);
            }
            b'F' => (),
            _ => break,
        }
        let total = c.watch.elapsed_us(t);
        let running = i32::from(c.watch.running());
        let screen = match c.screen() {
            Screen::Timer => 0,
            Screen::Sleep => 1,
            Screen::Blackout { .. } => 2,
            Screen::Battery => 3,
        };
        if mode == 0
            && (op != b'G' || unsafe { sw_due(total, running, c.watch.lap_count, screen) } == 0)
        {
            continue;
        }
        if op == b'F' || op == b'G' {
            let pct = if op == b'G' {
                unsafe { sw_battery() }
            } else {
                ev.value
            };
            let visible = screen == 0 || (screen == 3 && pct >= 0);
            rows.clear();
            if screen == 0 {
                r.draw(fb, &mut rows, &c.watch, t, || {});
            } else if visible {
                r.draw_battery(fb, &mut rows, pct as u8, || {});
            }
            unsafe {
                sw_frame(fb.as_ptr(), fb.len(), i32::from(visible));
            }
        }
        if op != b'F' {
            let label = format_time(total);
            let text = label.as_str();
            unsafe {
                sw_report(
                    total,
                    running,
                    c.watch.lap_count,
                    c.watch.lap_us.unwrap_or(0),
                    screen,
                    text.as_ptr(),
                    text.len(),
                );
            }
        }
    }
}
fn main() {
    let arg = CString::new(std::env::args().nth(1).unwrap_or_default()).unwrap();
    let mode = unsafe { sw_init(c"Stopwatch | Rust".as_ptr(), arg.as_ptr()) };
    let mut fb = [0u16; PIXELS];
    if mode == 2 {
        bench(&mut fb);
    } else {
        session(mode, &mut fb);
    }
    unsafe {
        sw_close();
    }
}
