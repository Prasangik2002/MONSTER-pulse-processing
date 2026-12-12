MONSTER Pulse Processing
Digital pulse processing and live visualisation for BC501A liquid scintillator signals from the MONSTER (MOdular Neutron SpecTromEteR) time-of-flight neutron spectrometer.
Developed during a research internship at the Variable Energy Cyclotron Centre (VECC), Kolkata (July 2023 – July 2024), under the supervision of Dr. Kaushik Banerjee and Ayan Banerjee.
---
Overview
The detector signals are digitised at 1 GSample/s, and each event is stored as a block of 1000 samples (1 ns per sample). The code processes every pulse to extract:
Timing, using a digital constant-fraction discriminator (CFD), for neutron time-of-flight (TOF)
Pulse-shape discrimination (PSD), using the charge-comparison method, to separate neutrons from gamma rays
Pulse height / energy, from the total integrated charge
The main tool is a Tkinter GUI (`Simultaneous\_process\_plotter\_1.2.py`) that processes data files and updates six diagnostic plots while it runs. The notebooks contain the step-by-step analysis of in-beam and source data that led to it.
The application: `Simultaneous\_process\_plotter\_1.2.py`
For each 1000-sample pulse, the app runs the following steps:
FFT noise filtering. It applies a Fourier transform, keeps only the lowest and highest frequency components (the filter is symmetric), and transforms back with the inverse FFT.
Baseline restoration. It estimates the baseline from the mode of the signal and subtracts it.
Digital CFD. It builds a bipolar signal from an attenuated copy (fraction 0.2) minus a delayed copy (delay d = 20 samples). The zero crossing is found by cubic-spline interpolation, which gives sub-nanosecond timing.
Charge comparison. It integrates the pulse (Simpson's rule) over a total gate and a delayed (tail) gate, both placed relative to the CFD start. Then PSD = I_delayed / I_total.
Energy. Energy is a linear function of I_total. The calibration constants `slope` and `intercept` can be set in the code.
Live plots: there are six panels, and each one can be shown or hidden from the control panel.
Panel	Content
Pulse visualisation	Raw pulse, filtered pulse and CFD bipolar signal, with the integration gates
Charge comparison	I_delayed vs I_total
Energy vs PSD	Neutron–gamma separation as a function of pulse height
TOF vs PSD	Neutron–gamma separation as a function of time of flight
PSD histogram	Distribution of the PSD parameter
TOF histogram	Time-of-flight spectrum
Other features:
Multiple tabs. Each tab analyses a separate data set.
Multithreaded processing with `ThreadPoolExecutor`, so the GUI stays responsive.
Online monitoring. The reader keeps waiting for new lines, so it can follow a data file that is still being written during acquisition.
Automatic output files next to each input file: filtered signal, TOF, integrals, energy, PSD, and energy–PSD pairs.
Screenshot button to save the current window.
Input format
The app reads a plain-text file with two whitespace-separated columns: sample index (or time) and amplitude. Each consecutive block of 1000 lines is one pulse.
Running it
```bash
pip install numpy "scipy<1.14" matplotlib pillow
python Simultaneous\_process\_plotter\_1.2.py
```
Click Select Data File and choose one or more `.txt` files.
Analysis notebooks
Notebook	Purpose
`File\_merger.ipynb`	Merging acquisition runs; first CFD timing implementation and TOF histograms
`FFT\_ChanelC\_Appended.ipynb`	FFT-based noise filtering of the pulses, with charge comparison on the filtered signals
`Final\_CFD.ipynb`	Digital CFD on two channels and TOF from the time difference
`PSD\_Using\_Coincidence\_Data.ipynb`	Charge-comparison PSD on coincidence (in-beam) data
`PSD\_Working\_Code\_Self\_Trigger\_Scintilator.ipynb`	PSD with CFD-aligned integration gates for self-triggered scintillator data
`Analysis\_Tool\_PSD.ipynb`	Interactive tool: click on points in the I_delayed vs I_total plot to display and compare the corresponding pulses
`TOF to Energy spec..ipynb`	Energy calibration (²²Na), PSD vs pulse height, and an exponential fit of the separation boundary
The notebooks were run on the acquisition PC at VECC, so their file paths point to local data files. The raw experimental data are not included in this repository.
Requirements
Python 3.9 or later, with NumPy, SciPy (below 1.14, because the code uses `scipy.integrate.simps`), Matplotlib and Pillow. Tkinter is included with most Python installations. Jupyter is needed for the notebooks.
Related work
A. Banerjee, P. Kundu et al., Development of Digital Data Acquisition System for MONSTER, 68th DAE–BRNS Symposium on Nuclear Physics (2024).
Licence
MIT
