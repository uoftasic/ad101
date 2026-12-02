# Lab 01: Signal explorer

You'll load AD101 into your workspace and work through the Lab 01 notebook in VS Code. In it you'll measure a sine's period, peak-to-peak and RMS off its plot, compare common waveform shapes, and turn a phase difference into a time delay. Along the way you'll predict numbers before you measure them, fill in a few lines of code, and check your work with the lab's checker.

Lab package: [`labs/lab-01-signal-explorer/`](https://github.com/uoftasic/ad101/tree/main/labs/lab-01-signal-explorer)

## Before you start

- Read [Getting started](../guide/getting-started.md) and Movement I: [What is a signal?](../guide/what-is-a-signal.md), [Pitch and loudness](../guide/pitch-and-loudness.md), [A family of waveforms](../guide/a-family-of-waveforms.md) and [Two voices in time](../guide/two-voices-in-time.md).
- Keep this page open in your browser beside VS Code while you work in the notebook. Keep [Reading plots](../reference/reading-plots.md) open too, as a cheat sheet.

Time: about 1.5 hours.

### How the notebook works

This lab runs in a Jupyter notebook, `lab-01.ipynb`, which you open in VS Code. The notebook is one file that holds the lab's code, its plots and your answers. Engineers and scientists use notebooks a lot, so the lab is also a chance to get used to one.

A notebook is a column of cells. Text cells explain a step, and code cells hold Python that you run.

- To run a code cell, click in it and press **Shift+Enter**, or click the ▷ button to its left. Its output (a plot, a printed line, or an explorer: a plot with sliders) appears under it, and Shift+Enter also moves you on to the next cell. When the cell has run, a number in square brackets, such as `[1]`, appears at its bottom-left. The numbers show the order the cells ran in.
- A `___` in a code cell, with a `# TODO:` comment on the same line saying what goes there, is a blank for you to fill in. A cell with a blank left in it stops with a `BlankError` that names the line, for example `BlankError: Line 5 of this cell has a blank (___) to fill in:`.
- A cell that starts with `# Your answer` is where you record a number. Replace each `None` with the number, in the unit the comment gives, and run the cell. The checker in Part 6 needs a number in every answer cell, predictions included, so fill each prediction in before you measure. Any number counts for a prediction, except in Part 3, step 5, where the checker compares your predictions with the formulas.
- A cell that says *Write your answer here.* is for a sentence or two. Double-click it, replace that line with your answer, and press Shift+Enter.

The **kernel** is the Python process that runs your cells. It remembers everything from the cells you've run, in the order you ran them. If you've edited a cell above, or run cells out of order, click **Restart** and then **Run All** in the toolbar at the top of the notebook before you read your results, as in Part 6, step 1.

The notebook is a file in the lab folder, under `/foss/designs`, which is your `workspace` folder on your laptop, as IC101's [The workbench in VS Code](https://uoftasic.com/ic101/guide/workbench.html#your-files-on-your-laptop-and-in-the-container) explains. VS Code saves your changes to that file about a second after you stop typing, so there's nothing to copy anywhere else, and the notebook survives a rebuild of the container.

## Part 1: Load the course and open the notebook

If you haven't set up the workbench, do [IC101 Lab 03](https://uoftasic.com/ic101/labs/lab-03-launch-the-workbench-overview.html) first.

1. Open your `workspace` folder in VS Code in its Dev Container, as in [IC101 Lab 03, Part 2](https://uoftasic.com/ic101/labs/lab-03-launch-the-workbench-overview.html#part-2-open-the-workspace-in-its-dev-container).

   You should see **Dev Container: UofT ASIC Workbench** in the bottom-left corner of the window.

2. In the Explorer on the left, open the `modules` folder.

   If it has no `ad101` folder, choose **Terminal → New Terminal** and add AD101:

   ```bash
   mod add ad101
   ```

   This clones github.com/uoftasic/ad101 into `modules/ad101`. You should see `cwd: /foss/designs/modules/ad101` as the last line, and `ad101` under `modules` in the Explorer.

   If it already has an `ad101` folder, you added AD101 earlier, and your copy may be older than these labs. Bring it up to date in a terminal (**Terminal → New Terminal**):

   ```bash
   mod ad101
   git pull
   ```

   `mod ad101` takes the terminal to the course's folder, `modules/ad101`, and `git pull` brings in the newest version of the course. You should see `Already up to date.`, or `Updating` and `Fast-forward` followed by a list of the files that changed.

   If `git pull` stops with `error: Your local changes to the following files would be overwritten by merge:` and lists `labs/lab-05-signal-workshop/src/workshop.py`, you started the earlier version of Lab 05, in which you filled in that file. Keep your version under another name, put back the course's version, and pull again:

   ```bash
   mv labs/lab-05-signal-workshop/src/workshop.py labs/lab-05-signal-workshop/src/workshop-mine.py
   git checkout -- labs/lab-05-signal-workshop/src/workshop.py
   git pull
   ```

   You should see `Updating` and `Fast-forward` this time. If `git pull` lists any other file, do the same with that file.

3. Check the Python environment, including the numpy and matplotlib versions. In a VS Code terminal (**Terminal → New Terminal** if none is open), go to the course's folder with `mod ad101`, and run `check_env.py`:

   ```bash
   mod ad101
   python3 scripts/check_env.py
   ```

   You should see:

   ```text
   === AD101 environment check ===
   Python: 3.12.3  (/usr/bin/python3)
   OK   numpy 2.5.2
   OK   matplotlib 3.11.1
   OK   matplotlib backend: qtagg
   OK   interactive GUI backend available
   OK   adsig smoke: peak ≈ 100 Hz (expect ~100)

   === All checks passed ===
   ```

   We checked the outputs in Labs 01–05 with these numpy and matplotlib versions, in the IIC-OSIC-TOOLS 2026.08 image that the workbench runs. If your versions differ and a number disagrees with these pages, the difference may come from the version rather than from your code. `adsig` is the course's small signal library, in `labs/common/`, and the explorers use it, so the `adsig smoke` line checks that it works.

   If `check_env.py` prints `FAIL numpy` or `FAIL matplotlib`, run `pip install --user numpy matplotlib` in the same terminal, then run `check_env.py` again. The packages are installed inside the container rather than in your `workspace` folder, so you'll have to repeat the install after a rebuild of the container. For anything else about VS Code, Docker or `mod`, see IC101's [Troubleshooting](https://uoftasic.com/ic101/reference/troubleshooting.html) page.

4. In the Explorer, open `modules`, then `ad101`, `labs` and `lab-01-signal-explorer`, and click `lab-01.ipynb`.

   You should see the notebook open in a tab, with a toolbar along its top that starts with **Code**, **Markdown** and **Run All**, and ends with **Python 3.12.3** at the right. That's the Python that runs your cells.

5. Click in the code cell under Setup and press Shift+Enter.

   You should see `[1]` at the bottom-left of the cell, next to a ✓ and the time the cell took, and no output under it. If you ever click **Restart** on its own, run this cell again before any other.

## Part 2: Plot your first signal

What does the pair of arrays from [What is a signal?](../guide/what-is-a-signal.md) look like as a plot?

1. In the Part 2, step 1 answer cell, predict how many full cycles of a 440 Hz sine fit in a 50 ms window, and run the cell.

2. The step 2 cell is the pair of arrays from [What is a signal?](../guide/what-is-a-signal.md), plus four lines that plot them. Fill in the blank in the `t` line: the time from one sample to the next, in seconds, at 10,000 samples per second. Then run the cell.

   You should see a plot under the cell: a sine from 0 to 50 ms, swinging between −1 V and 1 V. If you run the cell before you fill in the blank, it stops with a `BlankError` instead; fill in the blank and run it again.

3. Measure the signal on the plot. Every plot in the notebook has the same tools:

   - Move the pointer over the plot, and its position appears under the plot as `(x, y) = (…, …)`: x is the time in ms and y the voltage in V.
   - While the pointer is over the plot, a column of buttons shows on its left. To zoom in, click the square button, then drag a box over the part you want to see. The house button at the top takes you back to the whole plot.
   - To read a time, put the pointer on the feature (a crest, or the edge of a pulse) and read x. Zoom in first if the feature is narrow.

   Then fill in the step 3 answer cell: the time from one crest to the next, in milliseconds, and the number of full cycles from 0 to 50 ms.

4. Answer the question under the answer cell: does your count agree with your prediction?

## Part 3: Measure a sine (F1)

How does each of a sine's four knobs (amplitude, frequency, phase and DC offset) change its period, peak-to-peak and RMS?

1. Run the Part 3 cell, `sine_explorer()`, to open the sine explorer F1.

   ![F1 in VS Code](../assets/img/vscode-lab-01-sine-explorer.png){fig-alt="VS Code with lab-01.ipynb open. Under the sine_explorer() cell is the F1 plot of a sine against time in ms, with a readout box in its top-left corner reading T = 10.00 ms, f = 100 Hz, pk-pk = 2.00 V and RMS = 0.707 V, a dashed vertical line at 10 ms, and a column of plot buttons on its left. Under the plot are four sliders: Amplitude at 1.00, Freq (Hz) at 100, Phase (°) at 0 and DC offset at 0.00."}

   You should see a plot with a box of readouts in its top-left corner and a dashed vertical line, and four sliders under it: Amplitude, Freq (Hz), Phase (°) and DC offset. They start at amplitude 1, 100 Hz, phase 0° and DC offset 0. The dashed line marks one period, and the box shows the period T, the frequency f, the peak-to-peak and the RMS.

   To set a slider to an exact value, drag it until the number to its right reads that value. Freq moves in steps of 5 Hz, Phase in steps of 5°, and Amplitude and DC offset in steps of 0.05.

2. With every slider at its starting value, measure the period (crest to crest) and the peak-to-peak (from the lowest point to the highest) on the plot, and read the RMS from the box. Record the three numbers in the step 2 answer cell. Then, in the cell under it, write whether your two plot measurements agree with T and pk-pk in the box.

3. Move the sliders one at a time, and put each one back to its starting value before you move the next. First predict what each will do: in the answer cell, work out the period with Freq at 200 Hz from $T = 1/f$, and the RMS with Amplitude at 2 from $\mathrm{RMS} = A/\sqrt{2}$. For Phase and DC offset you'll have to make a guess, which goes in the cell below.

   Then move each slider, with the others at their starting values, and record these four readings in the next answer cell:

   - the period with Freq at 200 Hz, measured on the plot
   - the RMS with Amplitude at 2, from the box
   - the pk-pk and the RMS with DC offset at 0.5, both from the box

   In the cell after it, write down what each slider did and whether your predictions held.

   Why does RMS go up when you add DC, while pk-pk stays the same?

   <details>
   <summary>Answer</summary>

   RMS is the square root of the mean of $v^2$ over the window. A DC offset shifts every sample by the same amount, which changes every $v^2$, so the offset shows up in the RMS. Peak-to-peak is the maximum minus the minimum, and because the shift moves both of them by the same amount, it cancels out of the difference.

   </details>

4. The step 4 cell builds a sine with A = 1.5 V and f = 220 Hz, computes its period from $T = 1/f$, and measures its peak-to-peak and RMS from the samples in the array, rather than off a plot by eye. Before you touch it, use $T = 1/f$, peak-to-peak $= 2A$ and $\mathrm{RMS} = A/\sqrt{2}$ to predict what it will print, and record your predictions in the answer cell above it.

   Then fill in the cell's three blanks, `period_s`, `peak_to_peak` and `rms`, and run it.

   You should see a line starting `T =` printed under the cell, and a plot with an orange dashed line at one period. In the cell under the plot, write whether the printout agrees with your predictions.

5. Pick your own values of `A` and `f`. Work out the T, pk-pk and RMS you expect and record them in the step 5 answer cell. Then change the two values in the step 4 cell, run it again, and compare the printout with your predictions. Leave your values in the cell; the checker reads them from there.

   If a number is off in its last digit, why?

   <details>
   <summary>Answer</summary>

   The cell measures the sampled array rather than evaluating the formulas, and a finite set of samples doesn't always match them exactly. If $f \times 0.05$ s isn't a whole number, the 50 ms window ends partway through a cycle and RMS comes out slightly off; for example, A = 1, f = 333 Hz prints `RMS = 0.705 V`. If no sample lands exactly on a peak, pk-pk comes out a little short; A = 2, f = 200 Hz prints `pk-pk = 3.99 V`.

   </details>

## Part 4: Compare waveform shapes (F2)

How do square, triangle, pulse and noise differ from a sine, and what does the duty cycle change?

1. Run the Part 4 cell, `signal_zoo()`, to open the signal zoo F2.

   ![F2](../assets/img/f02-signal-zoo.png)

   The figure above shows all five shapes at once. The explorer shows one shape at a time, with the list of shapes and the sliders.

   You should see the five shapes (sine, square, triangle, pulse and noise) listed to the left of the plot, and two sliders under it: Duty, which starts at 0.25, and Amplitude.

2. Click through the five shapes. Then pick pulse, leave Duty at 0.25, and measure one pulse on the plot: how long it stays high, and the time from the start of one pulse to the start of the next. Record both in the answer cell, and sweep the Duty slider to compare 0.25 with 0.5. In the cell below, write which shape never repeats, what fraction of each period the pulse is on, and how that fraction compares with the Duty slider.

3. The step 3 cell builds a sine, which it doesn't plot, and then square, pulse and triangle waves from the same time array `t`, using a `phase` variable that counts from 0 to 1 once per cycle. It also adds a noise trace. Look at how the `square` line uses `phase`, then fill in the blank in the `pulse` line so the pulse is on for the first `duty` of each cycle, and run the cell.

   You should see four stacked plots, square, pulse, triangle and noise, over a 20 ms window.

4. Change `duty` to `0.5`, then to `0.75`, re-running the cell each time, and write down what `duty` controls. That number is the pulse's duty cycle, and you'll meet it again in [Rhythm and duty cycle](../guide/rhythm-and-duty-cycle.md).

## Part 5: Turn phase into delay (F3)

How long is a phase difference in milliseconds, and what does it do to the sum of two equal sines?

1. Run the Part 5 cell, `two_signal_comparator()`, to open the two-signal comparator F3.

   ![F3](../assets/img/f03-two-signal.png)

   The figure above shows F3 at 90°, without its box of readouts or its sliders.

   You should see three traces, signal A in blue, signal B in red and their sum A+B in green, with a legend in the top-right corner and a box of readouts in the top-left. Under the plot are two sliders, Phase Δ (°) and Freq (Hz).

   The explorer starts at Phase Δ = 60° and 100 Hz. The Phase Δ slider sets the phase difference $\phi$ between the two signals, which the readout labels Δφ. Signal A is $\sin(2\pi f t)$ and signal B is $\sin(2\pi f t + \phi)$, so B is offset from A in time by $t_{\mathrm{delay}} = \frac{\phi}{360^\circ}\,T$. With a positive $\phi$, B runs ahead of A by $t_{\mathrm{delay}}$, and the box shows that time as `delay`.

2. Before you move anything, use the formula to predict the delay for a 90° phase difference at 100 Hz, and record it in the answer cell.

3. Set Phase Δ to 90°. Measure the delay on the plot, from a crest of signal B to the next crest of signal A, and record it. Compare it with your prediction and with the delay in the box.

4. Sweep Phase Δ from 0° to 180° and watch the green sum A+B. Record how high the sum reaches at 0° and at 180°, and write down what happens to the sum in between.

5. In the step 5 cell you plot the two signals and their sum yourself, as two voices. Fill in its two blanks: the phase in radians, because `np.sin` works in radians, and the delay, from the formula you used in step 2. Then run it.

   You should see a line starting `delay =` printed under the cell, and a plot of voice A, voice B and A + B.

6. Predict the delays for phase differences of 0°, 60°, 180° and 360° at 100 Hz, and record all four. The step 6 cell is a loop that works out the delay for each of those four phases; fill in its blank with the same formula, run it, and compare the four printed delays with your predictions.

7. In the step 5 cell, set `phase_deg` to `180` and run it again, then do the same with `360`, and look at the `A + B` trace each time.

   Why is the sum flat at 180°, and why does 360° look the same as 0°?

   <details>
   <summary>Answer</summary>

   At 180°, B is offset from A by half a period, 5 ms at 100 Hz, so B is at its lowest point whenever A is at its highest. In other words B is $-A$, so the two cancel. At 360°, the offset is a whole period, 10 ms, and a sine shifted by one full period lands back on itself, so B is A again and the two reinforce each other as they do at 0°.

   </details>

## Part 6: Check your work

Do your code and your measurements give the results the lab's own code does?

1. Click **Restart** in the toolbar at the top of the notebook. When VS Code asks `Do you want to restart the Jupyter kernel? All variables will be lost.`, click **Restart**. Then click **Run All**. VS Code runs every cell from the top, ending with the check cell, and stops at the first cell that raises an error.

   You should see a number in `[ ]` at the bottom-left of every code cell. If the run stopped at a `BlankError` or another error, fix that cell and do this step again.

2. The last cell, `!python3 src/check.py`, runs the checker; the `!` runs the line as a terminal command. To run the checker again on its own, click the ▷ button to the left of that cell. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and doesn't change your file.

   It checks each code cell you filled in by what that code produces, so any code that gives the right result passes, and it compares each measurement with what the lab's code computes. A reading off a plot passes if it's within 5%, or within 0.15 ms or 0.05 V if that's more, because that's about as close as you can read a plot by eye. A number read off the box has to match it to within its last printed digit. Predictions only have to be filled in, except the Part 3, step 5 ones, which have to match the formulas to within about 1%.

   You should see two lines about the run, then one line for each check, starting `PASS`, `FAIL` or `EMPTY`, and a last line starting `Result:`. `EMPTY` means an answer is still `None`. If a cell stopped with an error in the checker's run, an `ERROR` line that names the cell comes before the check lines, and the result is `FAIL`. The result is `PASS` only when there's no `ERROR` line and every other line is `PASS`. If any of your written-answer cells still says *Write your answer here.*, a line just before the result says how many.

   If the notebook was already open when VS Code started, the output is in a box with its own scroll bar, scrolled to the end, so scroll up in the box to see the first lines.

   ![The checker's output in VS Code](../assets/img/vscode-lab-01-checker.png){fig-alt="The check cell, !python3 src/check.py, in VS Code after Restart and Run All, with its whole output under it: two lines about the run, a PASS line for each check from Part 2, step 1 to Part 5, step 6, and the last line, Result: PASS (31 passed, 0 failed, 0 still empty)."}

3. For each `FAIL`, the message says where to look again. If the same answer fails a second time, the message adds a hint. Fix the answer and run the check cell again.

The worked answers are in the lab folder's `solutions` folder, in [`lab-01-solution.ipynb`](https://github.com/uoftasic/ad101/blob/main/labs/lab-01-signal-explorer/solutions/lab-01-solution.ipynb), for after the lab.

## Finishing

You're done when the check cell prints `Result: PASS` (Part 6, step 2), and none of your written-answer cells still says *Write your answer here.*

When you've finished for the day, close VS Code: **File → Exit**, or **Code → Quit Visual Studio Code** on a Mac. To carry on later, open your workspace in its Dev Container again, open `lab-01.ipynb` as in Part 1, step 4, and click **Run All**: the notebook keeps its outputs, but the kernel starts with nothing in memory.

### Questions

1. Why does RMS go up with a DC offset while peak-to-peak stays the same? (Answered in Part 3, step 3.)
2. Why does the sum of two equal sines cancel at 180°, and come back at 360°? (Answered in Part 5, step 7.)

### Submit

Nothing to submit.

Keep your notebook anyway, because Lab 05 asks you to write the same kinds of pieces again and put them together into one program.

Next on the [Course path](../index.md#course-path): read Movement II, [Adding signals](../guide/adding-signals.md), [Timbre and harmonics](../guide/timbre-and-harmonics.md) and [Rhythm and duty cycle](../guide/rhythm-and-duty-cycle.md), then do [Lab 02: Harmonic builder](../labs/lab-02-harmonic-builder-overview.md).
