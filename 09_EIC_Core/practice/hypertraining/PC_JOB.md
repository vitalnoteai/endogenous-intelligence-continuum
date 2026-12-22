# Next job for the graphics card

Work only inside the training folder that the owner approved. 25 GB in total, stop below 20 GB of free disk, install
nothing system-wide, change nothing outside the folder. Stop only runs that this work started.

1. The runs on the first lessons (`c1`) are done with. Do not resume "borrowed, part 1".
2. Get the latest commit of branch `claude/project-thread-btsr8n`.
3. Download MultiWOZ 2.2 (MIT license, about 207 MB) into a new folder `multiwoz`, from
   `https://raw.githubusercontent.com/budzianowski/multiwoz/master/data/MultiWOZ_2.2/`: `train/dialogues_001.json` to `017`,
   `dev/dialogues_001.json` and `002`, `test/dialogues_001.json` and `002`. Save them as `train-001.json`, `dev-001.json`, `test-001.json` and so on.
4. In `09_EIC_Core`: `python -m eic.hypertraining.wanted <training folder>/m2 <training folder>/multiwoz`.
   Expected fingerprints, else stop and report:
   - items `4508547b85ec35f30ddb48a9c8045bfb2ed29eb2fe9c3e270255cfedbfd3c36f`
   - answers `8c539bb23d8c2289b22a0946bab40c6964f06ee0766742522a654b1cb37b0737`
5. One after the other: `python -m eic.hypertraining.net m2 out-m2 --start S --part P` for S in borrowed, blank and P in 0, 1, 2, all.
   Two passes each, the new default: on the first lessons every run was best after one or two. Keep the `.weights.pt` files.
6. Report for each run the practice line after each pass, the seconds and the card memory. No final test and no other data there.
