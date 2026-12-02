# Lab 02: Harmonic builder

You'll add sines together into a chord, build a square wave out of odd harmonics while its spectrum updates beside it, and watch the duty cycle of a pulse train switch even harmonics on and off. In the Lab 02 notebook in VS Code, you'll write loops that add signals up, and you'll work out harmonic amplitudes and frequencies before you run the code that prints and plots them.

Lab package: [`labs/lab-02-harmonic-builder/`](https://github.com/uoftasic/ad101/tree/main/labs/lab-02-harmonic-builder)

## Before you start

- Finish [Lab 01](../labs/lab-01-signal-explorer-overview.md).
- Read Movement II: [Adding signals](../guide/adding-signals.md), [Timbre and harmonics](../guide/timbre-and-harmonics.md) and [Rhythm and duty cycle](../guide/rhythm-and-duty-cycle.md).
- Keep this page open in your browser beside VS Code while you work in the notebook, as in Lab 01. The notebook works the way Lab 01's did; if you need a reminder about cells, blanks, answer cells or the kernel, see [How the notebook works](../labs/lab-01-signal-explorer-overview.md#how-the-notebook-works) in Lab 01. In this lab the check is in Part 4, and Part 4, step 2 says which of your answers it marks. Two answer cells take a list, such as `[1, 2]`, in place of `None`; their comments say so.

Time: about 1.25 hours.

### Open the notebook

1. With your `workspace` open in VS Code in its Dev Container, as in [Lab 01, Part 1](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook), open `modules` in the Explorer on the left, then `ad101`, `labs` and `lab-02-harmonic-builder`, and click `lab-02.ipynb`. If there's no `lab-02.ipynb`, your copy of AD101 is older than this lab: update it as in [Lab 01, Part 1, step 2](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook).

   You should see the notebook open in a tab, with a toolbar along its top that starts with **Code**, **Markdown** and **Run All**, and ends with **Python 3.12.3** at the right.

2. Click in the code cell under Setup and press Shift+Enter.

   You should see `[1]` at the bottom-left of the cell, next to a ✓ and the time the cell took, and no output under it. If you ever click **Restart** on its own, run this cell again before any other.

## Part 1: Build a chord

What does the sum of three notes look like in time?

1. Each note in this part is a sine with an amplitude of 1 V. In the Part 1, step 1 answer cell, predict the highest voltage that the sum of three of them could reach, and run the cell.

2. The step 2 cell builds the C-major chord from [Adding signals](../guide/adding-signals.md): C4, E4 and G4, at 261.6, 329.6 and 392.0 Hz. The frequencies are in a list, `notes_Hz`, and a `for` loop goes through them, like the loop in Lab 01, Part 5, step 6. Before the loop, `chord = np.zeros_like(t)` makes an array with a 0 for each time in `t`. Each time round the loop, `freq` is the next frequency in the list (261.6, then 329.6, then 392.0), and the loop adds that note to `chord`, so that after the last one `chord` holds the sum of all three.

   Fill in the two blanks inside the loop:

   - `note` is a 1 V sine at the frequency `freq`. Write it like the line `v = np.sin(2 * np.pi * 440 * t)` in Lab 01, Part 2, with `freq` in place of 440.
   - `chord` is what `chord` already holds plus `note`. Adding two arrays with `+` adds them sample by sample, in one go, as `voice_a + voice_b` did in Lab 01, Part 5, step 5.

   Then run the cell.

   You should see three lines printed under the cell:

   ```text
   added 261.6 Hz: the sum now reaches 1.00 V
   added 329.6 Hz: the sum now reaches 1.96 V
   added 392.0 Hz: the sum now reaches 2.90 V
   ```

   Under them is a plot of the three notes in color and their sum, the chord, in black, over 20 ms. From the black trace alone you couldn't tell by eye that it's made of three sines, and Movement III gives you a tool that can. If every line printed says about 1.00 V, `chord` holds only the latest note: add `note` to what `chord` already holds.

   In the cell under the plot, write whether the sum reached your prediction.

   Why does the sum stop short of 3 V?

   <details>
   <summary>Answer</summary>

   Three 1 V sines add up to 3 V only at a moment when all three are at a crest. Each note has its crests at its own times, and in these 20 ms the three never line up exactly. They come closest twice in these 20 ms, at the black trace's two tallest crests, both about 2.9 V.

   </details>

3. Measure the time from the first of the chord's two tallest crests to the second, and record it in the step 3 answer cell. Zoom in on each crest and read its time under the plot, as in Lab 01.

   How many cycles of each note fit in that time?

   <details>
   <summary>Answer</summary>

   The two crests are about 15.3 ms apart. In 0.0153 s, C4 goes through 0.0153 s × 261.6 Hz ≈ 4.0 cycles, E4 through ≈ 5.0 and G4 through ≈ 6.0. After a whole number of cycles each note is back at the start of a cycle, so all three are in step again and their sum starts over. A major chord's three frequencies are close to the ratio 4 : 5 : 6, so its sum repeats after 4 cycles of its lowest note.

   </details>

4. Add C5, 523.3 Hz, to the end of the list in the step 2 cell, so that it reads `notes_Hz = [261.6, 329.6, 392.0, 523.3]`, and run that cell again.

   You should see a fourth line printed, `added 523.3 Hz: the sum now reaches 3.74 V`, and a fourth note on the plot. You didn't have to change the loop, because it runs once for each value in the list, however many there are. You can leave C5 in.

## Part 2: Build a square wave from sines (F4/F5)

Which sines, at which amplitudes, add up to a square wave?

1. Run the Part 2 cell, `fourier_assembler()`, to open the Fourier assembler. F4, on the left, plots the sum of the harmonics you tick over a gray ideal square wave, and F5, on the right, is the spectrum of that sum.

   ![F4/F5 in VS Code](../assets/img/vscode-lab-02-fourier-assembler.png){fig-alt="VS Code with lab-02.ipynb open. Under the fourier_assembler() cell is a plot with two panels. On the left, F4 — Fourier assembler: a blue sum against time from 0 to 50 ms that follows a gray ideal square wave between −1 and 1 V, with ringing next to each edge, and a column of plot buttons on its left. On the right, F5 — Spectrum: five purple stems at harmonics 1, 3, 5, 7 and 9, falling from 1.28 to 0.14, with their tips on a dashed orange 4/(nπ) curve. Under the plot are five rows, each with a ticked box and a slider: n=1 and A1 at 1.28, n=3 and A3 at 0.42, n=5 and A5 at 0.26, n=7 and A7 at 0.18, and n=9 and A9 at 0.14."}

   You should see five rows under the plot, one for each odd harmonic from n=1 to n=9, each with a tick box and an amplitude slider, A1 to A9. All five start ticked, with each A set to $4/(n\pi)$ rounded to the slider's steps of 0.02, which is why A1 reads 1.28. F5 has a stem for each ticked harmonic, as tall as its A slider, and a dashed orange curve of $4/(n\pi)$.

2. Untick n=3, n=5, n=7 and n=9, so that only n=1 is left.

   You should see a plain sine in F4 that peaks at 1.28 V, and a single stem in F5.

3. Next you'll tick the harmonics back on. As you do, the sum's highest crests stand above the square's 1 V and move toward its edges: that's the overshoot. The plain sine you have now has no edges, so its 1.28 V peak doesn't count. First, guess whether the overshoot will shrink to nothing as you add more and more harmonics, and write your guess in the cell under step 3.

   Then tick n=3, and measure the highest point of the blue sum: zoom in on it and read y under the plot. Tick n=5, n=7 and n=9 too, and measure the highest point again, which is now the crest next to an edge. Record both in the step 3 answer cell.

   You should see the sum move closer to the gray square with each harmonic you add, and its highest crests move closer to the edges. The F5 stems sit on the dashed $4/(n\pi)$ curve, the square-wave recipe from [Timbre and harmonics](../guide/timbre-and-harmonics.md).

   In the cell under the answer cell, write how much the overshoot changed from two harmonics to five.

   Why doesn't the overshoot shrink to nothing as you add harmonics?

   <details>
   <summary>Answer</summary>

   The overshoot is called Gibbs ringing. It comes from building a sharp edge out of a finite number of sines, so it stays however many harmonics you add: in F4 the sum reaches about 1.20 V with two harmonics and 1.18 V with five. Each new harmonic makes the ringing faster and squeezes it closer to the edge, and with many harmonics the overshoot settles at about 9% of the 2 V jump, 0.18 V above the top of the square. A real digital clock on an oscilloscope shows the same shape.

   </details>

4. Drag the amplitude sliders, A1 to A9, away from where they started and back again.

   You should see the sum stop looking like a square as the F5 stems move off the dashed curve, and look like one again as they move back onto it.

5. In the step 5 answer cell, work out $4/(n\pi)$ for n = 1, 3, 5, 7 and 9, to three decimal places. These are the amplitudes of the square wave's harmonics, before the F4 sliders round them. The checker compares your five numbers with $4/(n\pi)$.

   The step 5 cell builds a 100 Hz square wave, the same as F4's, from the same five harmonics, with a loop like the one in Part 1. Fill in its two blanks, the amplitude of harmonic n from the recipe (`np.pi` is π) and harmonic n itself, a sine at n times `f0` with that amplitude. Then run the cell.

   You should see:

   ```text
   n = 1   amplitude = 1.273
   n = 3   amplitude = 0.424
   n = 5   amplitude = 0.255
   n = 7   amplitude = 0.182
   n = 9   amplitude = 0.141
   ```

   Under these lines is a plot of the sum of the five harmonics, close to the dashed ideal square, with ringing next to the edges. In the cell under the plot, write whether the printed amplitudes match yours.

6. In the step 5 cell, change the list to `harmonics = [1]` and run the cell again. Then add `3`, then `5`, `7` and `9`, and run the cell after each.

   You should see the sum start as a plain sine and move closer to the dashed square with each sine you add, with one more `amplitude` line printed each time. From n=3 on, the sum's highest points are at the overshoot next to each edge, and they stay at about 1.2 V as you add harmonics, as they did in F4. That's the Gibbs ringing from step 3, not a bug in your code.

## Part 3: Duty cycle and even harmonics (F6)

Which harmonics does a pulse train's duty cycle switch on and off?

1. Run the Part 3 cell, `duty_cycle_spectrum()`, to open F6.

   ![F6](../assets/img/f06-duty-spectrum.png)

   You should see a pulse train on the left, its spectrum on the right, and a Duty slider under them. The spectrum has harmonics 0 to 10 along its bottom. At the start there are stems at 1, 3, 5, 7 and 9, and only a dot on the axis at the others. Harmonic 0 is the pulse train's DC level, its average, which F6 leaves out, so it's always a dot. Duty starts at 0.50, and the box in the top-left corner of the pulse train's plot reads `duty = 50%   →   even harmonics GONE (50% duty)`. The figure above shows the pulse train and its spectrum at three duty cycles side by side; in the notebook you see one duty cycle at a time.

2. Sweep Duty from 0.25 to 0.50 to 0.75, and watch the even-numbered stems: 2, 4, 6, 8 and 10.

   You should see every even stem drop to zero at 0.50, and some of them come back on either side of it (harmonic 2 is the easiest to spot), with the box switching to `even harmonics PRESENT`.

   Then set Duty to 0.25, and in the step 2 answer cell record the harmonics from 1 to 10 that have no stem, as a list such as `[1, 2]`. A harmonic with no stem has only a dot on the axis. In the cell under the answer cell, write which duty cycle removes every even harmonic, and how the 0.75 pulse train on the left compares with the 0.25 one.

   Why do duty cycles of 0.25 and 0.75 give the same stems?

   <details>
   <summary>Answer</summary>

   A 0.75 pulse train is a 0.25 pulse train turned upside down and moved along in time: it's 1 V minus a 0.25 pulse train that starts a quarter of a period earlier. Turning a signal upside down turns each of its harmonics upside down, and moving it in time moves each harmonic in time, as a phase difference does in Lab 01, Part 5. Neither changes how tall a harmonic's stem is. The 1 V is a constant, which only changes harmonic 0, the DC level, and F6 leaves that out.

   </details>

3. The step 3 cell makes 200 Hz pulse trains with duty cycles of 0.25, 0.50 and 0.75, and plots the spectrum of each from 0 to 2000 Hz. It uses `np.fft.rfft`, which works out the harmonics of a signal for you. You'll meet it properly in [The FFT as an equalizer](../guide/the-fft-as-an-equalizer.md), so for now, treat it as a black box.

   Before you run the cell, predict where the stems in its 0.50 panel will be, from what F6 showed at 0.50. Harmonic n of a 200 Hz pulse train is at n × 200 Hz, and the cell leaves out the DC level, as F6 does, so there's no stem at 0 Hz. In the step 3 answer cell, list every frequency from 0 to 2000 Hz that will have a stem. The checker marks this prediction, so work it out from F6 rather than guessing.

   Then fill in the blank in the `pulse` line, so that the pulse is on for the first `duty` of each cycle and off from the moment `phase` reaches `duty`, as in Lab 01, Part 4, step 3. Run the cell.

   You should see three spectra side by side. In the 0.50 panel the only stems are at odd multiples of 200 Hz: 200, 600, 1000, 1400 and 1800 Hz. The 0.25 and 0.75 panels also have stems at even multiples, 400, 1200 and 2000 Hz, and, as in F6 at 0.25, nothing at 800 or 1600 Hz, harmonics 4 and 8. In the cell under the plot, compare the 0.50 panel with your prediction.

## Part 4: Check your work

Do your code and your measurements give the results the lab's own code does?

1. Click **Restart** in the toolbar at the top of the notebook. When VS Code asks `Do you want to restart the Jupyter kernel? All variables will be lost.`, click **Restart**. Then click **Run All**. VS Code runs every cell from the top, ending with the check cell, and stops at the first cell that raises an error.

   You should see a number in `[ ]` at the bottom-left of every code cell. If the run stopped at a `BlankError` or another error, fix that cell and do this step again.

2. The last cell, `!python3 src/check.py`, runs the checker; the `!` runs the line as a terminal command. To run the checker again on its own, click the ▷ button to the left of that cell. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and doesn't change your file.

   It checks each code cell you filled in by what that code produces, so any code that gives the right result passes, and it compares each measurement with what the lab's code computes. A reading off a plot passes if it's within 5%, or within 0.15 ms or 0.05 V if that's more, because that's about as close as you can read a plot by eye. The list of harmonics with no stem in Part 3, step 2 has to be exactly right.

   The prediction in Part 1, step 1 only has to be filled in, and any number counts. Two of the answers you work out before the code runs are checked: the five amplitudes in Part 2, step 5 have to be within 1% of $4/(n\pi)$, and the list in Part 3, step 3 has to list exactly the frequencies of the stems in the 0.50 panel, in any order.

   You should see two lines about the run, then one line for each check, starting `PASS`, `FAIL` or `EMPTY`, and a last line starting `Result:`. `EMPTY` means an answer still holds `None`. If a cell stopped with an error in the checker's run, an `ERROR` line that names the cell comes before the check lines, and the result is `FAIL`. The result is `PASS` only when there's no `ERROR` line and every other line is `PASS`. If any of your written-answer cells still says *Write your answer here.*, a line just before the result says how many; they aren't marked, but write them before you finish.

   ![The checker's output in VS Code](../assets/img/vscode-lab-02-checker.png){fig-alt="The check cell, !python3 src/check.py, in VS Code after Restart and Run All, with its whole output under it: two lines about the run, a PASS line for each of the ten checks from Part 1, step 1 to Part 3, step 3, and the last line, Result: PASS (10 passed, 0 failed, 0 still empty)."}

3. For each `FAIL`, the message says where to look again. If the same check fails again on a later run, before it has passed, its message adds a hint. Fix the answer and run the check cell again.

The worked answers are in the lab folder's `solutions` folder, in [`lab-02-solution.ipynb`](https://github.com/uoftasic/ad101/blob/main/labs/lab-02-harmonic-builder/solutions/lab-02-solution.ipynb), for after the lab.

## Finishing

You're done when the check cell prints `Result: PASS` (Part 4, step 2), and none of your written-answer cells still says *Write your answer here.*

When you've finished for the day, close VS Code: **File → Exit**, or **Code → Quit Visual Studio Code** on a Mac. To carry on later, open your workspace in its Dev Container again, open `lab-02.ipynb` as in [Open the notebook](#open-the-notebook), and click **Run All**: the notebook keeps its outputs, but the kernel starts with nothing in memory.

### Questions

1. Why does the sum of three 1 V notes stop short of 3 V? (Answered in Part 1, step 2.)
2. Why does the C-major chord's sum start over after about 15.3 ms? (Answered in Part 1, step 3.)
3. Why doesn't adding more harmonics remove the overshoot at a square's edges? (Answered in Part 2, step 3.)
4. Why do duty cycles of 0.25 and 0.75 give the same harmonics? (Answered in Part 3, step 2.)

### Submit

Nothing to submit.

Next on the [Course path](../index.md#course-path): read Movement III, [The FFT as an equalizer](../guide/the-fft-as-an-equalizer.md), [Finding a quiet note](../guide/finding-a-quiet-note.md), [Distortion and THD](../guide/distortion-and-thd.md) and [Sampling fast enough](../guide/sampling-fast-enough.md), then do [Lab 03: Spectrum detective](../labs/lab-03-spectrum-detective-overview.md).
