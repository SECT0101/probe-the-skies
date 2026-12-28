# Probe the Skies – a biplane game for the [WiFi Pineapple Pager](https://hak5.org/products/wifi-pineapple-pager)

<p align="center"><img src="docs/logo.png" width="300" alt="Probe the Skies logo"></p>

[![Buy Me a Coffee](https://img.shields.io/badge/Buy_me_a_coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/sect0101)

<p align="center"><img src="docs/hero.gif" width="720" alt="Probe the Skies in motion: the title, a scout shot down, trucks and the train under fire, the burning airship, and the duel with Evil Twin"></p>

Fly **Tac-Pine**'s biplane, seen from the cockpit. Bring down Evil Twin's scouts and balloons over the front, stop his convoy before the train crosses the bridge, and shoot down his airship before it reaches your airfield. Then meet **Evil Twin** himself in his purple triplane, with **NUTZ** as your rear gunner. An original game with its own missions, art and sounds. It never touches a radio.

> **Version 1.0.0.** Three missions, a duel with Evil Twin and a closing screen. All three missions were played on a real Pager during testing.

**Written in DuckyScript™ + Bash (and Python standard library) for the WiFi Pineapple Pager. A community payload, not supported or guaranteed by Hak5.** The layout follows the official [hak5/wifipineapplepager-payloads](https://github.com/hak5/wifipineapplepager-payloads) library, so the payload folder can be copied straight to the Pager.

## Payloads

| Payload | Category | Description |
|---|---|---|
| [ProbeTheSkies](library/user/games/ProbeTheSkies) | user / games | Cockpit-view biplane game: scouts, balloons, a convoy, an airship, Evil Twin's triplane and landings |

## In action

| | |
|:---:|:---:|
| ![Banking hard after a scout, then two scouts go down in flames](docs/scout.gif)<br>Mission 1: scouts over the front | ![Diving along the road at sunset and destroying three trucks](docs/convoy.gif)<br>Mission 2: dive on the convoy |
| ![The last engine is hit and the airship burns](docs/airship.gif)<br>Mission 3: the airship burns | ![Evil Twin attacks head-on in his purple triplane, is hit, and bails out](docs/evil-twin.gif)<br>Mission 3: the duel with Evil Twin |

Recorded on a PC straight from the game, at the game's own speed and ten pictures a second. The test player from `tools` has the buttons.

## Screenshots

Straight from the game, at twice the Pager's 480x222 screen size.

<p align="center"><img src="docs/title.png" width="98%" alt="Probe the Skies title screen over the hills"></p>
<p align="center"><img src="docs/scout.png" width="49%" alt="Mission 1, The Front: a scout in the gun sight"> <img src="docs/behind-you.png" width="49%" alt="Mission 1: a scout behind you, turn hard"></p>
<p align="center"><img src="docs/balloon.png" width="49%" alt="Mission 1: an observation balloon goes down"> <img src="docs/train.png" width="49%" alt="Mission 2, The Convoy: the supply train in the evening valley"></p>
<p align="center"><img src="docs/ground-fire.png" width="49%" alt="Mission 2: the guns on the ground take aim"> <img src="docs/airship.png" width="49%" alt="Mission 3, The Airship: its gunners fire from below"></p>
<p align="center"><img src="docs/burning.png" width="49%" alt="Mission 3: the airship burns"> <img src="docs/evil-twin.png" width="49%" alt="Mission 3: Evil Twin bails out of his triplane"></p>
<p align="center"><img src="docs/ending.png" width="49%" alt="The closing screen with the total score"></p>

## Quick start

1. Copy the `ProbeTheSkies` folder to `/root/payloads/user/games/` on the Pager.
2. Run **Probe the Skies** from the payload menu.

Controls, tips and how to win each mission: [library/user/games/ProbeTheSkies/README.md](library/user/games/ProbeTheSkies/README.md).

## Play on a PC

On Windows with Python 3, run `python play_pc.py` (or double-click `play_pc.bat`). Arrow keys or WASD fly, Space fires, X pauses, + and - resize.

## Repository layout

```
library/
└── user/
    └── games/
        └── ProbeTheSkies/
            ├── payload.sh          # the payload: checks, screen takeover, launch
            ├── README.md           # full usage
            └── game/
                ├── play_pager.py   # Pager screen, buttons, buzzer and vibration
                ├── game.py         # the menus, the cockpit and the radar
                ├── flight.py       # the rules: flying, the missions, the enemies
                ├── view.py         # the view from the cockpit: sky, ground, planes
                ├── sounds.py       # sound effects and jingles
                └── gfx.py, font.py # drawing in the Pager's screen format
play_pc.py, play_pc.bat     # Windows version
tools/
├── make_pager_zip.py       # builds the ready-to-copy zip
├── test_game.py            # rules checks, and simulated players who fly every mission
├── test_pager.py           # runs the Pager version with stand-in hardware
└── test_launcher.sh        # runs payload.sh with stand-in Pager commands
```

## Legal

WiFi Pineapple and DuckyScript are trademarks of Hak5 LLC. This project is not affiliated with or endorsed by Hak5. The 5x7 bitmap font is from pagerctl by brAinphreAk ([MIT License](library/user/games/ProbeTheSkies/THIRD-PARTY-LICENSES.txt)).

## License

[GPL-3.0](LICENSE)
