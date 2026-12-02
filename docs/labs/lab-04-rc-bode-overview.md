# Lab 04: RC filter and Bode

You'll work through the Lab 04 notebook in VS Code. In it you'll read an RC low-pass's cutoff, magnitude and phase off a Bode plot with sliders, see what one point on that plot does to a sine (it comes out smaller and later than it went in), filter a square wave until its edges round off, and compare low-pass, high-pass and band-pass shapes. Along the way you'll predict numbers from the formulas before an explorer shows them, and you'll write the same formulas as code.

Lab package: [`labs/lab-04-rc-bode/`](https://github.com/uoftasic/ad101/tree/main/labs/lab-04-rc-bode)

## Before you start

- Finish [Lab 03](../labs/lab-03-spectrum-detective-overview.md).
- Read Movement IV: [Filters are tone knobs](../guide/filters-are-tone-knobs.md), [Reading a Bode plot](../guide/reading-a-bode-plot.md), [Filtering a beat](../guide/filtering-a-beat.md) and [More filter shapes](../guide/more-filter-shapes.md).
- Keep this page open in your browser beside VS Code while you work in the notebook. The notebook works the way Lab 01's does; [How the notebook works](../labs/lab-01-signal-explorer-overview.md#how-the-notebook-works) in Lab 01 explains cells, blanks, answer cells and the kernel. In this lab the checker is in Part 5, and the one prediction it compares with the formula is in Part 1, step 6. Keep [Reading plots](../reference/reading-plots.md) open too: its Bode plot section is the one you'll use here.

Time: about 1.5 hours.

The formulas you'll use throughout:

$$
f_c = \frac{1}{2\pi R C}
\qquad
\lvert H(f)\rvert = \frac{1}{\sqrt{1+(f/f_c)^2}}
\qquad
\angle H(f) = -\arctan(f/f_c)
$$

### Open the notebook

1. With your `workspace` open in VS Code in its Dev Container, as in [Lab 01, Part 1](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook), open `modules` in the Explorer on the left, then `ad101`, `labs` and `lab-04-rc-bode`, and click `lab-04.ipynb`. If there's no `lab-04.ipynb`, your copy of AD101 is older than this lab: update it as in [Lab 01, Part 1, step 2](../labs/lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook).

   You should see the notebook open in a tab, with a toolbar along its top that starts with **Code**, **Markdown** and **Run All**, and ends with **Python 3.12.3** at the right.

2. Click in the code cell under Setup and press Shift+Enter.

   You should see `[1]` at the bottom-left of the cell, next to a ✓ and the time the cell took, and no output under it. If you ever click **Restart** on its own, run this cell again before any other.

## Part 1: The Bode explorer (F12)

What sets an RC low-pass's cutoff, and what do its magnitude and phase do there?

1. In the Part 1, step 1 answer cell, predict the cutoff for R = 1 kΩ and C = 100 nF from $f_c = 1/(2\pi RC)$, with R in ohms and C in farads (100 nF is $100 \times 10^{-9}$ F), and run the cell. You can type the arithmetic itself into the cell, such as `1 / (2 * 3.1416 * 1000 * 100e-9)`, and Python works it out when the cell runs. The notebook doesn't load numpy until the step 5 cell, so write π as 3.1416 here; in the code cells, use `np.pi`.

2. Run the step 2 cell, `bode_explorer()`, to open the Bode explorer F12.

   ![F12 in VS Code](../assets/img/vscode-lab-04-bode-explorer.png){fig-alt="VS Code with lab-04.ipynb open, showing the line Step 2. Run this cell to open the Bode explorer, and the bode_explorer() cell under it. Under the cell is the F12 plot in two panels against frequency on a log axis from 10 Hz to 100 kHz: the magnitude in dB on top, flat at 0 dB and then falling, and the phase in degrees below, going from 0° to near -90°. An orange dashed vertical line at the cutoff crosses both panels, where the magnitude meets a dotted line at -3 dB and the phase meets a dotted line at -45°. A gray dashed line starts at the cutoff and falls beside the magnitude curve. A box in the bottom-left corner of the magnitude panel reads fc = 1592 Hz (= 1/(2πRC)). Under the plot are two sliders: R (Ω) at 1000 and C (nF) at 100."}

   You should see two panels against frequency on a log axis from 10 Hz to 100 kHz, the magnitude in dB on top and the phase in degrees below, and two sliders under them, R (Ω) at 1000 and C (nF) at 100. The box in the magnitude panel's bottom-left corner reads `fc = 1592 Hz   (= 1/(2πRC))`, and an orange dashed line marks $f_c$ on both panels. On that line, the magnitude crosses the dotted −3 dB line and the phase crosses the dotted −45° line. A gray dashed line starts at $f_c$ and falls 20 dB for every factor of 10 in frequency, which is 20 dB per decade. It's the magnitude curve's asymptote: the straight line that the curve gets closer to as the frequency goes up.

   Compare the box with your prediction from step 1.

3. Read the plot with R and C at their starting values. The plots in this lab have the same tools as the plots in Lab 01 ([Part 2, step 3](../labs/lab-01-signal-explorer-overview.md#part-2-plot-your-first-signal)): the pointer's position appears under the plot as `(x, y) = (…, …)`, and the square button zooms in on a rectangle that you drag. Here x is the frequency in Hz, and y is the magnitude in dB on the top panel or the phase in degrees on the bottom one.

   On a log axis, each labelled tick is 10 times the one before it: $10^2$, $10^3$, $10^4$ and $10^5$ are 100 Hz, 1 kHz, 10 kHz and 100 kHz. The unlabelled ticks between two labelled ones are 2, 3, 4 and so on up to 9 times the labelled tick on their left.

   In the step 3 answer cell, record the magnitude and the phase at 10 kHz, and the magnitude at 100 kHz, where the curve ends at the right-hand edge. Zoom in on each point before you read it: the checker allows 0.5 dB and 2°, which is only 2 to 3 pixels at full size. Then, in the written-answer cell under the question, write how many dB the magnitude falls from 10 kHz to 100 kHz, and which line on the plot falls at the same rate.

4. Next you'll set R to 2000 Ω and C to 50 nF, which doubles R and halves C, and then put C back to 100 nF, which leaves R doubled. Predict both cutoffs first, in the step 4 answer cell. Then set the sliders and record the cutoff from the box each time, in the next answer cell.

   To set a slider to an exact value, drag it until the number to its right reads that value. R moves in steps of 100 Ω and C in steps of 5 nF.

   You should see the box read `fc = 1592 Hz` again at 2000 Ω and 50 nF, and half that with C back at 100 nF.

   Why didn't $f_c$ move when you doubled R and halved C? Write your answer in the written-answer cell under the question in the notebook, then compare it with the answer here.

   <details>
   <summary>Answer</summary>

   Only the product $RC$ appears in $f_c = 1/(2\pi RC)$, and 2000 Ω × 50 nF is the same product as 1000 Ω × 100 nF, so the cutoff stays put. Doubling R on its own doubles $RC$ and halves the cutoff, so the box reads `fc = 796 Hz`.

   </details>

5. The step 5 cell draws a Bode plot from the formulas alone, like F12 without the sliders. Fill in its three blanks: `fc`, then `mag`, which is $\lvert H\rvert$ at each frequency in `f`, and `phase_deg`, the phase in degrees. `f` is a numpy array of 400 frequencies, so one line of arithmetic on it works out a value for each of them. Then run the cell.

   You should see two lines printed, `cutoff fc = 1592 Hz` and `at 100000 Hz: -36.0 dB, -89.1°`, and a two-panel Bode plot in which the magnitude crosses the dotted −3 dB line and the phase crosses the dotted −45° line, both at the orange dashed $f_c$ line.

6. Pick your own values of `R` and `C` that give a cutoff between about 100 Hz and 10 kHz, so that the cutoff lands well inside the plot. Work out the cutoff you expect, and record it in the step 6 answer cell. Then change `R` and `C` in the step 5 cell, and run it again. In the written-answer cell under the question, write whether the printed cutoff matches your prediction, and whether the curves still cross the dotted lines at the orange line. Leave your values in the step 5 cell; the checker reads them from there.

   You should see the orange line move to your cutoff, with the −3 dB and −45° crossings still on it.

## Part 2: One Bode point in time (F13)

What does one point on the Bode curve do to a sine that goes through the filter?

1. Run the Part 2 cell, `bode_point()`, to open the marker explorer F13.

   ![F13](../assets/img/f13-bode-time.png)

   The figure above shows F13 at three settings at once, a decade below $f_c$, at $f_c$ and a decade above, with the Bode magnitude over the sines. The notebook shows one setting at a time, with the Bode magnitude on the left.

   You should see, on the left, the Bode magnitude of an RC low-pass with an orange vertical marker on it. F13 keeps R at 1 kΩ and C at 100 nF. On the right are the input sine (gray), with crests at 1 V, and the output sine (blue), both at the marker's frequency. Under them is one slider, log10(f). It sets $\log_{10} f$, so moving it up by 1 multiplies the frequency by 10. It starts at 3.20, as close to $\log_{10} f_c = 3.202$ as its steps of 0.02 allow, so the box in the bottom-left corner of the Bode plot reads `f = 1585 Hz` on its first line and `|H| = 0.709 (-3.0 dB)   phase = -45°` on its second.

2. With the slider at 3.20, measure the height of the blue output's crests on the right-hand plot, and record it. In the written-answer cell under the question, write how it compares with |H| in the box, and which crest comes first, the input's or the output's, and by about what fraction of a cycle.

3. Before you move the slider, use the formulas at the top of this page to predict $\lvert H\rvert$ and the phase a decade below $f_c$ ($f = f_c/10$) and a decade above it ($f = 10 f_c$), and record the four numbers. For the phase you need an arctangent in degrees: a calculator works, or type `-np.rad2deg(np.arctan(0.1))` into the answer cell, since numpy is loaded once the Part 1, step 5 cell has run. Then move the slider down by 1, to 2.20, which puts the marker a decade below where it started, and record |H| and the phase from the box. Do the same at 4.20, a decade above. In the written-answer cell under the question, write what the two sines look like at 2.20 and at 4.20, and whether the box agrees with your predictions.

   You should see the output almost on top of the input at 2.20, and a small output lagging the input by nearly a quarter of a cycle at 4.20.

4. The step 4 cell drives the filter with a 1 V sine at $f_c/10$, $f_c$ and $10 f_c$, and plots the input and the output at each. Fill in its two blanks, `gain` and `phase_rad`, with the same formulas as in Part 1, using `test_freq` in place of `f`. This time leave the phase in radians, because `np.sin` on the next line needs radians. Then run the cell.

   You should see three plots, one above the other, each with three periods of the input and the output, titled `159 Hz: gain = 0.995, phase = -5.7°`, `1592 Hz: gain = 0.707, phase = -45.0°` and `15915 Hz: gain = 0.100, phase = -84.3°`. They are close to the three points that F13 showed you at 2.20, 3.20 and 4.20. At 3.20 F13's marker sat at 1585 Hz rather than at $f_c$ = 1592 Hz, which is why its box read |H| = 0.709 where the middle title reads 0.707. Compare the titles with your predictions from step 3, and write what you find in the written-answer cell under the question.

## Part 3: A square wave through the RC (F14)

What does a low-pass do to a square wave, and which harmonics go first?

1. Run the Part 3 cell, `square_through_rc()`, to open the square-wave explorer F14.

   ![F14](../assets/img/f14-square-through-rc.png)

   The figure above shows F14 at three values of C at once, 50, 200 and 800 nF, with the harmonics under each. The notebook shows one value at a time, with the harmonics on the right.

   You should see a 200 Hz square wave (gray) on the left, going through an RC low-pass with R = 1 kΩ, and the filtered output (blue). The box in the top-left corner of the left-hand plot reads `fc = 796 Hz`. The stem plot on the right compares harmonics 1, 3, 5, 7 and 9 of the input (gray, round markers) and of the output (blue, square markers). Under the plots is one slider, C (nF), at 200.

2. Set C to 50 first, where every blue stem is nearly as tall as its gray one. C moves in steps of 10 nF. Then raise C, which lowers $f_c$, and compare the input and the output on both plots.

   You should see the edges of the output round off, and the blue stems for the high harmonics, 5, 7 and 9, lose a bigger share of their height than the stems for 1 and 3.

3. Next you'll set C to 800 nF, the right-hand end of the slider, which puts $f_c$ at 199 Hz, almost on the square's 200 Hz fundamental (harmonic 1). Use $\lvert H(f)\rvert$ to predict what fraction of harmonic 1 (200 Hz) and of harmonic 3 (600 Hz) gets through, and record both in the step 3 answer cell. Then set C to 800, and record the heights of the gray and the blue stems for harmonics 1 and 3 in the next answer cell.

   In the written-answer cell under the question, work out the ratio out / in for each harmonic from your readings, and compare them with your predictions.

4. The step 4 cell filters a 500 Hz square wave the way F14 does: it takes the wave's spectrum, multiplies the spectrum at each frequency by $H(f)$, and transforms back to a signal in time. It does this for three capacitors, 10 nF, 100 nF and 1000 nF. Before you touch it, work out $f_c$ for each of them with R = 1 kΩ, and record the three in the answer cell above it.

   Then fill in the two blanks in `rc_lowpass_filter`: `mag`, which is $\lvert H\rvert$ at each frequency in `freqs`, and `phase`, in radians. Run the cell.

   You should see three filtered versions of the dashed input square, labelled `C=10 nF (fc≈15915 Hz)`, `C=100 nF (fc≈1592 Hz)` and `C=1000 nF (fc≈159 Hz)`. The edges get softer with each step up in C, from nearly square at 10 nF to a small wave at 1000 nF that is close to a triangle, with curved ramps that meet in pointed tips.

   Why do the edges soften as C goes up? Write your answer in the written-answer cell under the question in the notebook, then compare it with the answer here.

   <details>
   <summary>Answer</summary>

   Raising C lowers $f_c$. A square wave is a pile of odd harmonics, and it's the high ones that make its edges sharp, so the lower $f_c$ goes, the more of those high harmonics the filter turns down and the rounder the edges get. At 1000 nF, $f_c$ = 159 Hz is below even the 500 Hz fundamental, so the output is small, and close to a triangle. [Filtering a beat](../guide/filtering-a-beat.md) has the same picture.

   </details>

## Part 4: Three filter shapes (F15)

How do low-pass, high-pass and band-pass shapes differ around the same $f_c$?

1. Run the Part 4 cell, `filter_types()`, to open the filter-type comparison F15.

   ![F15](../assets/img/f15-filter-types.png)

   You should see three curves against frequency on a log axis: the low-pass (blue), the high-pass (red) and the band-pass (green). An orange dashed line marks $f_c$, which the legend gives as `fc=1592 Hz`, and a dotted line marks −3 dB. Under the plot are the same two sliders as in F12, R (Ω) at 1000 and C (nF) at 100. The band-pass curve comes from the textbook formula with $Q = 1$; as [More filter shapes](../guide/more-filter-shapes.md) explains, a band-pass this sharp needs more than an R and a C.

2. Move R and C, and watch the three curves and the dashed line. Then put R back to 1000 and C back to 100.

   You should see all three curves move with $f_c$ and keep their shapes.

3. With R at 1000 and C at 100, read the two frequencies where the green band-pass curve crosses the dotted −3 dB line, one below $f_c$ and one above, and record them. The curve crosses the line at a shallow angle, so zoom in on a small rectangle around each crossing before you read it. In the written-answer cell under the question, write which side of $f_c$ each shape keeps, and answer this question there too: on the log axis, $f_c$ sits halfway between your two crossings, but is it halfway between them in hertz?

   <details>
   <summary>Answer</summary>

   No. With crossings at about 985 Hz and 2572 Hz, $f_c$ = 1592 Hz is 607 Hz above the lower one and 980 Hz below the upper one. It is the same factor from each, though: 1592/985 = 1.62 and 2572/1592 = 1.62. A log axis puts equal factors at equal distances, so $f_c$ looks halfway.

   </details>

4. The step 4 cell draws the three shapes from their formulas, written with $u = f/f_c$. The low-pass is $1/\sqrt{1+u^2}$, and the high-pass is the same with an extra $u$ on top, $u/\sqrt{1+u^2}$. At $f = f_c$, $u$ is 1. Before you fill in the cell's blanks, put $u = 1$ into both formulas and work out each value in dB, with $20 \log_{10}$ as in [Reading plots](../reference/reading-plots.md#db-conversion-table), and record them in the answer cell above it.

   Then fill in the two blanks, `u` and `highpass`, and run the cell. Its band-pass has $Q = 2$, where F15's has $Q = 1$.

   You should see the low-pass keep what's below the dashed `fc` line, the high-pass keep what's above it, and the band-pass peak on it. The low-pass and high-pass curves cross each other at −3 dB on the dashed line. In the written-answer cell under the question, write why they cross there, and how this band-pass differs from F15's.

## Part 5: Check your work

Do your code and your measurements give the results the lab's own code does?

1. Click **Restart** in the toolbar at the top of the notebook. When VS Code asks `Do you want to restart the Jupyter kernel? All variables will be lost.`, click **Restart**. Then click **Run All**. VS Code runs every cell from the top, ending with the check cell, and stops at the first cell that raises an error.

   You should see a number in `[ ]` at the bottom-left of every code cell. If the run stopped at a `BlankError` or another error, fix that cell and do this step again.

2. The last cell, `!python3 src/check.py`, runs the checker; the `!` runs the line as a terminal command. To run the checker again on its own, click the ▷ button to the left of that cell. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and doesn't change your file.

   It checks each code cell you filled in by what that code produces, so any code that gives the right result passes, and it compares each measurement with what the lab's code computes. How close a measurement has to be depends on where you read it:

   - A magnitude read off F12 has to be within 0.5 dB, and a phase within 2°. That's 2 to 3 pixels on the plot, so zoom in and put the pointer on the middle of the curve.
   - A frequency read off F15 has to be within 5%. On a log axis a pixel is the same fraction of the frequency everywhere, about 1.4% on F15, so 5% is 3 to 4 pixels.
   - A height read off F13's sines has to be within 5% or 0.05 V, and a stem's height on F14 within 5% or 0.02 V, whichever is more.
   - A number copied from a box has to match the box to within 1 Hz for a cutoff, 0.002 for |H| and 1° for a phase.

   Predictions only have to be filled in, except the one in Part 1, step 6, which has to be within 1% of the cutoff that the formula gives for your R and C, or within 1 Hz if that's more.

   You should see two lines about the run, then one line for each check, starting `PASS`, `FAIL` or `EMPTY`, and a last line starting `Result:`. `EMPTY` means an answer is still `None`, or that `R` and `C` in the Part 1, step 5 cell are still 1 kΩ and 100 nF. If a cell stopped with an error in the checker's run, an `ERROR` line that names the cell comes before the check lines, and the result is `FAIL`. The result is `PASS` only when there's no `ERROR` line and every other line is `PASS`. If any written-answer cell still says *Write your answer here.*, a line just above `Result:` says how many.

   If the notebook was already open when VS Code started, the output is in a box with its own scroll bar, scrolled to the end, so scroll up in the box to see the first lines.

   ![The checker's output in VS Code](../assets/img/vscode-lab-04-checker.png){fig-alt="The output of the check cell, !python3 src/check.py, in VS Code after Restart and Run All, scrolled so that all of it fits: two lines about the run, a PASS line for each check from Part 1, step 1 to Part 4, step 4, and the last line, Result: PASS (34 passed, 0 failed, 0 still empty). The breadcrumbs above the notebook toolbar end in Part 5: Check your work and !python3 src/check.py."}

3. For each `FAIL`, the message says where to look again. If the same answer fails a second time, the message adds a hint. Fix the answer and run the check cell again.

The worked answers are in the lab folder's `solutions` folder, in [`lab-04-solution.ipynb`](https://github.com/uoftasic/ad101/blob/main/labs/lab-04-rc-bode/solutions/lab-04-solution.ipynb), for after the lab.

## Finishing

You're done when the check cell prints `Result: PASS` (Part 5, step 2), and none of your written-answer cells still says *Write your answer here.*

When you've finished for the day, close VS Code: **File → Exit**, or **Code → Quit Visual Studio Code** on a Mac. To carry on later, open your workspace in its Dev Container again, open `lab-04.ipynb` as in [Open the notebook](#open-the-notebook), and click **Run All**: the notebook keeps its outputs, but the kernel starts with nothing in memory.

### Questions

1. Why does doubling R and halving C leave $f_c$ where it was? (Answered in Part 1, step 4.)
2. Why does raising C round off a square wave's edges? (Answered in Part 3, step 4.)
3. Why does $f_c$ look halfway between the band-pass's two −3 dB crossings on a log axis, when it isn't halfway in hertz? (Answered in Part 4, step 3.)

### Submit

Nothing to submit.

Keep your notebook anyway: Lab 05 filters a signal with the same method as your `rc_lowpass_filter` from Part 3.

Next on the [Course path](../index.md#course-path): do [Lab 05: Signal workshop](../labs/lab-05-signal-workshop-overview.md), where you synthesize, analyze and filter a signal with code of your own.
