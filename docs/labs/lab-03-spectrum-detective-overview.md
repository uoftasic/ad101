# Lab 03: Spectrum detective

You'll work through the Lab 03 notebook in VS Code. In it you'll compute your first FFT and match test signals to their spectra, find a tone hidden under noise, watch clipping create harmonics and measure the THD, and sample a tone too slowly, so that it shows up at the wrong frequency. Along the way you'll predict numbers before the code prints them, and at the end you'll check your code and your readings with the lab's checker.

Lab package: [`labs/lab-03-spectrum-detective/`](https://github.com/uoftasic/ad101/tree/main/labs/lab-03-spectrum-detective)

## Before you start

- Finish [Lab 02](../labs/lab-02-harmonic-builder-overview.md).
- Read Movement III: [The FFT as an equalizer](../guide/the-fft-as-an-equalizer.md), [Finding a quiet note](../guide/finding-a-quiet-note.md), [Distortion and THD](../guide/distortion-and-thd.md) and [Sampling fast enough](../guide/sampling-fast-enough.md).
- Keep this page open in your browser beside VS Code while you work in the notebook. Keep [Reading plots](../reference/reading-plots.md) open too: Part 1 uses its dB table.
- The notebook works the way Lab 01's does. [How the notebook works](../labs/lab-01-signal-explorer-overview.md#how-the-notebook-works), in Lab 01, explains cells, blanks, answer cells and the kernel. Here too the checker is in Part 6, but unlike in Lab 01, any number counts for every prediction.

Time: about 1.5 hours, not counting the optional Part 5, which takes about 10 minutes.

### Open the notebook

1. With your `workspace` open in VS Code in its Dev Container, as in [Lab 01, Part 1](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook), open `modules` in the Explorer on the left, then `ad101`, `labs` and `lab-03-spectrum-detective`, and click `lab-03.ipynb`. If there's no `lab-03.ipynb`, your copy of AD101 is older than this lab: update it as in [Lab 01, Part 1, step 2](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook).

   You should see the notebook open in a tab, with a toolbar along its top that starts with **Code**, **Markdown** and **Run All**, and ends with **Python 3.12.3** at the right.

2. Click in the code cell under Setup and press Shift+Enter.

   You should see `[1]` at the bottom-left of the cell, next to a ✓ and the time the cell took, and no output under it. If you ever click **Restart** on its own, run this cell again before any other.

## Part 1: Your first FFT (F7)

How does the same signal look in time and in frequency?

1. The step 2 cell builds a two-note chord, A4 at 440 Hz and E5 at 659 Hz, and plots it in time and in frequency. E5 has half A4's amplitude. Before you run it, use the dB table in [Reading plots](../reference/reading-plots.md) to predict how many dB below the A4 peak the E5 peak will sit. Record your prediction in the Part 1, step 1 answer cell, and run that cell.

2. Fill in the two blanks in the step 2 cell. In the `spectrum` line, take the FFT of `v - v.mean()` with `np.fft.rfft()`, inside the `np.abs()` that's already there; `v.mean()` is the average of `v`, so subtracting it removes any DC offset first. In the `spectrum_db` line, convert `spectrum` to dB, which is 20 times its log10 (`np.log10()`). Then run the cell.

   You should see two plots under the cell: a dense wiggle in the time plot, in which you can't pick out the two notes, and two clear peaks in the frequency plot, A4 at 440 Hz and E5 near 659 Hz. The dB values come from raw FFT magnitudes, so the peaks sit far above 0 dB, and their heights only mean something compared with each other.

3. Measure how high each peak reaches. Zoom in on the tip of the A4 peak with the square button, as in [Lab 01, Part 2, step 3](../labs/lab-01-signal-explorer-overview.md#part-2-plot-your-first-signal), then put the pointer on the tip and read y from the `(x, y) =` readout under the plot. Click the house button to go back to the whole plot, and do the same for the E5 peak. Record both heights in the step 3 answer cell, in dB, and answer the question under it in the notebook:

   How far below the A4 peak does the E5 peak sit, and why isn't it exactly the 6 dB that the table gives? Count the cycles of each note in the 0.2 s window, and see the section on leakage in [Finding a quiet note](../guide/finding-a-quiet-note.md).

   <details>
   <summary>Answer</summary>

   A ratio of ×0.5 is about −6 dB, so the table puts E5 6.0 dB below A4. The plot shows a gap of 6.6 dB. The extra 0.6 dB comes from leakage, which [Finding a quiet note](../guide/finding-a-quiet-note.md) describes and the optional Part 5 shows you on F10. In the 0.2 s window, 440 Hz fits a whole number of cycles (88) but 659 Hz doesn't (131.8), so part of the E5 peak spreads into the frequencies next to it, and its tip comes out lower. If you change `659` to `660` in the cell, the gap comes out at 6.0 dB.

   </details>

4. Run the Part 1 cell `twin_panel()` to open the twin panel F7.

   ![F7 in VS Code](../assets/img/vscode-lab-03-twin-panel.png){fig-alt="VS Code with lab-03.ipynb open. Under the twin_panel() cell is F7. On its left is a list of five signals, pure tone (selected), two tones, tone + noise, AM and square, with a ticked dB scale box and an unticked log freq box under them. To their right are a column of plot buttons and two plots: a 200 Hz sine against time from 0 to 100 ms, swinging between −1 V and 1 V, and under it its spectrum in dB from 0 to 2000 Hz, a single spike at 200 Hz that rises from −80 dB to 0 dB."}

   You should see a signal plotted against time, with its spectrum in dB under it. To the left of the plots are the five signals (pure tone, two tones, tone + noise, AM and square) and two boxes, dB scale and log freq. It starts on pure tone, with dB scale ticked.

5. Click through the five signals. AM (amplitude modulation) is a 500 Hz tone, called the carrier, whose loudness wobbles up and down at 40 Hz. Then switch the dB scale and log freq boxes on and off.

   You should see one spike for the pure tone, two spikes for two tones, a spike standing above a noise floor for tone + noise, a carrier with a smaller peak on each side for AM, and a comb of odd harmonics for the square.

   Then pick AM, with dB scale ticked and log freq not, and measure the frequencies of the two smaller peaks either side of the carrier: zoom in around 500 Hz and read x at each tip. Record both in the step 5 answer cell, and answer the question under it in the notebook: what does the dB scale show that the linear scale hides?

## Part 2: Find the hidden tone (F8)

How can you find a tone you can't see in the time plot?

1. Run the Part 2 cell `hidden_tone_hunt()` to open the hidden-tone hunt F8. Its signal holds a quiet tone under much louder noise.

   You should see the noisy signal against time, its spectrum in dB under it, and a Noise amp slider, which starts at 1.2.

2. At the starting Noise amp of 1.2, the time plot is all noise, but the tallest peak in the spectrum is the tone. Drag Noise amp down to 0.1, then up to 3.0, and watch both plots.

   You should see the noise drop away at 0.1 while the tone's peak stays about where it was. At 3.0, the noise should rise until it hides the tone.

   Set Noise amp low again, zoom in on the tip of the tone's peak, and read its frequency. Record it in the step 2 answer cell.

   Why can you find the tone in the spectrum when you can't see it in the time plot?

   <details>
   <summary>Answer</summary>

   In the time plot, the noise is bigger than the tone most of the time. At the starting Noise amp of 1.2, most of the noise lies within ±1.2 V, and the tone swings only ±0.15 V, so the tone is lost in it. The FFT sorts the signal by frequency. The tone's energy goes to the few frequencies around its own, so it makes one narrow peak, while the noise's energy is spread over all 500 or so frequencies that the FFT reports, so each of them gets only a little. The tone's peak stands above that noise floor.

   </details>

3. The step 3 cell takes F8's signal, with Noise amp at its starting value of 1.2, and finds the loudest frequency in it with code instead of by eye. Fill in its two blanks. `loudest` is the index of the biggest value in `spectrum`, which `np.argmax(spectrum)` gives you, and `peak_Hz` is the frequency at that index, from `freqs`. Then run the cell.

   You should see a line starting `1000 samples, a value every 10 Hz: the loudest peak is at`, followed by the frequency of the peak you read in step 2.

4. In the step 3 cell, change `seconds` to `1.0`, and run it again.

   You should see a line starting `10000 samples, a value every 1 Hz`, and the loudest peak a few hertz from where it was.

   Why does the peak move when the recording is longer, and why can't the 0.1 s spectrum place the tone any closer than about 5 Hz?

   <details>
   <summary>Answer</summary>

   The longer the recording, the closer together the FFT's values are: one every 10 Hz for 0.1 s, and one every 1 Hz for 1 s, as the printout says. In general, the spacing in hertz is 1 divided by the recording's length in seconds. A tone shows up at the value nearest its frequency. With 0.1 s, the values are 10 Hz apart, so the nearest one can be up to 5 Hz from the tone. That's why the checker accepts your F8 reading within 5 Hz. With 1 s, they're 1 Hz apart, so the peak moves to within half a hertz of the tone.

   </details>

## Part 3: Distortion and THD (F9)

How big are the harmonics that clipping adds to a sine, compared with the sine itself?

1. Run the Part 3 cell `distortion_meter()` to open the distortion meter F9.

   ![F9](../assets/img/f09-thd.png)

   The figure above shows F9 at three gains at once, 1, 3 and 6, with the harmonics under each. The notebook shows one gain at a time, with the harmonics to the right.

   You should see a sine clipped by $\tanh$ against time, over the unclipped input in gray, with the THD in a box in the top-left corner. To the right are stems for harmonics 1 to 8, and under the plot is a Gain (into tanh) slider, which starts at 1.5. F9 clips a 100 Hz sine, and works out the THD from harmonics 2 to 7.

2. Drag Gain (into tanh) down to 0.5, then up to 8.0, and watch the waveform, the harmonic stems and the THD. $\tanh$ is the smooth clipping curve from [Distortion and THD](../guide/distortion-and-thd.md), and more gain drives the sine further into it.

   You should see the clipping flatten the peaks of the sine, the odd harmonics grow, and the THD climb from about 2% at 0.5 to more than 35% at 8.0.

   Set Gain to 1.0, read the THD from the box, record it in the step 2 answer cell, and answer the question under it:

   Which new harmonics appear as you raise the gain, and why do the even ones stay at zero?

   <details>
   <summary>Answer</summary>

   The 3rd, 5th and 7th appear and grow. (The 1st, the sine itself, grows too, because more gain makes a bigger output.) The 2nd, 4th, 6th and 8th stay at zero. $\tanh$ squashes the positive and the negative half of the sine in the same way, so each half-cycle of the output is the one before it turned upside down. A wave with that symmetry has only odd harmonics, like the square wave in [Timbre and harmonics](../guide/timbre-and-harmonics.md).

   </details>

3. The step 3 cell clips a 200 Hz sine at three gains, 1, 3 and 8, and works out the THD of each from its spectrum, using harmonics 2 to 5. Before you fill it in, predict the three THDs, using F9 if it helps, and record them in the answer cell above it. Then fill in its two blanks: `a1`, the amplitude of the fundamental, which `amp_at(spectrum, freqs, f0)` gives you, and `thd`, the THD as a fraction, from the formula in [Distortion and THD](../guide/distortion-and-thd.md). `harmonics_power` is already the sum of the squares of harmonics 2 to 5, so `thd` is its square root (`np.sqrt()`) divided by `a1`. Run the cell.

   You should see:

   ```text
   gain = 1.0   THD =   6.7%
   gain = 3.0   THD =  24.9%
   gain = 8.0   THD =  36.0%
   ```

   Set F9's Gain to 8.0. F9 then reads a little more than the cell's THD at gain 8. Which of F9's stems makes the difference?

   <details>
   <summary>Answer</summary>

   The 7th. F9 adds up harmonics 2 to 7, and the cell only 2 to 5, so F9 also counts the 6th and the 7th. The 6th is zero, but at gain 8 the 7th stem is well above zero, so adding it makes the THD bigger: F9 reads 37.6%. At gain 1 the 7th is too small to matter, so both give 6.7%. F9's sine is at 100 Hz and the cell's at 200 Hz, but THD depends on the shape of the wave, not on its frequency.

   </details>

## Part 4: Sampling and aliasing (F11)

How slowly can you sample a tone before it shows up at the wrong frequency, and which frequency does it show up at?

1. Run the Part 4 cell `aliasing_explorer()` to open the aliasing explorer F11.

   ![F11](../assets/img/f11-aliasing.png)

   The figure above shows the samples at three rates at once, 1000, 500 and 250 Hz. The notebook shows one rate at a time, with the spectrum of the samples beside it.

   You should see a 200 Hz tone in gray, the samples taken of it in blue, and the spectrum of the samples to the right. Under the plots is a box of readouts, and under that a Sample rate (Hz) slider. The sample rate starts at 1000 Hz, so the box ends in `OK (fs > 2f)`. The `Nyquist` value in the box is half the sample rate.

2. Before you move anything, work out how fast you have to sample a 200 Hz tone so that it doesn't alias: the sample rate you have to be above. Record it in the step 2 answer cell.

3. Drag Sample rate (Hz) down slowly, watching the end of the line in the box, and stop when it changes from `OK (fs > 2f)` to `ALIASED`.

   You should see it change when the sample rate gets down to 400 Hz.

   Then keep dragging Sample rate down to 250 Hz.

   You should see a green curve labelled `apparent` run through the samples below 400 Hz. It's the sine that the samples seem to trace, at the frequency the box gives, and it gets slower as you go down. The peak in the spectrum of the samples, on the right, moves to that frequency too.

   Record the frequency that the box gives at 250 Hz in the step 3 answer cell. Then answer the question under it in the notebook:

   At what sample rate did the box switch to `ALIASED`, and does that match your prediction? Set the sample rate back to that rate and look at the samples. Why isn't it fast enough?

   <details>
   <summary>Answer</summary>

   At 400 Hz. That matches the Nyquist criterion, which says the sample rate has to be more than 2 × 200 = 400 Hz. At exactly 400 Hz there are two samples per cycle, and here each one lands where the sine crosses zero, so all the samples are 0 V. The green curve runs through them, but so would a flat line: from the samples alone, you can't tell the tone from silence.

   </details>

4. At 250 Hz, F11 showed the 200 Hz tone as 50 Hz, which is 250 − 200. That's a general rule: a tone between half the sample rate and the sample rate shows up at the sample rate minus the tone's frequency. The step 4 cell samples a 900 Hz tone twice, at 5000 Hz and at 1000 Hz. Use the rule to predict the frequency that the 1000 Hz samples will seem to have, and record it in the answer cell above the step 4 cell.

   Then fill in the cell's blank, `seems_Hz`, with the same rule, written with `fs` and `true_freq`. The cell works it out only for the 1000 Hz samples, the ones that are too slow. Run the cell.

   You should see a plot of the two sets of samples. The 5000 Hz points trace a recognizable 900 Hz wiggle, while the 1000 Hz points join into a slow wave, like the backwards-spinning wheel in [Sampling fast enough](../guide/sampling-fast-enough.md). The legend reads `fs = 5000 Hz: fast enough` and `fs = 1000 Hz: too slow, looks like 100 Hz`.

5. On the plot, follow the 1000 Hz points, and measure the period of the slow wave they make, from one crest to the next. Each crest is two points at the same height, so measure from the first point of one crest to the first point of the next. Record the period in the step 5 answer cell, and answer the question under it in the notebook: what frequency does that period give, and does it match your prediction and the legend?

## Part 5 (optional): Spectral leakage (F10)

What happens to a peak when the window doesn't hold a whole number of cycles, and what does a Hann window do about it? Nothing in this part is checked, nothing in Part 6 depends on it, and it isn't in the time estimate.

1. Run the Part 5 cell `leakage_explorer()` to open the leakage explorer F10.

   ![F10](../assets/img/f10-leakage.png)

   The figure above shows 5.0 and 5.3 cycles side by side, without a Hann window. The notebook shows one setting at a time.

   You should see the spectrum of a 200 Hz tone in dB, with a dashed line at 200 Hz, and under the plot a Cycles in window slider, which starts at 5.0, and a Hann window box.

2. Set Cycles in window to 5.0, then to 5.3.

   You should see a clean spike at 5.0, with `clean spike (integer cycles)` in the top-right corner, and a smeared peak at 5.3, with `smeared peak (leakage!)`.

3. Leave it at 5.3, and tick Hann window.

   You should see the smeared energy on either side of the peak go down.

   Why do spectra measured on a real bench look soft instead of like textbook sticks? If you want to, write your answer in the notebook's optional answer cell.

   <details>
   <summary>Answer</summary>

   It's leakage. A real measurement window doesn't hold a whole number of cycles of every tone in the signal, so each peak spreads sideways into the frequencies next to it, as it did here at 5.3 cycles. A window function such as Hann tapers the start and the end of the recording toward zero, which reduces the spread.

   </details>

## Part 6: Check your work

Do your code and your measurements give the results the lab's own code does?

1. Click **Restart** in the toolbar at the top of the notebook. When VS Code asks `Do you want to restart the Jupyter kernel? All variables will be lost.`, click **Restart**. Then click **Run All**. VS Code runs every cell from the top and stops at the first cell that raises an error; if none does, it ends with the check cell.

   You should see a number in `[ ]` at the bottom-left of every code cell. If the run stopped at a `BlankError` or another error, fix that cell and do this step again.

2. The last cell, `!python3 src/check.py`, runs the checker. To run it again on its own, click the ▷ button to the left of that cell. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and doesn't change your file.

   It checks each code cell you filled in by what that code produces, so any code that gives the right result passes, and it compares each measurement with what the lab's own code computes:

   - A peak's height in dB (Part 1, step 3) passes within 0.3 dB, which is about as close as you can read it after zooming in.
   - A frequency off F7 (Part 1, step 5) passes within 5%, and a time off a plot (Part 4, step 5) within 5% or 0.15 ms, whichever is more.
   - Your reading of the hidden tone (Part 2, step 2) passes within 5 Hz, half the spacing of the values in F8's spectrum.
   - A number from a box (Part 3, step 2; Part 4, step 3) has to match the box to within its last printed digit.
   - Your predictions (Part 1, step 1; Part 3, step 3; Part 4, steps 2 and 4) only have to be filled in: any number counts.
   - Nothing in Part 5 is checked.

   You should see two lines about the run, then one line for each check, starting `PASS`, `FAIL` or `EMPTY`, and a last line starting `Result:`. `EMPTY` means an answer is still `None`. If a cell stopped with an error in the checker's run, an `ERROR` line that names the cell comes before the check lines, and the result is `FAIL`. The result is `PASS` only when there's no `ERROR` line and every other line is `PASS`. If any of your written-answer cells in Parts 1 to 4 still says *Write your answer here.*, a line just before the result says how many.

   ![The checker's output in VS Code](../assets/img/vscode-lab-03-checker.png){fig-alt="The check cell, !python3 src/check.py, in VS Code after Restart and Run All, with its whole output under it: two lines about the run, a PASS line for each check from Part 1, step 1 to Part 4, step 5, and the last line, Result: PASS (16 passed, 0 failed, 0 still empty)."}

3. For each `FAIL`, the message says where to look again. If the same answer fails a second time, the message adds a hint. Fix the answer and run the check cell again.

The worked answers are in the lab folder's `solutions` folder, in [`lab-03-solution.ipynb`](https://github.com/uoftasic/ad101/blob/main/labs/lab-03-spectrum-detective/solutions/lab-03-solution.ipynb), for after the lab.

## Finishing

You're done when the check cell prints `Result: PASS` (Part 6, step 2), and none of your written-answer cells in Parts 1 to 4 still says *Write your answer here.*

When you've finished for the day, close VS Code: **File → Exit**, or **Code → Quit Visual Studio Code** on a Mac. To carry on later, open your workspace in its Dev Container again, open `lab-03.ipynb` as in [Open the notebook](#open-the-notebook), and click **Run All**: the notebook keeps its outputs, but the kernel starts with nothing in memory.

### Questions

1. Why is the E5 peak 6.6 dB below A4 and not 6.0 dB? (Answered in Part 1, step 3.)
2. Why can't a 0.1 s recording place the hidden tone any closer than about 5 Hz? (Answered in Part 2, step 4.)
3. Why does clipping with $\tanh$ add only odd harmonics? (Answered in Part 3, step 2.)
4. Why isn't a sample rate of exactly 400 Hz fast enough for a 200 Hz tone? (Answered in Part 4, step 3.)

### Submit

Nothing to submit.

Next on the [Course path](../index.md#course-path): read Movement IV, [Filters are tone knobs](../guide/filters-are-tone-knobs.md), [Reading a Bode plot](../guide/reading-a-bode-plot.md), [Filtering a beat](../guide/filtering-a-beat.md) and [More filter shapes](../guide/more-filter-shapes.md), then do [Lab 04: RC filter and Bode](../labs/lab-04-rc-bode-overview.md).
