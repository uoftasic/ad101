# Lab 05: Signal workshop

You'll write a small signal-analysis program yourself, one function at a time, in the Lab 05 notebook. It builds a chord out of harmonic-rich notes, plots its waveform and its spectrum, filters it with an RC low-pass and saves it as WAV files. Then you'll listen to the chord before and after the filter, and hear the filter change its timbre without changing its pitch.

This lab has no sliders. In each part you write a function in the notebook and then use it on the chord, so by the end the notebook holds the whole program.

Lab package: [`labs/lab-05-signal-workshop/`](https://github.com/uoftasic/ad101/tree/main/labs/lab-05-signal-workshop)

## Before you start

- Finish Labs 01–04 first, because this lab puts their pieces together: the chord from Lab 02, the spectrum from Lab 03 and the RC low-pass from Lab 04.
- Read all four movements, [What is a signal?](../guide/what-is-a-signal.md) through [More filter shapes](../guide/more-filter-shapes.md).
- Keep this page open in your browser beside VS Code while you work in the notebook. Keep [Music and signals](../reference/music-and-signals.md) open too, for its table of note frequencies.
- Have headphones or speakers for your laptop, for Part 4.

The notebook works as Lab 01's does, and Lab 01's [How the notebook works](lab-01-signal-explorer-overview.md#how-the-notebook-works) explains its cells, blanks, answer cells and kernel. The part and step numbers there are Lab 01's: in this lab the checker is in Part 5, and the answers it compares with formulas are in Part 3, steps 1 and 2. Part 1, step 1 explains what's new in this lab: writing a function in a cell.

Time: about 1.5 hours.

### Open the notebook

1. With your `workspace` open in VS Code in its Dev Container, as in [Lab 01, Part 1](lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook), open `modules` in the Explorer on the left, then `ad101`, `labs` and `lab-05-signal-workshop`, and click `lab-05.ipynb`. If there's no `lab-05.ipynb`, your copy of AD101 is older than this lab: update it as in [Lab 01, Part 1, step 2](lab-01-signal-explorer-overview.md#part-1-load-the-course-and-open-the-notebook).

   You should see the notebook open in a tab, with a toolbar along its top that starts with **Code**, **Markdown** and **Run All**, and ends with **Python 3.12.3** at the right.

2. Click in the code cell under Setup and press Shift+Enter.

   You should see `[1]` at the bottom-left of the cell, next to a ✓ and the time the cell took, and no output under it. If you ever click **Restart** on its own, run this cell again before any other.

## Part 1: Build and plot the chord

How do you turn three notes into one harmonic-rich chord, and plot it?

1. The step 1 cell holds the first of the six functions you'll write. A Python function starts with a `def` line: `def`, the function's name, its parameters in brackets, and a colon. The lines indented under it are its body, which runs each time something calls the function, and `return` hands back its result. The text in triple quotes under the `def` line is the function's docstring, which says what it does.

   Running a cell that holds a `def` defines the function, and the lines under the function in the same cell then call it. The kernel keeps the last definition you ran, and later cells call that one, so after you change a function, run its cell again, then the cells after it. If a blank is still in the function, the cell stops with a `BlankError` that names the line, as in Lab 01.

   Fill in the two blanks in `synthesize_chord()`:

   - Each note has the odd harmonics 1, 3, 5, 7 and 9. Harmonic $n$ of a note at $f$ Hz is a sine at $n f$ Hz with an amplitude of $4/(n\pi)$, the recipe of the square wave you built from sines in Lab 02. Write π as `np.pi`.
   - The chord is the sum of the notes divided by the number of notes, which keeps it near ±1 V rather than ±3 V. `len(notes_hz)` is the number of notes.

   The lines under the function set `fs` to 20,000 samples per second, make `t`, 2.5 s of times, and build the chord of C4, E4 and G4, at 261.6, 329.6 and 392.0 Hz. It's the chord from Lab 02, Part 1, except that each note now has harmonics, and those give the filter in Part 3 something to change. Run the cell.

   You should see `chord has 50000 samples, from -1.17 V to 1.17 V` under the cell.

2. Fill in the two blanks in the step 2 cell: in `plot_waveform()`, the times in `t` in milliseconds, and under it, how many samples 20 ms holds at `fs` samples per second. `t[:n_20ms]` is a slice: the first `n_20ms` values of `t`. The number in a slice has to be a whole number of the type `int`, and multiplying by a decimal such as 0.02 gives a `float` even when the result is whole, so wrap your expression in `int()`. Then run the cell.

   You should see a plot of the first 20 ms of the chord, a wiggle that never settles into a clean sine, because each note brings five harmonics. Under it, the cell prints `The line runs from x = 0.00 to 19.95, and from y = -1.10 to 1.16`. The cell's last lines read the data back from the plot, so x is the times your function plotted, in ms.

## Part 2: Compute and plot the spectrum

How do you get from the chord's samples to its spectrum, and what does the spectrum show?

1. Before you compute the chord's spectrum, predict how many peaks it will have, and the frequency of the peak furthest to the right. Record both in the step 1 answer cell. Any number counts here.

2. Fill in the two blanks in `compute_spectrum()`:

   - In the `freqs` line, `np.fft.rfftfreq`'s `d`: the time from one sample to the next, in seconds.
   - In the `mag` line, the size of each bin of `np.fft.rfft(v)`, which is `np.abs` of it, as in Lab 03. The line then multiplies by 2 and divides by the number of samples, so that a sine with an amplitude of A volts makes a peak A high. You can take `v`'s mean off first, as Lab 03 did, or leave it on: the checker skips the bin at 0 Hz.

   Then run the cell. It tries your function on a test tone, a 1000 Hz sine with an amplitude of 0.5 V, before you use it on the chord.

   You should see `The tallest peak is 0.500 V at 1000.0 Hz`. If the number has a `j` in it, `mag` still holds complex numbers: take `np.abs` of the bins.

3. Fill in the blank in `plot_spectrum()`: `mag` in dB, which is 20 times its $\log_{10}$, as in [The FFT as an equalizer](../guide/the-fft-as-an-equalizer.md). Use `np.log10`. Then run the cell, which computes the chord's spectrum with your `compute_spectrum()` and plots it.

   You should see a plot of thin peaks between 0 and 4000 Hz, each a single line rising from below the bottom of the plot, and under it `The line has 25001 points, from x = 0 to 10000, and its highest point is y = -7.4`. The three tallest peaks, the three notes' fundamentals, all reach about −7.4 dB. The spectrum runs up to 10,000 Hz, half of `fs`, as [Sampling fast enough](../guide/sampling-fast-enough.md) explains, but the plot shows only the part up to 4000 Hz, where the chord's peaks are.

   The peaks are single lines because 2.5 s holds a whole number of cycles of every harmonic, so each one lands exactly on one bin of the FFT.

4. Count the peaks on the plot, and read the frequency of the peak furthest to the right. Each plot in the notebook has the same tools as in Lab 01:

   - Move the pointer over the plot, and its position appears under the plot as `(x, y) = (…, …)`. On a spectrum, x is the frequency in Hz and y the height in dB.
   - While the pointer is over the plot, a column of buttons shows on its left. To zoom in, click the square button, then drag a box over the part you want to see. The house button at the top takes you back to the whole plot.

   Zoom in on a few hundred hertz at a time to count, because some peaks stand close together. Record the count and the frequency in the step 4 answer cell. Then answer the question under it: does your count agree with your prediction, and which of the peaks belong to G4?

## Part 3: Filter the chord

What does an RC low-pass do to the chord's spectrum?

To filter a signal in the frequency domain, you transform it, multiply it by the filter's response $H(f)$, and transform it back. For the RC low-pass:

$$
H(f) = \frac{1}{\sqrt{1+(f/f_c)^2}}\,e^{-j\arctan(f/f_c)}
\qquad
f_c = \frac{1}{2\pi RC}
$$

The first factor is the magnitude, and the exponential carries the phase: the same two curves as the Bode plot in Lab 04. $j$ is the imaginary unit ($j^2 = -1$; electrical engineers write $j$ instead of $i$), and Python writes it `1j`. You don't need to work with complex numbers by hand here, because numpy does the arithmetic once you've built `H`.

1. The filter in this part has R = 1 kΩ and C = 150 nF. Work out its cutoff frequency $f_c$ from the formula, and record it in the step 1 answer cell.

2. Work out the filter's gain in dB at G4's fundamental, 392 Hz, and at G4's 9th harmonic, 3528 Hz. The magnitude is $|H| = 1/\sqrt{1+(f/f_c)^2}$, and the gain in dB is $20\log_{10}|H|$. Both gains come out negative, because $|H|$ is below 1 at every frequency above 0. Record both in the step 2 answer cell. The checker compares these two numbers, and $f_c$, with the formulas.

3. Fill in the four blanks in `apply_lowpass()`. It uses the same method as `rc_lowpass_filter`, the function you completed in the Part 3, step 4 cell of the Lab 04 notebook:

   - `fc`, the cutoff frequency, from `R` and `C`. Work it out here with `np.pi`, rather than typing in your answer from step 1, because the checker compares the result with the exact one.
   - `mag`, which is $|H|$ at each frequency in `f`.
   - `phase`, which is $-\arctan(f/f_c)$ at each frequency in `f`, in radians. Use `np.arctan`.
   - In the `return` line, the output's spectrum, which is `V` times `H`. `np.fft.irfft` turns it back into samples.

   The lines under the function set `R` and `C` and filter the chord. Run the cell.

   You should see `filtered runs from -1.06 V to 1.04 V, and chord from -1.17 V to 1.17 V`.

4. Run the step 4 cell, which plots the chord's spectrum before and after the filter with your `compute_spectrum()` and `plot_spectrum()`.

   You should see two plots, one above the other. The three tallest peaks, the fundamentals, are about as tall after the filter as before. The peaks at higher frequencies are lower after the filter, and the higher a peak's frequency, the further it has dropped.

5. On both plots, read the height of the peak at 3528 Hz. The peak is a thin line, so zoom in on a small box around its top end, put the pointer on the tip, and read y. Record both heights in the step 5 answer cell, then answer the question under it.

   How far did the 3528 Hz peak drop, in dB? How does that compare with the gain at 3528 Hz that you worked out in step 2, and why?

   <details>
   <summary>Answer</summary>

   It drops by about 10.8 dB, and the gain at 3528 Hz is −10.81 dB. The filter multiplies each sine in the chord by $|H|$ at that sine's frequency, and on a dB scale, multiplying by $|H|$ adds $20\log_{10}|H|$, which is the gain. So every peak moves down by the filter's gain at its own frequency: about 0.56 dB at 392 Hz, and 10.8 dB at 3528 Hz.

   </details>

## Part 4: Export and listen

Can you hear what the filter did?

1. A WAV file stores sound as a list of samples, and a header that says, among other things, how many samples there are each second. Here each sample is a 16-bit whole number, from −32768 to 32767. Fill in the two blanks in `export_wav()`:

   - `scaled`: `v` divided by its largest absolute value, so that it runs from −1 to 1. Use `np.abs` and `np.max`.
   - The number that scales −1 to 1 up to full scale: the largest positive number a 16-bit sample holds. A bigger number would push a sample at +1 past the top of the range, where it wraps round to the most negative value.

   The rest of the function turns the scaled samples into 16-bit whole numbers (`.astype(np.int16)`) and writes the file with Python's `wave` module: one channel (mono), 2 bytes, or 16 bits, for each sample, and `fs` samples per second. `with` opens the file and closes it at the end of the block under it. The lines under the function save the chord as `results/chord-unfiltered.wav` and the filtered chord as `results/chord-filtered.wav`, and then read the filtered file back, as a check. Run the cell.

   You should see `results/chord-filtered.wav: 50000 samples at 20000 samples per second, from -32767 to 32257`: 2.5 s of sound, with its biggest sample, the most negative one here, at full scale. The two files are in the lab folder's `results` folder in the Explorer, and on your laptop in your `workspace` folder, under `modules/ad101/labs/lab-05-signal-workshop/results/`, so any media player can play them too.

2. Turn your volume down: both files are as loud as a WAV file can be. Then run the step 2 cell. It uses IPython's `Audio` to put a player for each file under the cell.

   ![The two players in VS Code](../assets/img/vscode-lab-05-audio.png){fig-alt="VS Code with lab-05.ipynb open, and the Explorer on the left open at modules, ad101, labs, lab-05-signal-workshop. At the top of the view is the end of the Part 4, step 1 cell and its printout, results/chord-filtered.wav: 50000 samples at 20000 samples per second, from -32767 to 32257. Under it is the line Step 2. Turn your volume down, run this cell, then play each chord with the ▶ button on its player, and the Part 4, step 2 cell, which prints Before the filter: and After the filter: and shows Audio(filename=before_wav) and Audio(filename=after_wav). Under the cell, each of the two printed lines has an audio player under it, with a play button, the time 0:00 / 0:02, a progress bar, a volume button and a menu button."}

   You should see two players, under `Before the filter:` and `After the filter:`. Each shows `0:00 / 0:02`, because it rounds the 2.5 s down. Click the ▶ button on each player to play it. VS Code plays the sound on your laptop.

3. Listen to both chords, more than once. `export_wav()` scaled each file to full scale on its own, so the two are about as loud as each other, and what differs is how they sound. Under step 3 in the notebook, write what the filter changed in the sound and what it left the same.

   You should hear the same notes in both. The filtered chord sounds duller and more muffled, but its pitch is the same.

   Then answer the second question in the same cell: why does the filter change the chord's timbre but not its pitch?

   <details>
   <summary>Answer</summary>

   Pitch is set by the fundamentals, 261.6, 329.6 and 392.0 Hz, all well below $f_c$ = 1061 Hz, so they come through almost unchanged: the gain at 392 Hz is only −0.56 dB, which is why the three tallest peaks hardly moved in Part 3. Timbre is the recipe of harmonics on top of each note, and the low-pass turns the high ones down, G4's 9th harmonic by 10.8 dB.

   </details>

## Part 5: Check your work

Do your functions and your measurements give the results the lab's own code does?

1. Click **Restart** in the toolbar at the top of the notebook. When VS Code asks `Do you want to restart the Jupyter kernel? All variables will be lost.`, click **Restart**. Then click **Run All**. VS Code runs every cell from the top and ends with the check cell, unless a cell stops with an error, in which case it stops there.

   You should see a number in `[ ]` at the bottom-left of every code cell. If the run stopped at a `BlankError` or another error, fix that cell and do this step again.

2. The last cell, `!python3 src/check.py`, runs the checker; the `!` runs the line as a terminal command. To run the checker again on its own, click the ▷ button to the left of that cell. The checker reads the saved notebook, runs a copy of it from the top in a fresh kernel, and doesn't change your file, though its run saves the two WAV files in `results` again.

   It checks each function you wrote by what the function makes from the inputs in its cell: it works out the right result from the same inputs with the lab's own code, and compares the two, so any code that gives the right result passes. The comparison is close to exact, so use `np.pi` and the values in the cell rather than rounded numbers. For `plot_waveform()` and `plot_spectrum()`, it checks the data that their cells read back from the plot. It compares each number you recorded with what the lab's code computes:

   - The peak count in Part 2, step 4 has to be exact.
   - A frequency read off a plot passes if it's within 5%, and a height in dB if it's within 5% or 0.5 dB, whichever is more.
   - $f_c$ and the two gains, from Part 3, steps 1 and 2, have to match the formulas to within 1%, or 0.05 dB for a gain if that's more.
   - The predictions in Part 2, step 1 only have to be filled in.

   You should see two lines about the run, then one line for each check, starting `PASS`, `FAIL` or `EMPTY` and then its step, and a last line starting `Result:`. `EMPTY` means an answer is still `None`, and a line before `Result:` counts any written answers that still say *Write your answer here.* If a cell stopped with an error in the checker's run, an `ERROR` line that names the cell comes before the others, and the result is `FAIL`. Each part uses what the cells before it made, so one cell that stops can make later cells stop too. Fix the cell in the first `ERROR` line first, and run the checker again: a later line such as `needs the Part 1, step 1 cell to run without an error first` goes away with it. The result is `PASS` only when there's no `ERROR` line and every other line is `PASS`.

   If the notebook was already open when VS Code started, the output is in a box with its own scroll bar, scrolled to the end, so scroll up in the box to see the first lines.

   ![The checker's output in VS Code](../assets/img/vscode-lab-05-checker.png){fig-alt="VS Code with lab-05.ipynb open after Restart and Run All, scrolled to the end of the notebook. At the top are the last lines of the written answer under Part 4, step 3, then the heading Part 5: Check your work and the text under it. Under them is the check cell, !python3 src/check.py, with its whole output: two lines about the run, a PASS line for each check from Part 1, step 1 to Part 4, step 1, and the last line, Result: PASS (15 passed, 0 failed, 0 still empty). The breadcrumbs above the notebook toolbar end in Part 5: Check your work and the check cell, !python3 src/check.py, cut off."}

3. For each `FAIL`, the message says what's wrong or where to look again. If the same check fails a second time, the message adds a hint. Fix the answer or the code, and run the check cell again.

The worked answers are in the lab folder's `solutions` folder, in [`lab-05-solution.ipynb`](https://github.com/uoftasic/ad101/blob/main/labs/lab-05-signal-workshop/solutions/lab-05-solution.ipynb), for after the lab.

## Finishing

You're done when the check cell prints `Result: PASS` (Part 5, step 2), and none of your written-answer cells still says *Write your answer here.*

When you've finished for the day, close VS Code: **File → Exit**, or **Code → Quit Visual Studio Code** on a Mac. To carry on later, open your workspace in its Dev Container again, open `lab-05.ipynb` as in [Open the notebook](#open-the-notebook), and click **Run All**. The notebook keeps its outputs, but the kernel starts with nothing in memory, so a cell that uses the chord won't run until the cells above it have.

### Questions

1. Why does each peak drop by the filter's gain at its own frequency? (Answered in Part 3, step 5.)
2. Why does the filter change the chord's timbre but not its pitch? (Answered in Part 4, step 3.)

### Submit

Nothing to submit.

Next on the [Course path](../index.md#course-path): this was the last step of AD101. Carry on with [AD102: Linear Circuits & Fabrication](https://uoftasic.com/ad102/).
