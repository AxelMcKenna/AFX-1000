# FLX4 deck

A Raspberry Pi 5 with a touchscreen, running Mixxx and this repository's effects engine for a DDJ-FLX4.

**Status: feasibility only.** There is no deck app yet. The tools below find out whether the design can work on the Pi.

## What is being tested

| ID | Question | Answered by |
| --- | --- | --- |
| U1 | Can the Pi run two decks and the engine at 256 frames without dropouts? | `soak` |
| U2 | Does PipeWire show the FLX4 as four separate output channels? | `setup` and `soak` |
| U3 | Can Mixxx use `afx-1000` as its sound device, main on 1-2 and headphones on 3-4? | `soak` |
| U4 | Does an X11 session report five independent fingers? | `touch` |
| U5 | Is Mixxx usable at 1280x648 with a small-screen skin? | By hand |

## Run it

Use Raspberry Pi OS based on Debian 13, as the normal desktop user. For the touch test, switch the desktop to X11 first: `sudo raspi-config`, then **Advanced Options**, **Wayland**, **X11**, and reboot.

```sh
git clone --filter=blob:none --sparse https://github.com/AxelMcKenna/afx-1000.git
cd afx-1000
git sparse-checkout set src include tests tools assets docs firmware research/audio/experiments deploy
git switch feature/afx-deck
```

1. Plug in the FLX4 and run `deploy/pi/probe.sh setup`. It installs packages, builds the engine, runs the 18 engine tests and the benchmark, and records the system and FLX4 details.
2. Run `deploy/pi/probe.sh soak`. It starts the engine with the Echo scene on, then tells you how to start Mixxx and which channels to pick. Start both decks, turn on key lock, press Enter and play for 30 minutes. Plug headphones in and check that cue is independent of the master.
3. Leave Mixxx running for the whole soak. Starting or closing it can count as a missed cycle.
4. If 256 frames fails, try `deploy/pi/probe.sh soak 30 512`. If that fails too, stop there.
5. With the screen connected, run `deploy/pi/probe.sh touch`. Hold five fingers down and move them separately. A pass is `most_at_once=5`, five different IDs and `still_held=0`.
6. Resize Mixxx to 1280x648 with a small-screen skin and note whether you could play a set on it.

Send back `build/afx-probe.txt`. Every run adds to that one file. It holds system, audio device and process details but no hostname. The repository path in it can include your user name.

`soak` switches the FLX4 to PipeWire's Pro Audio profile and leaves it there. The buffer size and sample rate it forces are released when it ends.

## Reading the soak result

Every line under `Soak result` should say PASS. Three separate checks look for dropouts, because the JACK xrun callback alone is not enough: under PipeWire it stayed at zero while the engine was missing cycles.

- **missed cycles**: the audio clock moved on without the engine
- **late callbacks**: one callback used more than its whole time budget
- **PipeWire errors**: PipeWire's own count for all running nodes, including Mixxx

If something other than `afx-1000` feeds the FLX4, Mixxx is probably set to use the FLX4 directly. The master would then play dry and wet together.
