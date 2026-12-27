# Shared constants

[Firmware map](../bytes.md) · [Raw hex](../firmware.hex.txt)

File offsets `0x0374` through `0x056B`. Each row starts with the offset and the bytes in file order. Source line numbers refer to the linked Blood files.

[release/src/main.blood](../../source/firmware/release/src/main.blood) · [standard/src/main.blood](../../source/standard/src/main.blood) · [battery/src/battery.blood](../../source/firmware/battery/src/battery.blood) · [panel/src/panel.blood](../../source/firmware/panel/src/panel.blood) · [controls/src/step.blood](../../source/firmware/controls/src/step.blood) · [roundtiles/src/main.blood](../../source/firmware/roundtiles/src/main.blood)

```text

release/src/main.blood  ·  L188   if changed || (status == 1 && now-last >= 20000) {
0374  20 4E 00 00  Screen refresh interval     While running, the watch redraws the time after 20,000 microseconds. The startup failure loop uses the same delay.  [used at 0x0575, 0x0670]

release/src/main.blood  ·  L95   priv const STATE:u32 = 0x3fcb0000
0378  00 00 CB 3F  Stopwatch state             RAM address for button history, timing, laps and screen state.  [used at 0x0589, 0x05F2, 0x0602, 0x0615, 0x0625, 0x0A07, 0x0A2B, 0x0A34, 0x0A3D, 0x0A46, 0x106E, 0x1086]

release/src/main.blood  ·  L93   priv const FONTS:u32 = 0x3fca0000
037C  00 00 CA 3F  Expanded font buffer        RAM address where the watch builds the glyph masks used for drawing.  [used at 0x05A0, 0x0AD5, 0x2AD9]

standard/src/main.blood  ·  L9   priv const OUTPUT:u32 = 47259
0380  9B B8 00 00  Expanded font size          The five font faces occupy 47,259 bytes after expansion.  [used at 0x05A3, 0x05B3, 0x1980, 0x19D2, 0x1A07, 0x1A1B, 0x1A2F, 0x1A43, 0x1A57, 0x1ACF, 0x2AE1, 0x2B20, 0x2C6F]

release/src/main.blood  ·  L167   let n = Chip.inflate(FONTS,47259,0x3fc98000,824,0)
0384  00 80 C9 3F  Packed font address         Start of the 824-byte font table in data RAM.  [used at 0x05A6, 0x2AE7]

release/src/main.blood  ·  L169   Chip.delay_us(100000) }
0388  A0 86 01 00  Font error delay            Waits 100 milliseconds per loop if the font expansion returns the wrong length.  [used at 0x05B9]

release/src/main.blood  ·  L35   Chip.write(protect,0x50d83aa1)
038C  A1 3A D8 50  Watchdog write key          Temporarily unlocks RTC and timer watchdog settings during startup.  [used at 0x0714]

release/src/main.blood  ·  L24   priv const TIMER:u32 = 0x60023000
0390  00 30 02 60  System timer base           Starting address of the registers used to latch and read the system timer.  [used at 0x0743, 0x0756, 0x0767, 0x090B, 0x090E, 0x11FB, 0x1206, 0x121A, 0x1223, 0x122E, 0x125B, 0x126E, 0x127F]

release/src/main.blood  ·  L43   Chip.write(TIMER+4,0x40000000)
0394  00 00 00 40  Timer snapshot request      Sets bit 30 to capture the current timer count.  [used at 0x0746, 0x0E0A, 0x11FE, 0x125E]

release/src/main.blood  ·  L45   if Chip.read(TIMER+4) & 0x20000000 != 0 {
0398  00 00 00 20  Timer snapshot ready        Bit 29 indicates that the captured count is ready to read.  [used at 0x075E, 0x08EA, 0x120E, 0x1276]

release/src/main.blood  ·  L46   return Chip.read(TIMER+0x44) & 0x7fffffff
039C  FF FF FF 7F  Timer count mask            Keeps the low 31 bits of the startup timer sample.  [used at 0x0770, 0x094F, 0x0DA2]

release/src/main.blood  ·  L220   priv const RTC_BASE:u32 = 0x60008000
03A0  00 80 00 60  Real-time clock base        Starting address for clock, sleep, alarm and watchdog registers.  [used at 0x0791, 0x079A, 0x07A6, 0x07B5, 0x0846, 0x0B6B, 0x0B80, 0x0B98, 0x0BA3, 0x0C72, 0x0C7E, 0x0C8B, 0x0CA1, 0x0CBA, 0x0CC8, 0x0CE1, 0x0CFC, 0x0D69, 0x0D9A, 0x0DA8, 0x0DB1, 0x0DBA, 0x0DC3, 0x0E23, 0x0E34, 0x0E4A, 0x0E57, 0x0E63, 0x0E6F, 0x0E7C, 0x0E88, 0x0E97, 0x0EA5, 0x0EB4, 0x0EC3, 0x0ED4, 0x0EE3, 0x0EF7, 0x0F06, 0x0F19, 0x0F6D, 0x0F81, 0x0F91, 0x0FA6, 0x0FBD, 0x0FC7, 0x0FD1, 0x0FFE, 0x1009, 0x1013, 0x101D, 0x1026, 0x102F, 0x103A, 0x1043, 0x104C]

release/src/main.blood  ·  L57   Chip.write(0x600080b8,0x8f1d312a)
03A4  2A 31 1D 8F  Super watchdog write key    Unlocks the separate super watchdog before startup enables automatic feeding.  [used at 0x079D]

release/src/main.blood  ·  L58   Chip.write(0x600080b4,swd | 0x80000000)
03A8  00 00 00 80  High bit                    Enables automatic super watchdog feeding. The same bit also triggers RTC requests.  [used at 0x07A9, 0x084F, 0x0947, 0x0B83, 0x0CCB, 0x0E2B, 0x0EB7, 0x2885]

release/src/main.blood  ·  L60   let rtc = end_watchdog(0x60008098,0x600080b0,0x7fffefff)
03AC  98 80 00 60  RTC watchdog settings       Address of the RTC watchdog configuration register.  [used at 0x07C0]
03B0  B0 80 00 60  RTC watchdog protection     Address used to unlock and relock RTC watchdog settings.  [used at 0x07C3]
03B4  FF EF FF 7F  RTC watchdog mask           Clears the boot and regular enable bits while preserving the remaining settings.  [used at 0x07C6]

release/src/main.blood  ·  L25   priv const CLK0:u32 = 0x600c0018
03B8  00 00 0C 60  Peripheral control base     Shared register page for peripheral clocks and resets. The first clock register is 24 bytes in.  [used at 0x07CE, 0x07D1, 0x07E4, 0x07E7, 0x07FA, 0x080E, 0x085C, 0x086D, 0x0870, 0x0883, 0x0894, 0x0897, 0x08AA, 0x08BB, 0x08DF, 0x08E2, 0x08F5, 0x08F8, 0x1FFB, 0x1FFE, 0x2010, 0x2013, 0x2025, 0x2028, 0x203B, 0x204B, 0x22C4, 0x22D4, 0x2310, 0x2313]

release/src/main.blood  ·  L62   Chip.write(CLK0,Chip.read(CLK0) | 0x2000a000)
03BC  00 A0 00 20  Timer clock gates           Enables clocks for both timer groups and the system timer.  [used at 0x07D9, 0x0802, 0x0808, 0x0816]

release/src/main.blood  ·  L63   Chip.write(RST0,Chip.read(RST0) & 0xdfff5fff)
03C0  FF 5F FF DF  Timer reset mask            Clears the reset bits for the three timer blocks.  [used at 0x07EF]

release/src/main.blood  ·  L65   let tg0 = end_watchdog(0x6001f048,0x6001f064,0x7fffbfff)
03C4  48 F0 01 60  Timer 0 watchdog settings   Configuration address for the watchdog in timer group 0.  [used at 0x0823]
03C8  64 F0 01 60  Timer 0 watchdog protection  Address used to unlock and relock the timer group 0 watchdog.  [used at 0x0826]
03CC  FF BF FF 7F  Timer watchdog mask         Clears the boot and regular watchdog enable bits in both timer groups.  [used at 0x0829, 0x0837]

release/src/main.blood  ·  L66   let tg1 = end_watchdog(0x60020048,0x60020064,0x7fffbfff)
03D0  48 00 02 60  Timer 1 watchdog settings   Configuration address for the watchdog in timer group 1.  [used at 0x0831]
03D4  64 00 02 60  Timer 1 watchdog protection  Address used to unlock and relock the timer group 1 watchdog.  [used at 0x0834]

release/src/main.blood  ·  L77   Chip.write(RST0,Chip.read(RST0) & 0xdfffffff)
03D8  FF FF FF DF  Timer reset release         Clears the system timer reset bit on a second startup attempt.  [used at 0x0900]

release/src/main.blood  ·  L79   Chip.write(TIMER,(Chip.read(TIMER) & 0xe7ffffff) | 0x40000001)
03DC  FF FF FF E7  Timer stall mask            Clears the bits that would pause the timer when a CPU stalls.  [used at 0x0916]
03E0  01 00 00 40  System timer enable         Turns on timer unit 0 and its clock.  [used at 0x091C]

release/src/main.blood  ·  L86   if ticks >= 3584 && ticks <= 4864 { return true }
03E4  00 0E 00 00  Minimum startup ticks       The timer must advance at least 3,584 ticks during the 256-microsecond startup check.  [used at 0x0955]
03E8  00 13 00 00  Maximum startup ticks       The startup check accepts at most 4,864 ticks over 256 microseconds.  [used at 0x095B]

release/src/main.blood  ·  L221   priv const RTC_GPIO:u32 = 0x60004000
03EC  00 40 00 60  GPIO register base          Starting address for pin input, output and wake settings.  [used at 0x0973, 0x0993, 0x099D, 0x09ED, 0x09F7, 0x0B37, 0x0DCC, 0x0DD9, 0x0F30, 0x0F3B, 0x0F52, 0x0FDD, 0x0FE8, 0x0FF3, 0x11D7, 0x1DF3, 0x1DFD, 0x1E4D, 0x1E5B, 0x1E7B, 0x1E9F, 0x1ED3, 0x1EDE, 0x1EE9, 0x1F13, 0x1F1E, 0x1F2E, 0x1F3E, 0x22E7, 0x23C7, 0x23DA, 0x2403, 0x241E, 0x2433, 0x2441, 0x2453, 0x245E, 0x2474, 0x2487, 0x24CB, 0x24E3, 0x2589, 0x25F3, 0x25FE]

release/src/main.blood  ·  L105   Chip.write(0x60009004,0x1b00)
03F0  00 90 00 60  Pin routing page            Shared register page for pin functions. The GPIO0 register is four bytes in.  [used at 0x097D, 0x0988]
03F4  00 1B 00 00  GPIO0 input settings        Configures the GPIO0 button input with a pull-up. The battery bus uses the same pin settings.  [used at 0x0980, 0x23AE]

release/src/main.blood  ·  L106   Chip.write(0x60009010,0x1a00)
03F8  00 1A 00 00  GPIO3 input settings        Configures the GPIO3 button input with the board supplying its bias.  [used at 0x098B]

battery/src/battery.blood  ·  L10   priv const SCL:u32 = 0x4000 // GPIO14
03FC  00 40 00 00  Battery clock pin           Selects GPIO14 for the battery bus clock. The same bit selects GPIO46 in the upper pin bank.  [used at 0x09A0, 0x09FA, 0x23CA, 0x23E2, 0x2444, 0x2456, 0x24E6]

release/src/main.blood  ·  L112   Chip.write(0x60004074+pin*4,0)
0400  74 40 00 60  Pin configuration table     Each GPIO pin has a four-byte settings register starting at this address.  [used at 0x09B9, 0x1DBF, 0x2387]

release/src/main.blood  ·  L113   Chip.write(0x60004554+pin*4,0x500)
0404  54 45 00 60  Output signal table         Base address of the registers that select each pin's output signal.  [used at 0x09C8, 0x1DCE, 0x2112, 0x2396]

release/src/main.blood  ·  L114   Chip.write(0x60009004+pin*4,0x1800)
0408  04 90 00 60  Pin function table          Base address for the pin function registers, indexed by pin number.  [used at 0x09D8, 0x1DDE, 0x23A6]

panel/src/panel.blood  ·  L23   Bus.write32(IO_MUX + pin*4, 0x1800)
040C  00 18 00 00  Display pin settings        Selects GPIO routing and drive strength for display output pins.  [used at 0x09E0, 0x1DE6]

release/src/main.blood  ·  L96   priv const LIVE:u32 = 0x3fcb0100
0410  00 01 CB 3F  Live sample                 RAM address for the latest time, lap, count and control flags.  [used at 0x0A16, 0x0A7E, 0x0A95]

release/src/main.blood  ·  L94   priv const TILE:u32 = 0x3fcac000
0414  00 C0 CA 3F  Display tile buffer         RAM address of one 466-by-16 strip of pixels.  [used at 0x0A4F, 0x0AD2]

release/src/main.blood  ·  L133   let _ = Chip.send(TILE,7456,RECT)
0418  20 1D 00 00  Pixels per strip            One full strip contains 7,456 pixels, each stored in a 16-bit word.  [used at 0x0A52, 0x1B40, 0x1BB6, 0x1BD4, 0x227D]

release/src/main.blood  ·  L98   priv const RECT:u32 = 0x3fcb0140
041C  40 01 CB 3F  Screen rectangle            RAM address of the x position, y position, width and height sent to the panel.  [used at 0x0A55]

release/src/main.blood  ·  L138   let mask = if mode == 2 { 0x3fffffffu32 } else if mode == 1 { 0x1fffff0u32 } else { Chip.dirty(FRAME,LIVE) }
0420  FF FF FF 3F  Full redraw mask            Selects all 30 strips when the watch starts or changes screens.  [used at 0x0A6A]
0424  F0 FF FF 01  Time and labels mask        Selects strips 4 through 24 to refresh the time, action labels and lap details.  [used at 0x0A75, 0x189F]

release/src/main.blood  ·  L97   priv const FRAME:u32 = 0x3fcb0120
0428  20 01 CB 3F  Displayed sample            RAM address of the sample used for the current frame and compared with the next live sample.  [used at 0x0A7B, 0x0A8D, 0x0AD8]

release/src/main.blood  ·  L143   Chip.write(ROWS+2048,tile)
042C  00 18 CB 3F  Current strip index         The renderer reads the selected strip number 2,048 bytes into the rows buffer.  [used at 0x0AC7]

release/src/main.blood  ·  L99   priv const ROWS:u32 = 0x3fcb1000
0430  00 10 CB 3F  Rows buffer                 RAM address passed to the renderer with the current strip selection.  [used at 0x0ACF]

release/src/main.blood  ·  L226   ((g >> 3) & 1) | (((g ^ 1) & 1) << 1) | (Chip.read(0x60038004) & 4)
0434  00 80 03 60  USB status page             The sleep check reads the USB register four bytes into this page.  [used at 0x0B53]

release/src/main.blood  ·  L233   let select = Chip.read(RTC_BASE+0x0c) & 0x38000000
0438  00 00 00 38  RTC selection mask          Preserves three selection bits while requesting a fresh RTC reading.  [used at 0x0B73]

release/src/main.blood  ·  L255   Chip.write(RTC_BASE+8,(target >> 32).to_u32() | 0x10000)
043C  00 00 01 00  RTC alarm enable            Sets bit 16 above the high part of the 48-bit alarm target.  [used at 0x0C47, 0x0C8E]

release/src/main.blood  ·  L258   let bridge = Chip.read(RTC_BASE+0x18) & 0x400000
0440  00 00 40 00  RTC bridge setting          Preserves the bridge bit when requesting sleep.  [used at 0x0CC2]

release/src/main.blood  ·  L262   for i in 0..32768u32 {
0444  00 80 00 00  Sleep request limit         Limits polling to 32,768 iterations if the CPU keeps running after a sleep request.  [used at 0x0CD6, 0x2406, 0x2426, 0x2436, 0x2461, 0x2477, 0x24B3, 0x24D3]

release/src/main.blood  ·  L287   if ticks != 256 && ticks != 81920 { return 64 }
0448  00 40 01 00  Battery sleep interval      Requests 81,920 slow-clock ticks, nominally about 0.6 seconds.  [used at 0x0D90, 0x1131]

release/src/main.blood  ·  L297   if options & 0x1540 != 0 || clock & 0xca000000 != 0 ||
044C  40 15 00 00  RTC power guard             Declines sleep if conflicting power options are active.  [used at 0x0DE6]
0450  00 00 00 CA  Sleep clock guard           Checks for clock settings incompatible with the planned light sleep.  [used at 0x0DEF]

release/src/main.blood  ·  L298   digital & 0x282008 != 0 || periph & 0x40000 != 0 || reg & 0x40000000 != 0 ||
0454  08 20 28 00  Digital power guard         Detects conflicting digital power settings before sleep.  [used at 0x0DF8]
0458  00 00 04 00  Peripheral power guard      Declines sleep if this peripheral power bit is already set.  [used at 0x0E01]

release/src/main.blood  ·  L299   (pin0 | pin3) & 0x3e400 != 0 || Chip.read(RTC_BASE+0x18) & 0x80000000 != 0 ||
045C  00 E4 03 00  Button interrupt guard      Checks both button pins for conflicting interrupt or wake settings.  [used at 0x0E1A]

release/src/main.blood  ·  L309   Chip.write(RTC_BASE,options | 0x2a80)
0460  80 2A 00 00  RTC power options           Sets the power options used to keep clock circuitry running during light sleep.  [used at 0x0E9A]

release/src/main.blood  ·  L310   Chip.write(RTC_BASE+0x74,clock | 0x14008000)
0464  00 80 00 14  Sleep clock options         Sets the RTC clock bits used to retain clock support during light sleep.  [used at 0x0EA8]

release/src/main.blood  ·  L312   Chip.write(RTC_BASE+0x7c,sdio & 0xffdfffff)
0468  FF FF DF FF  SDIO sleep mask             Temporarily clears bit 21 in the SDIO settings during light sleep.  [used at 0x0EC6]

release/src/main.blood  ·  L313   Chip.write(RTC_BASE+0x88,periph & 0xffefffff)
046C  FF FF EF FF  Peripheral sleep mask       Temporarily clears bit 20 in the peripheral power settings.  [used at 0x0ED7]

release/src/main.blood  ·  L315   Chip.write(RTC_BASE+0x90,(digital & 0x07ffffff) | 16)
0470  FF FF FF 07  Digital sleep mask          Clears the five high power-down bits before entering light sleep.  [used at 0x0EE6]

release/src/main.blood  ·  L317   Chip.write(RTC_BASE+0x3c,(wake & 0x7fff) | 0x60000)
0474  00 00 06 00  Wake sources                Selects the GPIO buttons and RTC timer as wake sources.  [used at 0x0F0E]

release/src/main.blood  ·  L318   Chip.write(RTC_BASE+0x68,(reject & 0x80000fff) | 0x4000c000)
0478  FF 0F 00 80  Sleep rejection mask        Preserves unrelated bits before replacing the sleep rejection settings.  [used at 0x0F1C]
047C  00 C0 00 40  Sleep rejection sources     Allows a button or timer event to cancel a pending light sleep request.  [used at 0x0F24, 0x0FA0]

release/src/main.blood  ·  L320   Chip.write(RTC_GPIO+0x74,(pin0 & 0xfffff87f) | 0x2600) // GPIO0 low
0480  00 26 00 00  GPIO0 wake level            Sets the GPIO0 button to wake the watch on a low level.  [used at 0x0F46]

release/src/main.blood  ·  L321   Chip.write(RTC_GPIO+0x80,(pin3 & 0xfffff87f) | 0x2680) // GPIO3 high
0484  80 26 00 00  GPIO3 wake level            Sets the GPIO3 button to wake the watch on a high level.  [used at 0x0F5D]

release/src/main.blood  ·  L323   if Chip.read(RTC_BASE+0x90) & 0xf8000010 == 16 &&
0488  10 00 00 F8  Digital power readback      Selects the six digital power bits checked before requesting sleep.  [used at 0x0F76]

release/src/main.blood  ·  L325   Chip.read(RTC_BASE+0x68) & 0x7ffff000 == 0x4000c000 &&
048C  00 F0 FF 7F  Sleep rejection readback    Selects the rejection settings that must match before sleep.  [used at 0x0F9A]

controls/src/step.blood  ·  L25   if k.raw != k.stable && now >= k.changed && now-k.changed >= 12000 {
0490  E0 2E 00 00  Button debounce interval    A changed button must stay stable for 12 milliseconds. The screen-off idle check uses the same interval.  [used at 0x10DC, 0x1317]

release/src/main.blood  ·  L368   if event & 224 != 0 { next_check = returned+250000 }
0494  90 D0 03 00  Sleep retry delay           Delays the next power check by 250 milliseconds after a failed attempt.  [used at 0x1150, 0x1166]

release/src/main.blood  ·  L384   let addr = 0x600c2000u32 + source*4
0498  00 20 0C 60  Interrupt routing table     Start of the primary CPU's peripheral interrupt routes, one word per source.  [used at 0x11A8]

controls/src/step.blood  ·  L15   priv const CAP:u64 = 359999990000
049C  F0 E8 AB D1  Stopwatch limit             Low 32 bits of the 359,999,990,000-microsecond cap, or 99 hours, 59 minutes and 59.99 seconds.  [used at 0x13AA, 0x13FF, 0x1408, 0x144A]

controls/src/step.blood  ·  L85   else if s.holding != 0 && now >= s.held && now-s.held >= 600000 {
04A0  C0 27 09 00  Long press threshold        At zero, holding the small button for 600 milliseconds starts the screen-off sequence.  [used at 0x1643]

controls/src/step.blood  ·  L88   s.deadline = std.num.min(s.held,18446744073708351615u64)+1200000
04A4  7F B0 ED FF  Deadline overflow guard     Low 32 bits of the latest safe starting time for adding a 1.2-second delay.  [used at 0x167C, 0x16A5]
04A8  80 4F 12 00  Battery screen deadline     The battery screen becomes available after a 1.2-second hold.  [used at 0x16AA]

roundtiles/src/main.blood  ·  L19   let cs=((top/10000)<<16) | (low/10000)
04AC  10 27 00 00  Centisecond divisor         Divides microseconds by 10,000 to obtain hundredths of a second.  [used at 0x1742, 0x1751, 0x175A, 0x1F28]

roundtiles/src/main.blood  ·  L20   let n=if cs>=360000 { 11u32 } else { 8u32 }
04B0  40 7E 05 00  One-hour threshold          At 360,000 hundredths, the watch adds hours and switches to compact digits.  [used at 0x1763]

roundtiles/src/main.blood  ·  L67   let codes:[u8]=if n==11 { "DF I, OQ TV" } else { "dg kn ru" }
04B4  38 83 C9 3F  Long time strip table       Address of the 11 strip codes used to redraw changed digits when hours are shown.  [used at 0x18A9]
04B8  43 83 C9 3F  Short time strip table      Address of the eight strip codes used when the time is under one hour.  [used at 0x18B1]

roundtiles/src/main.blood  ·  L136   for block in 0..3728u32 {
04BC  90 0E 00 00  Tile clearing count         Clears 3,728 pairs of pixels before drawing a fresh strip.  [used at 0x1BAB]

roundtiles/src/main.blood  ·  L4   pub struct Rows { reserved:[u8;2048], window:u32 }
04C0  00 08 00 00  Strip index offset          The current strip number follows 2,048 reserved bytes in the rows buffer.  [used at 0x1BEE, 0x1BFC]

roundtiles/src/main.blood  ·  L148   text(mut tile,fonts,window,label,n,(58u32<<19)|(244u32<<10)|233)
04C4  E9 D0 D3 01  Battery text layout         Packs center x 233, baseline y 244 and shade 58 for the battery percentage.  [used at 0x1C2D]

roundtiles/src/main.blood  ·  L154   text(mut tile,fonts,window|(if compact { 2676u32 } else { 17747u32 }),label,n,(242u32<<19)|(if compact { 253u32<<10 } else { 262u32<<10 })|233)
04C8  74 0A 00 00  Compact digits              Byte offset 2,676 selects the compact time font in the expanded buffer.  [used at 0x1C59]
04CC  53 45 00 00  Large digits                Byte offset 17,747 selects the large time font in the expanded buffer.  [used at 0x1C5F]
04D0  00 00 90 07  Main time shade             Places shade 242 in the high bits of the time layout word.  [used at 0x1C65]
04D4  00 F4 03 00  Compact time baseline       Packs a baseline of 253 pixels into the layout for the time with hours.  [used at 0x1C6B]
04D8  00 18 04 00  Large time baseline         Packs a baseline of 262 pixels into the layout for the time without hours.  [used at 0x1C71]

roundtiles/src/main.blood  ·  L159   let action=if running { 0x11951cfu32 } else if zero { 0x1383a72u32 } else { 0x235a4a30u32 }
04DC  CF 51 19 01  PAUSE label                 Five packed glyph indices spell PAUSE while the stopwatch runs.  [used at 0x1CBE]
04E0  72 3A 38 01  START label                 Five packed glyph indices spell START when the stopwatch is at zero.  [used at 0x1CC9]
04E4  30 4A 5A 23  RESUME label                Six packed glyph indices spell RESUME when the stopwatch is paused.  [used at 0x1CCF]

roundtiles/src/main.blood  ·  L161   text(mut tile,fonts,window|16458,label,k,(108u32<<19)|(118u32<<10)|155)
04E8  4A 40 00 00  Label font                  Byte offset 16,458 selects the action and lap label font.  [used at 0x1CD9, 0x1D10, 0x1D54]
04EC  9B D8 61 03  Primary action layout       Packs center x 155, baseline y 118 and shade 108 for the primary button label.  [used at 0x1CDF]

roundtiles/src/main.blood  ·  L165   let secondary=if running { 0x3dcdu32 } else { 0x138ca30u32 }
04F0  CD 3D 00 00  LAP label                   Three packed glyph indices spell LAP while the stopwatch runs.  [used at 0x1CFE]
04F4  30 CA 38 01  RESET label                 Five packed glyph indices spell RESET while the stopwatch is stopped.  [used at 0x1D04]

roundtiles/src/main.blood  ·  L167   text(mut tile,fonts,window|16458,label,k,((if zero { 58u32 } else { 108u32 })<<19)|(118u32<<10)|311)
04F8  00 D8 01 00  Secondary action baseline   Packs a baseline of 118 pixels for the LAP or RESET label.  [used at 0x1D26]

roundtiles/src/main.blood  ·  L171   text(mut tile,fonts,window|16458,label,count,(88u32<<19)|(325u32<<10)|233)
04FC  E9 14 C5 02  Lap count layout            Packs center x 233, baseline y 325 and shade 88 for the lap count.  [used at 0x1D5A]

roundtiles/src/main.blood  ·  L173   text(mut tile,fonts,window|44791,label,lap,(158u32<<19)|(356u32<<10)|233)
0500  F7 AE 00 00  Lap time font               Byte offset 44,791 selects the small font for the last lap time.  [used at 0x1D71]
0504  E9 90 F5 04  Lap time layout             Packs center x 233, baseline y 356 and shade 158 for the last lap time.  [used at 0x1D77]

panel/src/panel.blood  ·  L5   priv const SET:u32 = 0x60004008
0508  08 40 00 60  GPIO set register           Writing a one drives the selected output high without changing other outputs.  [used at 0x1E27]

panel/src/panel.blood  ·  L6   priv const CLEAR:u32 = 0x6000400c
050C  0C 40 00 60  GPIO clear register         Writing a one drives the selected output low without changing other outputs.  [used at 0x1E2D]

panel/src/panel.blood  ·  L15   priv const CS:u32 = 0x1000     // GPIO12
0510  00 10 00 00  Display chip select         Selects GPIO12 for display commands. The SPI idle loop also uses 4,096 as its limit.  [used at 0x1E7E, 0x1EA2, 0x212F, 0x219A, 0x22EA]

panel/src/panel.blood  ·  L84   Bus.write32(SET,CS|RESET)
0514  02 10 00 00  Display idle levels         Drives chip select and reset high before enabling the display outputs.  [used at 0x1ED6]

panel/src/panel.blood  ·  L91   Bus.write32(ENABLE,CS|RESET|DATA)
0518  F2 10 00 00  Display output mask         Enables the display's chip select, reset and four data pins.  [used at 0x1F16]

panel/src/panel.blood  ·  L95   Bus.delay_us(200000)
051C  40 0D 03 00  Panel reset delay           Waits 200 milliseconds on each side of the display reset release.  [used at 0x1F38, 0x1F48]

panel/src/panel.blood  ·  L99   Bus.delay_us(120000)
0520  C0 D4 01 00  Panel wake delay            Waits 120 milliseconds after sending the display's sleep exit command.  [used at 0x1F53]

panel/src/panel.blood  ·  L137   priv const CMD:u32 = 0x60024000
0524  00 40 02 60  SPI2 register base          Starting address of the display transfer controller's registers.  [used at 0x205D, 0x2068, 0x2073, 0x207E, 0x2089, 0x2093, 0x209E, 0x20A9, 0x2137, 0x2161, 0x2175, 0x2182, 0x2197, 0x21A2]

panel/src/panel.blood  ·  L149   Bus.write32(CMD+0x08,0x208000)   // CTRL: normal MSB-first, FREAD_QUAD, WP_POL
0528  00 80 20 00  SPI2 control settings       Selects most-significant-bit first and configures the quad and write-protect polarity bits.  [used at 0x2076]

panel/src/panel.blood  ·  L150   Bus.write32(CMD+0x0c,0x1001)     // CLOCK: N=L=1, H=PRE=0, 40 MHz
052C  01 10 00 00  SPI2 clock divider          Divides the 80 MHz source to generate a 40 MHz display clock.  [used at 0x2081]

panel/src/panel.blood  ·  L152   Bus.write32(CMD+0x14,0xb8000000) // USER1: 24-bit address
0530  00 00 00 B8  SPI address length          Sets the display transfer address field to 24 bits.  [used at 0x2096]

panel/src/panel.blood  ·  L153   Bus.write32(CMD+0x18,0x70000032) // USER2: 8-bit command 0x32
0534  32 00 00 70  SPI display command         Packs command 0x32 with an eight-bit command length.  [used at 0x20A1]

panel/src/panel.blood  ·  L154   Bus.write32(CMD+0x04,0x003c0000) // ADDR: left-aligned 0x003c00
0538  00 00 3C 00  SPI display address         Left-aligns the display's 24-bit address 0x003C00 in a 32-bit register.  [used at 0x20AC]

panel/src/panel.blood  ·  L161   Bus.write32(OUT_SEL+4*4,0x400 | 103)
053C  00 44 00 60  SPI pin routing page        Shared register page for connecting the display clock and data pins to SPI2.  [used at 0x20BB, 0x20C7, 0x20D3, 0x20DF, 0x20EB, 0x20FF]

panel/src/panel.blood  ·  L177   if (Bus.read32(CMD) & (UPDATE | USR)) == 0 { return true }
0540  00 00 80 01  SPI busy mask               Tests whether the SPI controller is still updating or transferring data.  [used at 0x213F]

panel/src/panel.blood  ·  L186   Bus.write32(CMD+0x10,if first { 0xc80020c0 } else { 0x080020c0 })
0544  C0 20 00 C8  First SPI burst             Sends the command and address before the first group of quad-lane pixels.  [used at 0x2167]
0548  C0 20 00 08  Following SPI bursts        Continues sending pixels across four data lines without repeating the command or address.  [used at 0x216D]

panel/src/panel.blood  ·  L138   priv const UPDATE:u32 = 0x800000
054C  00 00 80 00  SPI update command          Tells SPI2 to apply the current transfer settings.  [used at 0x2185]

panel/src/panel.blood  ·  L139   priv const USR:u32 = 0x1000000
0550  00 00 00 01  SPI transfer command        Starts the configured SPI2 transfer.  [used at 0x21A5]

panel/src/panel.blood  ·  L140   priv const FIFO:u32 = 0x60024098
0554  98 40 02 60  SPI pixel buffer            Address of the first transfer word. Each word carries two 16-bit pixels.  [used at 0x2212]

battery/src/battery.blood  ·  L58   high && (Bus.read32(INPUT) & (SDA | SCL)) == (SDA | SCL)
0558  00 C0 00 00  Battery bus pins            Selects both the clock and data pins to check that the battery bus has returned high.  [used at 0x248F, 0x2495, 0x258C, 0x25F6, 0x2601]

battery/src/battery.blood  ·  L12   priv const RELEASE:u32 = 0x60004028 // GPIO_ENABLE_W1TC
055C  28 40 00 60  Release battery bus         Disables the selected output drivers so the battery bus lines can rise.  [used at 0x24AA]

battery/src/battery.blood  ·  L11   priv const LOW:u32 = 0x60004024     // GPIO_ENABLE_W1TS
0560  24 40 00 60  Pull battery bus low        Enables the selected low output drivers to pull battery bus lines down.  [used at 0x24B0]

standard/src/main.blood  ·  L45   let d = tx.wrapping_mul(tx).wrapping_add(ty.wrapping_mul(ty)) & 0xffffff
0564  FF FF FF 00  Glyph distance mask         Keeps the low 24 bits of the squared distance used to shade a stroke.  [used at 0x297B]

standard/src/main.blood  ·  L8   priv const CHECK:u32 = 0xc310a52c
0568  2C A5 10 C3  Packed font check           Expected result of the rolling check over all 824 packed font bytes before drawing.  [used at 0x2B16]
```

[Back to the firmware map](../bytes.md)
