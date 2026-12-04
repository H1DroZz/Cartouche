# nxnative's games on players' iPhones and Macs

What the players of [Cartouche](https://github.com/cartouche-app/Cartouche) measured of nxnative's games from 2026-11-10 to 2026-12-03, on their iPhones and on their Macs, summed up for nxnative's developers each Thursday. How, and what is left out: [telemetry/README.md](https://github.com/cartouche-app/Cartouche/blob/main/telemetry/README.md#nxnatives-page).

3997 game sessions on iPhones and iPads from 188 installs, 774.5 hours of play. 1278 of the 3132 sessions that count name their nxnative commit. Every line, and every figure, sums up at least 3 installs, or 3 Macs: a smaller group is left out, and a figure fewer of them gave shows –. The games played on players' Macs, and the builds there, follow the devices.

Set apart: 261 sessions on iPhones whose GPU reads no BC texture (A16 and older), which nxnative refuses, from 14 installs; 69 sessions whose game process ran without Increased Memory Limit, which is Cartouche's doing, from 27 installs; 420 sessions of builds with changes of their own, from 33 installs.

## By game

| Game | nxnative | Installs | Sessions | Hours | Target fps | FPS median | FPS slowest 5% | Frame p99 ms | Stutters a minute | Waiting for shaders | Shader stall ms a minute | Prepare s | Peak MiB | Reached serious heat | Crashed | GPU lost | Failed to boot | Out of memory | Drew no frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `184847c51117` (+51) | 53 | 783 | 127.4 | 30 | 30.0 | 24.2 | 44.0 | 32 | 4% | 1 | 5.8 | 5,983 | 263 of 783 | 31 | 2 | 2 | 24 | 116 |
| Mario Kart World `0400C3F00006E000` | 21 commits | 34 | 210 | 13.7 | 60 | 34.9 | 28.9 | 96.0 | 92 | 24% | 3,146 | 1.2 | 5,428 | 45 of 210 | 4 | 0 | 1 | 25 | 51 |
| Super Mario Bros. Wonder `010015100B514000` | 14 commits | 26 | 109 | 24.8 | 60 | 59.2 | 55.2 | 23.1 | 33 | 36% | 745 | 0.4 | 3,067 | 5 of 109 | 0 | 0 | 0 | 1 | 14 |
| Mario Kart 8 Deluxe `0100152000022000` | 13 commits | 25 | 86 | 26.8 | 60 | 59.8 | 57.2 | 19.9 | 13 | 41% | 576 | 1.5 | 3,002 | 9 of 86 | 0 | 0 | 0 | 2 | 10 |
| Donkey Kong Bananza `040074A01BF12000` | 8 commits | 20 | 108 | 10.1 | 60 | 56.4 | 29.8 | 33.3 | 42 | 9% | 81 | 0.8 | 2,324 | 17 of 108 | 8 | 0 | 0 | 0 | 20 |
| Super Mario Odyssey `0100000000010000` | 12 commits | 16 | 82 | 10.2 | 60 | 59.7 | 56.8 | 19.0 | 14 | 32% | 1,271 | 3.2 | 3,634 | 40 of 82 | 17 | 0 | 0 | 4 | 10 |
| The Legend of Zelda: Breath of the Wild `01007EF00011E000` | 9 commits | 14 | 117 | 25.6 | 30 | 30.9 | 30.0 | 34.3 | 20 | 2% | 264 | 2.1 | 3,402 | 17 of 117 | 11 | 0 | 0 | 0 | 53 |
| Pokémon Legends: Z-A `0100F43008C44000` | 16 commits | 12 | 91 | 42.4 | 30 | 30.0 | 29.3 | 39.8 | 14 | 25% | 268 | 0.8 | 3,099 | 8 of 91 | 9 | 0 | 0 | 0 | 10 |
| The Legend of Zelda: Link's Awakening `01006BB00C6F0000` | 9 commits | 11 | 58 | 11.9 | 60 | 59.0 | 54.4 | 25.6 | 46 | 14% | 213 | 0.2 | 2,162 | 6 of 58 | 15 | 0 | 0 | 0 | 9 |
| FINAL FANTASY RESONANCE `0100606026F12000` | 6 commits | 9 | 70 | 30.5 | 60 | 59.8 | 58.4 | 19.3 | 35 | 3% | 117 | 0.4 | 3,658 | 22 of 70 | 0 | 0 | 0 | 0 | 8 |
| Super Mario Galaxy `010099C022B96000` | 4 commits | 9 | 18 | 11.2 | – | – | – | – | – | – | – | – | – | 0 of 18 | 0 | 0 | 0 | 0 | 16 |
| Kirby and the Forgotten Land `01004D300C5AE000` | 3 commits | 8 | 34 | 3.4 | 60 | 35.0 | 29.4 | 33.5 | 30 | 52% | 1,333 | 0.3 | 3,640 | 5 of 34 | 0 | 0 | 0 | 0 | 7 |
| The Legend of Zelda: Tears of the Kingdom `0100F2C0115B6000` | 6 commits | 8 | 23 | 7.7 | 60 | 30.0 | 29.5 | 36.0 | 30 | 12% | 382 | 2.3 | 3,965 | 5 of 23 | 0 | 0 | 0 | 0 | 1 |
| Fire Emblem Fortune's Weave `04007EF01F8AE000` | 2 commits | 7 | 149 | 61.3 | 60 | 59.9 | 52.9 | 23.6 | 122 | 1% | 344 | 3.0 | 3,389 | 71 of 149 | 1 | 0 | 0 | 0 | 4 |
| Pokemon Pokopia `0400A3A01EE4C000` | 14 commits | 7 | 92 | 20.5 | 60 | 59.0 | 49.6 | 29.9 | 38 | 0% | 139 | 0.7 | 1,487 | 36 of 92 | 6 | 0 | 0 | 0 | 14 |
| The Legend of Zelda: Echoes of Wisdom `01008CF01BAAC000` | 6 commits | 7 | 32 | 11.8 | 60 | 59.9 | 54.5 | 19.0 | 22 | 12% | 991 | 1.0 | 1,474 | 3 of 32 | 0 | 0 | 0 | 0 | 2 |
| Super Mario 3D World + Bowser's Fury `010028600EBDA000` | 2 commits | 7 | 15 | 0.7 | 60 | 59.6 | 57.8 | 23.3 | 34 | 74% | 4,736 | 0.7 | 1,780 | 1 of 15 | 0 | 0 | 0 | 0 | 5 |
| Luigi's Mansion 3 `0100DCA0064A6000` | 4 commits | 6 | 40 | 2.1 | 60 | 58.5 | 49.1 | 37.4 | 32 | 7% | 1,131 | 0.3 | 2,988 | 6 of 40 | 3 | 0 | 0 | 3 | 5 |
| Mario vs. Donkey Kong `0100B99019412000` | 1 commit | 6 | 23 | 0.3 | 60 | 60.0 | 59.1 | 19.3 | 13 | 22% | 259 | 0.7 | 1,005 | 0 of 23 | 0 | 0 | 0 | 0 | 8 |
| ANIMAL WELL `010020D01AD24000` | 4 commits | 6 | 7 | 0.2 | 60 | 60.0 | 60.0 | 18.9 | 1 | 12% | 2 | 0.4 | 846 | 0 of 7 | 0 | 0 | 0 | 0 | 1 |
| Mario Tennis Fever `0400D4201C6EA000` | 4 commits | 5 | 19 | 1.8 | 60 | 59.8 | 56.0 | 22.5 | 29 | 9% | 260 | 0.6 | 3,394 | 4 of 19 | 1 | 0 | 0 | 0 | 5 |
| Captain Toad: Treasure Tracker `01009BF0072D4000` | 1 commit | 5 | 14 | 0.9 | 60 | 60.0 | 59.8 | 18.5 | 10 | 22% | 161 | 0.6 | 1,155 | 1 of 14 | 0 | 0 | 0 | 0 | 1 |
| Animal Crossing: New Horizons `01006F8002326000` | 2 commits | 5 | 9 | 2.0 | 30 | 30.0 | 29.4 | 35.0 | 31 | 7% | 31 | 0.4 | 1,812 | 0 of 9 | 1 | 0 | 0 | 0 | 0 |
| EA SPORTS FC 27 `0100C49025D3E000` | 2 commits | 4 | 83 | 16.6 | 60 | 30.0 | 29.9 | 37.4 | 43 | 1% | 934 | 0.1 | 3,792 | 38 of 83 | 0 | 0 | 0 | 0 | 6 |
| Balatro `0100CD801CE5E000` | 1 commit | 4 | 25 | 3.5 | – | – | – | – | – | – | – | – | – | 0 of 25 | 0 | 0 | 0 | 0 | no summary line |
| Star Fox `0400E88025B1A000` | 2 commits | 4 | 23 | 2.8 | 60 | 57.5 | 34.6 | 22.5 | 28 | 3% | 253 | – | 3,133 | 10 of 23 | 0 | 0 | 0 | 0 | 5 |
| Hades `0100535012974000` | 4 commits | 4 | 15 | 3.2 | – | – | – | – | – | – | – | – | – | 3 of 15 | 0 | 0 | 0 | 0 | 14 |
| Pokémon Scarlet `0100A3D008C5C000` | 1 commit | 4 | 15 | 1.1 | 30 | 29.9 | – | 56.8 | 26 | 14% | 532 | 0.3 | 2,541 | 0 of 15 | 0 | 0 | 0 | 0 | 1 |
| Splatoon Raiders `0400380020056000` | 2 commits | 4 | 15 | 0.5 | 60 | 36.4 | 30.4 | 70.0 | 53 | 8% | 0 | 1.1 | – | 4 of 15 | 0 | 0 | 0 | 1 | 2 |
| Castlevania: Belmont's Curse `0100BA4026E94000` | 1 commit | 4 | 7 | 1.3 | 60 | 59.4 | 52.5 | 21.0 | 27 | 27% | 105 | 1.5 | 2,155 | 0 of 7 | 0 | 0 | 0 | 0 | 0 |
| Hollow Knight `0100633007D48000` | 2 commits | 4 | 6 | 0.3 | 60 | 60.0 | 57.2 | 17.4 | 9 | 17% | 1 | – | – | 0 of 6 | 0 | 0 | 0 | 0 | 2 |
| Super Smash Bros. Ultimate `01006A800016E000` | 1 commit | 3 | 53 | 8.9 | 60 | 60.0 | 58.5 | 21.4 | 24 | 22% | 486 | 1.2 | 2,874 | 0 of 53 | 0 | 0 | 0 | 0 | 5 |
| DRAGON BALL FighterZ `0100A250097F0000` | not said | 3 | 20 | 1.2 | 60 | 59.5 | 55.2 | 18.7 | 17 | 22% | 131 | 0.1 | 3,402 | 0 of 20 | 0 | 0 | 0 | 0 | 0 |
| Paper Mario: The Thousand-Year Door `0100ECD018EBE000` | not said | 3 | 17 | 0.8 | 60 | 60.0 | 51.8 | 18.6 | 10 | 10% | 109 | 0.9 | 2,982 | 7 of 17 | 0 | 0 | 0 | 0 | 2 |
| Minecraft Dungeons II `0100A7C01B792000` | 1 commit | 3 | 12 | 0.0 | – | – | – | – | – | – | – | – | – | 0 of 12 | 12 | – | 0 | 0 | 0 |
| Pokémon Sword `0100ABF008968000` | 2 commits | 3 | 10 | 2.6 | 30 | 29.9 | 29.9 | 36.2 | – | 2% | – | 4.3 | 1,485 | 1 of 10 | 0 | 0 | 0 | 0 | 1 |
| Hollow Knight: Silksong `010013C00E930000` | not said | 3 | 8 | 0.5 | 60 | 59.6 | – | 17.6 | 8 | 5% | 36 | 0.0 | 1,804 | 1 of 8 | 0 | 0 | 0 | 0 | 3 |
| Kirby Star Allies `01007E3006DDA000` | 2 commits | 3 | 8 | 1.2 | 60 | 34.9 | 34.9 | 33.6 | 61 | 27% | 913 | – | 4,267 | 4 of 8 | 0 | 0 | 0 | 0 | 0 |
| The Legend of Zelda: Skyward Sword HD `01002DA013484000` | 1 commit | 3 | 7 | 0.9 | 60 | 60.0 | 59.4 | 17.6 | 16 | 40% | 451 | – | 1,494 | 0 of 7 | 0 | 0 | 0 | 0 | 1 |
| DRAGON QUEST XI S: Echoes of an Elusive Age – Definitive Edition `01006C300E9F0000` | 1 commit | 3 | 7 | 0.4 | 60 | 60.0 | 59.4 | 26.0 | – | 37% | – | – | 2,569 | 1 of 7 | 0 | 0 | 0 | 0 | 0 |
| Fast Fusion `040041E0212AE000` | 3 commits | 3 | 7 | 3.1 | 60 | 59.8 | 53.9 | 19.5 | 21 | 5% | 37 | 2.1 | 4,864 | 1 of 7 | 0 | 0 | 0 | 0 | 0 |
| Hyrule Warriors: Age of Calamity `01002B00111A2000` | 1 commit | 3 | 5 | 0.6 | 60 | 51.1 | 30.0 | 32.6 | 79 | 10% | 3,990 | – | 4,065 | 1 of 5 | 0 | 0 | 0 | 0 | 0 |
| Cuphead `0100A5C00D162000` | not said | 3 | 5 | 0.5 | 60 | 60.0 | – | 23.0 | 4 | 3% | 4 | 0.1 | 2,824 | 0 of 5 | 0 | 0 | 0 | 0 | 0 |
| Pokémon Legends: Arceus `01001F5010DFA000` | 2 commits | 3 | 4 | 0.9 | 30 | 29.9 | 29.0 | 38.8 | 21 | 22% | 716 | – | 994 | 0 of 4 | 0 | 0 | 0 | 0 | 1 |
| OCTOPATH TRAVELER 0 `01005270232F2000` | 2 commits | 3 | 4 | 0.1 | 60 | 59.8 | 57.9 | 20.8 | 35 | 27% | 738 | – | 2,096 | 0 of 4 | 0 | 0 | 0 | 0 | 0 |
| Super Mario Party Jamboree `0100965017338000` | not said | 3 | 3 | 0.4 | 60 | 60.0 | – | 18.1 | 14 | 10% | 366 | 9.2 | 3,172 | 0 of 3 | 0 | 0 | 0 | 0 | 0 |

## By game and model

| Game | Model | nxnative | Installs | Sessions | Hours | Target fps | FPS median | FPS slowest 5% | Frame p99 ms | Stutters a minute | Waiting for shaders | Shader stall ms a minute | Prepare s | Peak MiB | Reached serious heat | Crashed | GPU lost | Failed to boot | Out of memory | Drew no frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `iPhone19,4` | `8d62601f375f` (+31) | 17 | 215 | 48.8 | 60 | 30.0 | 23.7 | 38.6 | 31 | 2% | 5 | 4.7 | 5,950 | 113 of 215 | 1 | 0 | 0 | 13 | 26 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `iPhone18,2` | 10 commits | 15 | 299 | 28.7 | 30 | 27.6 | 22.9 | 54.9 | 34 | 5% | 3 | 46.4 | 5,914 | 79 of 299 | 23 | 0 | 1 | 7 | 46 |
| Mario Kart World `0400C3F00006E000` | `iPhone19,4` | 10 commits | 12 | 78 | 3.5 | 60 | 32.6 | 27.4 | 88.1 | 99 | 30% | 6,098 | 0.5 | 5,540 | 11 of 78 | 4 | 0 | 0 | 25 | 11 |
| Donkey Kong Bananza `040074A01BF12000` | `iPhone19,4` | 5 commits | 8 | 49 | 2.0 | 60 | 56.5 | 32.6 | 27.6 | 45 | 6% | 19 | 0.8 | 2,355 | 10 of 49 | 5 | 0 | 0 | 0 | 2 |
| Mario Kart World `0400C3F00006E000` | `iPhone18,2` | 5 commits | 8 | 18 | 2.6 | 60 | 33.5 | 27.9 | 104.8 | 116 | 25% | 5,315 | 3.1 | 4,977 | 5 of 18 | 0 | 0 | 1 | 0 | 4 |
| Pokémon Legends: Z-A `0100F43008C44000` | `iPhone19,4` | 13 commits | 7 | 81 | 40.9 | 30 | 30.0 | 29.6 | 35.5 | 10 | 27% | 268 | 0.8 | 3,624 | 8 of 81 | 9 | 0 | 0 | 0 | 9 |
| The Legend of Zelda: Breath of the Wild `01007EF00011E000` | `iPhone19,4` | 5 commits | 6 | 35 | 1.7 | 60 | 30.0 | 30.0 | 34.8 | 14 | 23% | 492 | 2.5 | 3,020 | 1 of 35 | 0 | 0 | 0 | 0 | 29 |
| Super Mario Bros. Wonder `010015100B514000` | `iPhone19,4` | 5 commits | 6 | 29 | 2.9 | 60 | 59.7 | 55.7 | 21.3 | 26 | 41% | 1,066 | 0.4 | 3,344 | 3 of 29 | 0 | 0 | 0 | 0 | 3 |
| Mario Kart 8 Deluxe `0100152000022000` | `iPhone19,4` | 3 commits | 6 | 20 | 2.4 | 60 | 59.9 | 55.7 | 19.6 | 15 | 42% | 578 | 1.8 | 2,979 | 2 of 20 | 0 | 0 | 0 | 0 | 2 |
| The Legend of Zelda: Tears of the Kingdom `0100F2C0115B6000` | `iPhone19,4` | 4 commits | 6 | 17 | 6.5 | 60 | 30.0 | 29.5 | 36.0 | 27 | 12% | 382 | 2.3 | 3,498 | 5 of 17 | 0 | 0 | 0 | 0 | 0 |
| FINAL FANTASY RESONANCE `0100606026F12000` | `iPhone19,4` | 5 commits | 5 | 59 | 25.8 | 60 | 59.8 | 58.5 | 19.3 | 35 | 3% | 49 | 0.3 | 4,583 | 14 of 59 | 0 | 0 | 0 | 0 | 7 |
| The Legend of Zelda: Link's Awakening `01006BB00C6F0000` | `iPhone19,4` | 5 commits | 5 | 20 | 10.6 | 60 | 60.0 | 55.2 | 19.2 | 22 | 16% | 213 | 0.3 | 2,234 | 0 of 20 | 0 | 0 | 0 | 0 | 4 |
| Fire Emblem Fortune's Weave `04007EF01F8AE000` | `iPhone19,4` | 2 commits | 5 | 14 | 11.3 | 60 | 59.7 | 52.7 | 23.7 | 122 | 2% | 599 | 3.0 | 3,389 | 6 of 14 | 0 | 0 | 0 | 0 | 0 |
| Pokemon Pokopia `0400A3A01EE4C000` | `iPhone19,4` | 13 commits | 4 | 71 | 16.4 | 60 | 59.2 | 47.9 | 28.8 | 162 | 0% | 32 | 0.5 | 1,702 | 30 of 71 | 6 | 0 | 0 | 0 | 11 |
| Mario Kart World `0400C3F00006E000` | `iPhone18,1` | not said | 4 | 41 | 1.5 | 30 | 30.0 | 25.6 | 199.7 | 118 | 21% | 12,834 | 0.4 | 5,048 | 9 of 41 | 0 | 0 | 0 | 0 | 21 |
| Donkey Kong Bananza `040074A01BF12000` | `iPhone18,2` | not said | 4 | 21 | 4.7 | 60 | 36.1 | 19.8 | 34.1 | 45 | 8% | 370 | 0.7 | 2,601 | 4 of 21 | 3 | 0 | 0 | 0 | 3 |
| The Legend of Zelda: Echoes of Wisdom `01008CF01BAAC000` | `iPhone19,4` | 4 commits | 4 | 5 | 0.5 | 60 | 59.8 | 52.9 | 19.0 | 21 | 62% | 991 | 1.0 | 1,446 | 0 of 5 | 0 | 0 | 0 | 0 | 0 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `iPhone19,2` | 5 commits | 3 | 130 | 26.8 | 60 | 30.0 | 26.6 | 36.9 | 28 | 4% | 9 | 3.0 | 7,260 | 35 of 130 | 0 | 0 | 1 | 3 | 18 |
| Super Mario Bros. Wonder `010015100B514000` | `iPhone18,1` | not said | 3 | 22 | 0.1 | 60 | 60.0 | 60.0 | 23.1 | – | 58% | – | – | 1,242 | 1 of 22 | 0 | 0 | 0 | 0 | 5 |
| Mario Kart 8 Deluxe `0100152000022000` | `iPhone18,1` | 1 commit | 3 | 16 | 8.0 | 60 | 60.0 | – | 21.1 | 12 | 53% | 585 | 0.3 | 3,651 | 2 of 16 | 0 | 0 | 0 | 0 | 0 |
| Mario Kart 8 Deluxe `0100152000022000` | `iPhone19,2` | 1 commit | 3 | 16 | 0.5 | 60 | 60.0 | 59.8 | 18.7 | 18 | 57% | 787 | 0.3 | 3,002 | 0 of 16 | 0 | 0 | 0 | 0 | 5 |
| Mario vs. Donkey Kong `0100B99019412000` | `iPhone18,1` | not said | 3 | 16 | 0.2 | 60 | 60.0 | – | 19.2 | – | 25% | – | 0.1 | 1,013 | 0 of 16 | 0 | 0 | 0 | 0 | 7 |
| Mario Kart 8 Deluxe `0100152000022000` | `iPhone17,2` | 2 commits | 3 | 12 | 1.1 | 60 | 58.7 | 44.3 | 21.3 | 20 | 21% | 276 | 0.5 | 5,769 | 4 of 12 | 0 | 0 | 0 | 2 | 0 |
| Kirby and the Forgotten Land `01004D300C5AE000` | `iPhone18,1` | 1 commit | 3 | 10 | 0.8 | 60 | 45.0 | 29.9 | 33.6 | 45 | 45% | 2,860 | – | 3,394 | 1 of 10 | 0 | 0 | 0 | 0 | 0 |
| FINAL FANTASY RESONANCE `0100606026F12000` | `iPhone18,2` | 2 commits | 3 | 10 | 4.6 | 60 | 59.8 | 57.1 | 18.6 | – | 3% | – | – | 3,446 | 8 of 10 | 0 | 0 | 0 | 0 | 1 |
| Mario Tennis Fever `0400D4201C6EA000` | `iPhone19,4` | 2 commits | 3 | 10 | 0.9 | 60 | – | – | – | – | – | – | 0.2 | – | 2 of 10 | 0 | 0 | 0 | 0 | 5 |
| Donkey Kong Bananza `040074A01BF12000` | `iPhone19,3` | 1 commit | 3 | 9 | 2.0 | 60 | 59.9 | 31.1 | 19.4 | 21 | 17% | 107 | 0.9 | 2,161 | 1 of 9 | 0 | 0 | 0 | 0 | 2 |
| Super Mario Odyssey `0100000000010000` | `iPad15,7` | not said | 3 | 8 | 0.2 | 60 | 59.5 | 57.0 | 20.1 | – | 67% | – | – | 2,889 | 0 of 8 | 0 | 0 | 0 | 1 | 2 |
| Super Mario Bros. Wonder `010015100B514000` | `iPhone18,3` | 3 commits | 3 | 7 | 0.8 | 60 | 59.6 | 55.2 | 19.7 | 9 | 16% | 0 | 50.5 | – | 1 of 7 | 0 | 0 | 0 | 0 | 0 |
| The Legend of Zelda: Link's Awakening `01006BB00C6F0000` | `iPhone17,2` | 3 commits | 3 | 7 | 0.5 | 60 | 50.8 | 30.3 | 33.6 | 84 | 7% | 31 | 0.2 | 2,072 | 3 of 7 | 0 | 0 | 0 | 0 | 1 |
| Super Mario Odyssey `0100000000010000` | `iPhone18,3` | 3 commits | 3 | 6 | 0.8 | 60 | 59.7 | 57.0 | 18.6 | 8 | 52% | 0 | – | – | 2 of 6 | 0 | 0 | 0 | 0 | 2 |
| Super Mario Bros. Wonder `010015100B514000` | `iPhone18,2` | 3 commits | 3 | 6 | 0.3 | 60 | 59.0 | 59.2 | 32.9 | – | 62% | – | – | 3,426 | 0 of 6 | 0 | 0 | 0 | 0 | 0 |
| Super Mario Galaxy `010099C022B96000` | `iPhone18,3` | 3 commits | 3 | 6 | 2.0 | – | – | – | – | – | – | – | – | – | 0 of 6 | 0 | 0 | 0 | 0 | 4 |
| Super Mario Odyssey `0100000000010000` | `iPhone19,4` | 1 commit | 3 | 5 | 1.7 | 60 | 59.0 | – | 17.7 | – | 65% | – | – | 2,834 | 0 of 5 | 0 | 0 | 0 | 0 | 0 |
| Mario Kart 8 Deluxe `0100152000022000` | `iPhone18,3` | 3 commits | 3 | 5 | 0.3 | 60 | 60.0 | 57.8 | 19.4 | 8 | 32% | 133 | 34.6 | – | 1 of 5 | 0 | 0 | 0 | 0 | 0 |
| OCTOPATH TRAVELER 0 `01005270232F2000` | `iPhone19,4` | 2 commits | 3 | 4 | 0.1 | 60 | 59.8 | 57.9 | 20.8 | 35 | 27% | 738 | – | 2,096 | 0 of 4 | 0 | 0 | 0 | 0 | 0 |
| ANIMAL WELL `010020D01AD24000` | `iPhone18,3` | 3 commits | 3 | 3 | 0.1 | 60 | 60.0 | 60.0 | 18.6 | – | 0% | – | 0.3 | – | 0 of 3 | 0 | 0 | 0 | 0 | 0 |

## By game and nxnative commit

| Game | nxnative | Shader chain | Installs | Sessions | Hours | Target fps | FPS median | FPS slowest 5% | Frame p99 ms | Stutters a minute | Waiting for shaders | Shader stall ms a minute | Prepare s | Peak MiB | Reached serious heat | Crashed | GPU lost | Failed to boot | Out of memory | Drew no frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `184847c51117` | not said | 4 | 8 | 1.9 | 60 | 28.6 | 24.1 | 45.2 | 54 | 5% | 44 | 4.4 | – | 0 of 8 | 0 | 0 | 0 | 0 | 3 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `e7dc2d9afdba` | not said | 3 | 23 | 2.3 | 60 | 30.0 | 26.6 | 40.9 | 35 | 6% | 0 | 4.1 | 4,485 | 9 of 23 | 0 | 0 | 0 | 0 | 8 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `8d62601f375f` | not said | 3 | 14 | 5.7 | 30 | 28.4 | 21.1 | 51.6 | 48 | 1% | 58 | 134.5 | 5,955 | 11 of 14 | 0 | 0 | 0 | 1 | 1 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `bee218d97844` | not said | 3 | 14 | 2.6 | 30 | – | – | – | – | – | – | 370.3 | – | 8 of 14 | 0 | – | 0 | 4 | 1 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | `d2fd78b402f9` | 1 chain | 3 | 8 | 2.0 | 60 | 43.5 | 28.5 | 55.7 | 69 | 1% | 1 | 3.5 | 6,902 | 3 of 8 | 2 | 2 | 0 | 0 | 0 |

## Crashes

| Game | Signal or exit | Cause | Installs | Sessions | Models | nxnative | Minutes in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Minecraft Dungeons II `0100A7C01B792000` | SIGABRT | – | 3 | 12 | 3 models | 1 commit | 0.0 |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | SIGABRT | – | 3 | 5 | 3 models | 1 commit | 0.4 |

## Devices

The installs that started Cartouche, as each last did: 497 installs.

- Models: `iPhone19,4` 103, `iPhone18,2` 58, `iPhone18,1` 36, `iPhone18,3` 25, `iPhone17,2` 24, `iPhone19,2` 20, `iPhone19,3` 18, `iPhone16,2` 17, `iPad16,5` 14, `iPhone15,4` 13, `iPad16,3` 12, `iPhone16,1` 11, `iPhone18,4` 11, `iPhone17,3` 10, `iPad17,1` 9, `iPhone19,7` 9, `iPad13,8` 8, `iPhone12,1` 8, `iPhone15,3` 8, `iPhone15,2` 7, `iPhone14,5` 6, `iPhone17,1` 6, `iPad13,16` 5, `iPad14,3` 5, `iPhone14,3` 5, `iPhone14,7` 5, `iPad15,7` 4, `iPad13,11` 3, `iPad15,3` 3, `iPad16,6` 3, `iPhone13,2` 3; 28 installs on 22 other models.
- iOS: 26.1 4, 26.5 10, 26.6 12, 26.7 6, 27.0 97, 27.1 4, 27.2 275, 27.3 86.
- The memory limit iOS sets for Cartouche: 8,192 MiB on 185, 6,144 MiB on 165, 4,096 MiB on 44, 6,656 MiB on 26, 3,376 MiB without Increased Memory Limit on 26, 2,348 MiB on 16, 12,288 MiB on 9, 16,384 MiB on 8, 5,120 MiB without Increased Memory Limit on 7, 3,072 MiB without Increased Memory Limit on 5, 2,098 MiB without Increased Memory Limit on 4.
- iPhones whose GPU reads no BC texture (A16 and older): 65 installs.

## Played on players' Macs

Cartouche Builder builds each game's app for the Mac too, from the same commit, and follows each game played on the Mac, started from its Play button or from the Finder: how each play ended, as nxnative's launcher says it in its log. A Mac counts as an install does.

173 plays of 23 games on 32 Macs, 32.1 hours.

| Game | Macs | Plays | Hours | Median minutes | Quit | GPU revoked | Crashed | Stopped | Unknown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | 13 | 66 | 22.5 | 4.5 | 52 | 3 | 0 | 0 | 11 |
| Mario Kart 8 Deluxe `0100152000022000` | 4 | 25 | 1.3 | 1.8 | 10 | 0 | 0 | 0 | 15 |
| Mario Kart World `0400C3F00006E000` | 3 | 6 | 0.4 | 8.9 | 2 | 0 | 0 | 0 | 4 |

## Measured on players' Macs

What Cartouche's console on the Mac read of each game played there, in the log nxnative's app for the Mac writes, as Cartouche reads an iPhone's: each Mac counts once, as an install does.

| Game | nxnative | Macs | Sessions | Hours | Target fps | FPS median | FPS slowest 5% | Frame p99 ms | Stutters a minute | Waiting for shaders | Shader stall ms a minute | Prepare s | Peak MiB | Crashed | GPU lost | Failed to boot | Out of memory | Drew no frame |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| The Legend of Zelda: Ocarina of Time `0400486024DEC000` | 10 commits | 8 | 37 | 18.0 | 60 | 59.9 | 48.5 | 19.5 | 27 | 2% | 3 | 10.5 | 15,376 | 1 | 1 | 0 | 0 | 1 |
| Mario Kart 8 Deluxe `0100152000022000` | 3 commits | 3 | 10 | 0.6 | 60 | 60.0 | 59.1 | 17.8 | – | 0% | – | 0.7 | – | 0 | 0 | 0 | 0 | 1 |

## IPAs built on players' Macs, by nxnative commit

Cartouche Builder builds players' games with nxnative's build script, on their Macs. A game of a Mac counts once for a commit, as its last try with it ended, however often its player tried it again. Regressions are the games that fail with the commit and had built on their Mac before, and on how many Macs: a commit that broke a build makes them on several.

In all, from 299 nxnative commits: 996 IPAs of 127 games built on 79 Macs, in a median of 19 minutes; 302 failed on 51 Macs.

The steps 3 Macs or more failed at: shader split, 72 on 19 Macs; iOS shaders, 24 on 13 Macs; app build, 23 on 13 Macs; IPA pack, 11 on 5 Macs; check v0 files, 7 on 6 Macs; extract v0, 5 on 4 Macs; survey: code modules, 4 on 3 Macs; a step not said, 70 on 22 Macs; other steps, 86.

| nxnative | Macs | Built | Failed | Regressions | Where they failed |
| --- | --- | --- | --- | --- | --- |
| `0c078130f6db` | 8 | 15 | 5 | 0 | other steps 5 |
| `bee218d97844` | 8 | 14 | 4 | 0 | other steps 4 |
| `23790f8dcc3a` | 7 | 12 | 0 | 0 | – |
| `24e007bed7c2` | 7 | 9 | 1 | 0 | other steps 1 |
| `8d62601f375f` | 7 | 7 | 6 | 4 on fewer than 3 Macs | shader split 6 |
| `b06f4e0e4ac2` | 7 | 10 | 2 | 0 | other steps 2 |
| `0b5fd6020093` | 6 | 5 | 3 | 1 on fewer than 3 Macs | other steps 3 |
| `184847c51117` | 6 | 12 | 0 | 0 | – |
| `786715256f37` | 6 | 0 | 7 | 0 | app build 7 |
| `a67c884ff5f8` | 6 | 6 | 4 | 3 on 3 Macs | other steps 4 |
| `d14217007e76` | 6 | 8 | 2 | 0 | other steps 2 |
| `2caac44f409f` | 5 | 31 | 2 | 1 on fewer than 3 Macs | other steps 2 |
| `33c734f61963` | 5 | 5 | 2 | 0 | other steps 2 |
| `6feb1d3f0e28` | 5 | 25 | 14 | 8 on fewer than 3 Macs | other steps 14 |
| `8d44bd6ac34a` | 5 | 4 | 19 | 4 on 4 Macs | shader split 6, other steps 13 |
| `b9191435240c` | 5 | 11 | 1 | 1 on fewer than 3 Macs | other steps 1 |
| `e237dca70272` | 5 | 29 | 4 | 3 on fewer than 3 Macs | other steps 4 |
| `eed6ffc95a0f` | 5 | 3 | 3 | 3 on fewer than 3 Macs | other steps 3 |
| `0293739df4d9` | 4 | 8 | 0 | 0 | – |
| `130ef2936771` | 4 | 3 | 3 | 2 on fewer than 3 Macs | other steps 3 |
| `2dacca8d0031` | 4 | 26 | 5 | 0 | other steps 5 |
| `2f959ede5f1e` | 4 | 8 | 1 | 0 | other steps 1 |
| `547c5db647a2` | 4 | 12 | 3 | 0 | other steps 3 |
| `55d32282b6b2` | 4 | 18 | 1 | 0 | other steps 1 |
| `7ebb76eda8ec` | 4 | 3 | 3 | 3 on 3 Macs | shader split 3 |
| `806fabe19829` | 4 | 9 | 0 | 0 | – |
| `ccd834e06a39` | 4 | 0 | 7 | 1 on fewer than 3 Macs | app build 6, other steps 1 |
| `e4b0d9b75d39` | 4 | 11 | 4 | 0 | other steps 4 |
| `e693bb8993ba` | 4 | 38 | 1 | 1 on fewer than 3 Macs | other steps 1 |
| `e7dc2d9afdba` | 4 | 4 | 0 | 0 | – |
| `002724b8e6ae` | 3 | 5 | 0 | 0 | – |
| `087faba98da2` | 3 | 4 | 3 | 0 | other steps 3 |
| `0efbf272022b` | 3 | 16 | 2 | 2 on fewer than 3 Macs | other steps 2 |
| `2e6edda4d334` | 3 | 3 | 2 | 0 | other steps 2 |
| `3084f7a205bc` | 3 | 4 | 2 | 0 | other steps 2 |
| `385079757d3a` | 3 | 8 | 2 | 1 on fewer than 3 Macs | other steps 2 |
| `3984f5aa3171` | 3 | 4 | 4 | 2 on fewer than 3 Macs | other steps 4 |
| `442acc3773cc` | 3 | 13 | 1 | 0 | other steps 1 |
| `4cda80ea694a` | 3 | 1 | 5 | 3 on fewer than 3 Macs | other steps 5 |
| `56d340099b65` | 3 | 8 | 1 | 0 | other steps 1 |
| `5dfc86ae80c5` | 3 | 5 | 0 | 0 | – |
| `5f6f162257f5` | 3 | 0 | 3 | 1 on fewer than 3 Macs | other steps 3 |
| `8d44aaf8f3a5` | 3 | 1 | 4 | 0 | other steps 4 |
| `ab8ba46ffbd9` | 3 | 6 | 0 | 0 | – |
| `b989137a51d0` | 3 | 4 | 2 | 1 on fewer than 3 Macs | other steps 2 |
| `cb126758411b` | 3 | 5 | 1 | 0 | other steps 1 |
| `d2fd78b402f9` | 3 | 10 | 3 | 0 | other steps 3 |
| `d6585a2de864` | 3 | 1 | 2 | 1 on fewer than 3 Macs | other steps 2 |
| `f36fa59becd8` | 3 | 2 | 2 | 1 on fewer than 3 Macs | other steps 2 |

## Mac apps built on players' Macs, by nxnative commit

Cartouche Builder also builds each game's app for the Mac it builds on, from the same commit and files, after its IPA or alone. A game of a Mac counts once for a commit, as its last try with it ended, however often its player tried it again. Regressions are the games that fail with the commit and had built on their Mac before, and on how many Macs: a commit that broke a build makes them on several.

In all, from 124 nxnative commits: 432 Mac apps of 92 games built on 38 Macs, in a median of 23 minutes; 13 failed on 8 Macs.

The steps 3 Macs or more failed at: shader split, 5 on 3 Macs; other steps, 8.

| nxnative | Macs | Built | Failed | Regressions | Where they failed |
| --- | --- | --- | --- | --- | --- |
| `24e007bed7c2` | 5 | 11 | 0 | 0 | – |
| `184847c51117` | 3 | 8 | 0 | 0 | – |
| `6feb1d3f0e28` | 3 | 18 | 0 | 0 | – |
| `73150dd93e3d` | 3 | 7 | 0 | 0 | – |
| `b9191435240c` | 3 | 11 | 0 | 0 | – |
| `d2fd78b402f9` | 3 | 19 | 1 | 0 | other steps 1 |
| `e237dca70272` | 3 | 26 | 0 | 0 | – |
| `e4b0d9b75d39` | 3 | 4 | 0 | 0 | – |
| `e693bb8993ba` | 3 | 30 | 0 | 0 | – |

## How it is summed up

- An install is one copy of Cartouche on one iPhone or iPad, under a random number it changes every 13 months or when its player erases what it sent: a player who installs Cartouche again is a new install. A Mac is one copy of Cartouche Builder. Neither number is ever written here.
- Each figure is the median of each install's own median, so that each install counts once however much it played; the peak is each install's highest, of its sessions that drew a frame. Stutters waiting for shaders are a share of all the stutters of the line.
- FPS slowest 5% is the rate of the slowest 5% of a session's time: the frame rate of each `[nvn] power` line, over its 300 frames, weighted by how long they lasted. nxnative times them by the clock, so a stretch that held a pause, the game left behind Cartouche's console or Cartouche in the background counts at the rate that pause brought it to: it counts only from the sessions Cartouche read with its reading 2 of the log or a later one, which leaves such a stretch out, and shows – before. Stutters and the shader stall are per minute of the whole session.
- The figures come from the lines nxnative writes in `log.txt`, which Cartouche reads after each session ([CartoucheGameLog.swift](https://github.com/cartouche-app/Cartouche/blob/main/launcher/Sources/CartoucheGameLog.swift)): the `[nvn]` timing, on-screen and power lines, `[longframe]`, `pipeline prepare`, the memory and thermal lines, `CRASH sig=`, `GPU access revoked` and `[RED] boot:`; for a game drawn with Vulkan, which writes no `[nvn]` line, its `[vk] frame` lines that drew, from Cartouche's reading 5 of the log on, which tell how far it drew and time nothing: its frame figures and stutters show –. A session's commit is the first 12 digits of `DMCommit` in the game's `Info.plist`; Cartouche 0.11.2 and before did not send it. Its shader chain is the first 12 digits of `DMChain` beside it; Cartouche 0.16.1 and before did not send it. Target fps is the rate most of the line's sessions asked for.
- Reached serious heat: the sessions iOS put in its serious thermal state. Drew no frame: the session ended before nxnative's first summary line, or `[vk] frame` line that drew, whatever its end. A line none of whose sessions wrote one, though they lasted 30 minutes or more in all, says no summary line instead: the game may run while Cartouche reads none of these lines for it, as a game drawn with Vulkan before its reading 5, as much as stay on a black screen, and its frame figures show –.
- GPU lost: the crashes nxnative ended once the system took the GPU away from the game for the GPU errors it caused (`[RED] GPU access revoked`), as the crashes' cause says too. Cartouche tells them from its reading 4 of the log on: before it, such a session is a crash like any other abort, and a line with no session read so shows –. On a Mac, nxnative quits the game itself, and its crash has no signal.
- How a session ended, from the Cartouche after 0.18.0 on, for a game built from nxnative's commit 40cb5847 or a later one: as nxnative wrote it in its session events (`DM_EVENTS`), which Cartouche names for each game it starts, on an iPhone and on a Mac; the exit code of a stop nxnative made itself, such as 42, svcBreak, or 86, its memory watchdog, is a crash's in place of a signal. Otherwise, as the log says.
- A session counts once, as last sent; a copy of another region counts for its game.
- nxnative, Shader chain, Models: the commit, the shader chain or the model most installs of the line ran, when at least 3 did, and how many others; else only how many, or not said when none sent it. A Mac counts as an install does: a step of a build shows when at least 3 Macs failed at it.
- On players' Macs: a play is a game Cartouche Builder started, from its Play button, the Finder, the Dock or Launchpad, counted once it ended, as the last line of nxnative's launcher in its log says: Quit, `launcher: the host exited with 0`; GPU revoked, with 70, macOS having stopped the game's GPU work; Crashed, another exit code or a signal; Stopped, SIGHUP, SIGINT, SIGKILL or SIGTERM, from outside; Unknown, no such line, as when nxnative's window was closed without playing. Median minutes: the median of each Mac's own median play. Measured: Cartouche's console on the Mac reads the log of each game played there as Cartouche reads an iPhone's, its minutes from the start of nxnative's launcher, its settings window too; nxnative reads no thermal state on the Mac. The Macs whose Cartouche Builder follows a fork of nxnative are left out, and so are the builds with changes of their own.
- Builds, of IPAs and of Mac apps: the Macs whose Cartouche Builder follows a fork of nxnative are left out, and so are the builds the player stopped and the errors of Cartouche Builder's own code. A game of a Mac counts once for a commit, as its last try with it ended, however often its player tried it again. A regression is such a game that failed and had built on that Mac on an earlier try, from any commit of the 28 days. Where they failed is nxnative's stage of each failed game's last try. Minutes: the median of each Mac's own median build, from its builds that built.
