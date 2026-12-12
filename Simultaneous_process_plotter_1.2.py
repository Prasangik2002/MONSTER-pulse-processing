import tkinter as tk
from tkinter import ttk, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg,NavigationToolbar2Tk)
import threading
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import os
import time
from scipy import stats
from scipy.interpolate import CubicSpline
from scipy import integrate
import statistics
from PIL import ImageGrab

executor=ThreadPoolExecutor(max_workers=10)

def filter_fft(data):
    fft_result = np.fft.fft(data)
    N = 1000
    S = 50
    E = 80
    fft_result[N:] = 0
    fft_result[S:N-E] = 0
    filtered_data = np.fft.ifft(fft_result)
    return filtered_data.real

def save_filtered_signal(outfile, signaly):
    for time, amplitude in enumerate(signaly):
        outfile.write(f"{time} {amplitude}\n")

def find_x_intercept(x_points, y_points):
    cs = CubicSpline(x_points, y_points)
    x_fine = np.linspace(x_points[2], x_points[3], 1000)
    y_fine = cs(x_fine)
    for i in range(len(x_fine) - 1):
        if y_fine[i] * y_fine[i + 1] <= 0:
            x0, x1 = x_fine[i], x_fine[i + 1]
            y0, y1 = y_fine[i], y_fine[i + 1]
            x_intercept = x0 - y0 * (x1 - x0) / (y1 - y0)
            return x_intercept
    return None

def find_baseline_intercept_point_from_bipolar_signal(y_sub, d):
    peak_index = d + np.argmin(y_sub[d-1:])
    written = False
    for i in range(peak_index, -1, -1):
        if i < 999 and y_sub[i+1] < 0 and y_sub[i] >= 0:
            written = True
            x_points = [i-2, i-1, i, i+1, i+2]
            y_points = [y_sub[i-2], y_sub[i-1], y_sub[i], y_sub[i+1], y_sub[i+2]]
            x_intercepts = find_x_intercept(x_points, y_points)
            if x_intercepts is not None:
                x_intercepts -= d
                return written, i-d, x_intercepts
    return written, -1000, -1000

def find_true_cfd(y, d):
    y_shifted = [y[j-d] for j in range(len(y))]
    baseline_y_shifted = stats.mode(y_shifted).mode
    y_shifted = [i - baseline_y_shifted for i in y_shifted]
    baseline_y = stats.mode(y).mode
    y_baseline_restored = [amplitude - baseline_y for amplitude in y]
    y_attenuated = [i * 0.2 for i in y_baseline_restored]
    y_sub_bipolar = np.subtract(np.array(y_attenuated), np.array(y_shifted))
    success, istart, fintercept = find_baseline_intercept_point_from_bipolar_signal(y_sub_bipolar, d)
    return success, istart, fintercept, y_sub_bipolar, y_baseline_restored

def charge_comparison_method(x, y, start, delayed_start, end):
    pulse_start = start
    baseline = statistics.median(y)
    y_baseline_restored = [value - baseline for value in y]
    part_y1 = x[delayed_start:end]
    part_y2 = y_baseline_restored[delayed_start:end]
    part_y3 = x[pulse_start:end]
    part_y4 = y_baseline_restored[pulse_start:end]
    i_delayed = abs(integrate.simps(part_y2, part_y1))
    i_total = abs(integrate.simps(part_y4, part_y3))
    return i_delayed, i_total, y_baseline_restored

def update_visibility_channel_C(lines,fig,channel_c_var):
        lines[0].set_visible(channel_c_var.get())
        fig.canvas.draw()
def update_visibility_channel_C_filtered(lines,fig,filtered_channel_c_var):
        lines[1].set_visible(filtered_channel_c_var.get())
        fig.canvas.draw()
def update_visibility_channel_C_bipolar(lines,fig,cfd_bipolar_var):
        lines[2].set_visible(cfd_bipolar_var.get())
        fig.canvas.draw()
def update_visibility_PULSE_VISUALIZATION(axs,fig,subplot_1_var):
        axs[0][0].set_visible(subplot_1_var.get())
        fig.canvas.draw()
def update_visibility_CCM(axs,fig,I_Delayed,I_Total,subplot_2_var):
        axs[0][1].set_visible(subplot_2_var.get())
        sc_return_scatter(I_Delayed, I_Total, axs[0][1])
        fig.canvas.draw()
def update_visibility_ENERGY_PSD(axs,fig,Energy,PSD,subplot_3_var):
        axs[1][0].set_visible(subplot_3_var.get())
        sc_return_energy_psd(Energy, PSD, axs[1][0])
        fig.canvas.draw()
def update_visibility_TOF_PSD(axs,fig,TOF,PSD,subplot_4_var):
        axs[1][1].set_visible(subplot_4_var.get())
        sc_return_tof(TOF, PSD, axs[1][1])
        fig.canvas.draw()
def update_visibility_PSD_HIST(axs,fig,PSD,subplot_5_var):
        axs[2][0].set_visible(subplot_5_var.get())
        hist_return_psd(PSD, axs[2][0])
        fig.canvas.draw()
def update_visibility_TOF_HIST(axs,fig,TOF,subplot_6_var):
        axs[2][1].set_visible(subplot_6_var.get())
        hist_return_tof(TOF, axs[2][1])
        fig.canvas.draw() 

def capture_window(app):
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    width = x + app.winfo_width()
    height = y + app.winfo_height()
    ImageGrab.grab().crop((x, y, width, height)).save("tkinter_window_screenshot.png")

def store_lines(axs, labels):
    if axs.get_visible():
        return [axs.plot([], [], lw=2, label=label)[0] for label in labels]

def initialize_plots():
    #plt.style.use('dark_background')
    fig,axs=plt.subplots(3,2,figsize=(15,15))
    fig.tight_layout(pad=3.0)
    fig.subplots_adjust(top=0.95, bottom=0.1, left=0.1, right=0.95, hspace=0.4, wspace=0.4)
    #fig.delaxes(axs[2][1])
    labels = ["Channel C", "Filtered_ChannelC", "CFD Bipolar"]
    lines = store_lines(axs[0][0], labels)
    return fig,axs,lines
def store_lines(axs,labels):
    if axs.get_visible():
        return [axs.plot([], [], lw=2, label=label)[0] for label in labels]

def first_plot_line_removal(axs,lines):
     while len(axs.lines) > 3:
        axs.lines[-1].remove()

def first_plot_vertical_line_drawing(axs, istart, l1, l2, l3):
    
        if axs.get_visible():
            axs.axvline(x=istart+l1, ymin=-400, ymax=10, color='red')
            axs.axvline(x=istart+l2, ymin=-400, ymax=10, color='blue')
            axs.axvline(x=istart+l3, ymin=-400, ymax=10, color='green')
    

def initialize_PULSE_VISUALIZATION(axs):
    if axs.get_visible():
        axs.legend(loc='center')
        axs.set_xlim(0, 1000)
        axs.set_ylim(-100, 10)
        axs.set_xlabel('Index')
        axs.set_ylabel('Amplitude')
        axs.set_title('PSD Pulse Group Animation')
        # axs.axvline(x=0, ymin=-400, ymax=10, color='red')
        # axs.axvline(x=0, ymin=-400, ymax=10, color='blue')
        # axs.axvline(x=0, ymin=-400, ymax=10, color='green')
        return axs
def sc_return_scatter(I_Delayed, I_Total, axs):
    if axs.get_visible():
        sc = axs.scatter(I_Delayed, I_Total, s=0.2,color='blue',picker=True)# the colors will not be updated now
        return sc.set_offsets(np.c_[I_Delayed, I_Total])

def initialize_CCM_INTEGRATION(axs):
    if axs.get_visible():
        axs.set_xlim(0, 2000)
        axs.set_ylim(0, 2000)
        axs.set_xlabel('$I_{Delayed}$')
        axs.set_ylabel('$I_{Total}$')
        axs.set_title('$I_{Delayed}$ vs $I_{Total}$')
        return axs

def sc_return_energy_psd(Energy, PSD, axs):
    if axs.get_visible():
        sc = axs.scatter(Energy, PSD, s=0.2,color='green',picker=True)
        return sc.set_offsets(np.c_[Energy, PSD])

def initialize_ENERGY_PSD(axs):
    if axs.get_visible():
        axs.set_xlim(0, 5000)
        axs.set_ylim(0.2, 0.65)
        axs.set_xlabel('Pulse height (keVee)')
        axs.set_ylabel('PSD')
        axs.set_title('Pulse Height vs PSD')
        return axs

def sc_return_tof(TOF, PSD,axs):
    if axs.get_visible():
        sc = axs.scatter(TOF, PSD, s=0.2,color='red',picker=True)
        return sc.set_offsets(np.c_[TOF, PSD])
def hist_return_psd(PSD,axs):
    if axs.get_visible():
        hist= axs.hist(PSD,bins=4096,edgecolor='green',histtype='step')
        return hist
def hist_return_tof(TOF,axs):
    if axs.get_visible():
        hist= axs.hist(TOF,bins=4096,edgecolor='green',histtype='step')
        return hist
def initialize_TOF_PSD(axs):
    if axs.get_visible():
        axs.set_xlim(0, 120)
        axs.set_ylim(0.0, 0.9)
        axs.set_xlabel('TOF')
        axs.set_ylabel('PSD')
        axs.set_title('TOF vs PSD')
def initialize_HIST_PSD(axs):
    if axs.get_visible():
        axs.set_xlim(0.2,0.7)
        axs.set_xlabel('PSD')
        axs.set_ylabel('Counts')
        axs.set_title('Histogram of PSD')
def initialize_HIST_TOF(axs):
    if axs.get_visible():
        axs.set_xlim(0,160)
        axs.set_xlabel('TOF')
        axs.set_ylabel('Counts')
        axs.set_title('Histogram of TOF')
def readline_char_by_char(file,fig):
    line = ''
    while True:
        char = file.read(1)
        if not char:
            fig.canvas.flush_events()
            #time.sleep(0.01)
            continue
        line += char
        if char == '\n':
            return line
def read_file(file_path, output_file_path, true_cfd_output_file_path, output_integration_file_path, output_energy_file_path, output_psd_file_path,output_psd_energy_file_path,axs,fig,pulse_label,lines,I_Delayed, I_Total, Energy, PSD, TOF):
   
    
    signalx = []
    signaly = []
    d = 20
    l1 = 0
    l2 = 25
    l3 = 250
    num_signal = 0
    slope = 1
    intercept = 0
    #I_Delayed,I_Total,PSD,Energy,TOF = [],[],[],[],[]
    #labels=[]
    #lines=[]
    #pulse_label = tk.Label(root, text=f"Number of Pulses: {num_signal}")
    #pulse_label.pack()
    with open(file_path, 'r') as file, open(output_file_path, "w") as outfile, open(true_cfd_output_file_path, "w", buffering=1) as true_cfd_out_file, open(output_integration_file_path, "w", buffering=1) as integration_file, open(output_energy_file_path, "w", buffering=1) as energy_file, open(output_psd_file_path, "w", buffering=1) as psd_file, open(output_psd_energy_file_path, "w", buffering=1) as energy_psd_file:
        while True:
            try:
                line = readline_char_by_char(file,fig)
                signalx.append(float(line.strip().split()[0]))
                signaly.append(float(line.strip().split()[1]))
                if len(signaly) == 1000:
                    num_signal += 1
                    pulse_label.config(text=f"Number of Pulses: {num_signal}")
                    if num_signal % 1000 == 0:
                        print(f"Updating: {num_signal}")
                    #update_first_plot(axs[0][0])
                        
                    
                    first_plot_line_removal(axs[0][0],lines)
                    

                    lines[0].set_data(signalx, signaly)
                    filtered_signal_y = filter_fft(signaly)
                    lines[1].set_data(signalx, filtered_signal_y)
                    save_filtered_signal(outfile, filtered_signal_y)
                    success, istart, fintercept, y_sub_bipolar, y_baseline_restored = find_true_cfd(np.multiply(-1, signaly), d)
                    lines[2].set_data(signalx, y_sub_bipolar)
                    first_plot_vertical_line_drawing(axs[0][0], istart, l1, l2, l3)

                    if istart < 0 or not success:
                        signalx = []
                        signaly = []
                        continue
                    i_delayed, i_total, y_filtered_baselineCorrected = charge_comparison_method(signalx, filtered_signal_y, istart, delayed_start=istart+l2, end=istart+l3)
                    I_Delayed.append(i_delayed)
                    I_Total.append(i_total)
                    # if len(I_Delayed) % 1000 == 0:
                    # #     print("Inside I_Delayed vs I_Total scatter")
                    #     sc_return_scatter(I_Delayed, I_Total, axs[0][1])

                    TOF.append(fintercept)
                    true_cfd_out_file.write(f"{fintercept}\n")
                    integration_file.write(f"{i_delayed} {i_total}\n")
                    
                    energy = slope * i_total + intercept
                    psd = i_delayed / i_total
                    energy_file.write(f"{energy}\n")
                    psd_file.write(f"{psd}\n")
                    energy_psd_file.write(f"{energy} {psd}\n")
                    PSD.append(psd)
                    Energy.append(energy)

                    # if success and istart > 0:
                    #     pulse_x.append(signalx.copy())
                    #     pulse_y.append(np.roll(np.multiply(-1, y_baseline_restored.copy()), -istart))
                    #     filtered_y_signals.append(np.roll(y_filtered_baselineCorrected.copy(), -istart))
                    
                    if len(PSD) % 1000 == 0:
                    #     print("Inside PSD")
                        #app.after(0, update_plots, I_Delayed, I_Total, Energy, PSD, TOF, axs, fig)
                        update_plots(I_Delayed, I_Total, Energy, PSD, TOF, axs, fig)
                    fig.canvas.draw_idle()
                    fig.canvas.flush_events()
                    signalx = []
                    signaly = []
            except KeyboardInterrupt:
                print("Interrupted by user")
                raise
def update_plots(I_Delayed, I_Total, Energy, PSD, TOF, axs, fig):
    sc_return_scatter(I_Delayed, I_Total, axs[0][1])
    sc_return_energy_psd(Energy, PSD, axs[1][0])
    hist_return_psd(PSD, axs[2][0])
    sc_return_tof(TOF, PSD, axs[1][1])
    hist_return_tof(TOF, axs[2][1])
    fig.tight_layout(pad=3.0)
    fig.subplots_adjust(top=0.95, bottom=0.1, left=0.1, right=0.95, hspace=0.4, wspace=0.4)

   

    
# Tkinter part for file selection
def select_file(app,tab,axs,fig,pulse_label,lines,I_Delayed, I_Total, Energy, PSD, TOF):
    file_paths = filedialog.askopenfilenames(title="Select Channel_C.txt File", filetypes=[("Text files", "*.txt")])
    if file_paths:
        for file_path in file_paths:
            folder_path = os.path.dirname(file_path)
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            output_file_path = os.path.join(folder_path, f"Filtered_{base_name}.txt")
            true_cfd_output_file_path = os.path.join(folder_path, f"TOF_{base_name}.txt")
            output_integration_file_path = os.path.join(folder_path, f"INTEGRATION_{base_name}.txt")
            output_energy_file_path = os.path.join(folder_path, f"ENERGY_{base_name}.txt")
            output_psd_file_path = os.path.join(folder_path, f"PSD_{base_name}.txt")
            output_energy_psd_file_path = os.path.join(folder_path, f"ENERGY_PSD_{base_name}.txt")
        #fig.canvas.draw_idle()
        #fig.canvas.flush_events()
        #fig.ion()
        # global fig, axs, labels, lines, I_Delayed, I_Total, PSD, Energy, TOF
       
        # labels = ["Channel C", "Filtered_ChannelC", "CFD Bipolar"]
        # lines = store_lines(axs[0][0])
        # #initialize_PULSE_VISUALIZATION(axs[0][0])
        # I_Delayed, I_Total = [], []
        # initialize_CCM_INTEGRATION(axs[0][1])
        # # PSD, Energy = [], []
        # initialize_ENERGY_PSD(axs[1][0])
        # initialize_HIST_PSD(axs[2][0])
        # # TOF = []
        # initialize_TOF_PSD(axs[1][1])
        # initialize_HIST_TOF(axs[2][1])
        #fig.draw()

        # fig.canvas.mpl_connect('pick_event', on_pick)

            executor.submit(read_file,file_path, output_file_path, true_cfd_output_file_path, output_integration_file_path, output_energy_file_path, output_psd_file_path, output_energy_psd_file_path,axs,fig,pulse_label,lines,I_Delayed, I_Total, Energy, PSD, TOF)
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tabbed Plotter with Control Panel")
        self.geometry("1000x800")
        main_frame = tk.Frame(self)
        main_frame.pack(fill='both', expand=True)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True)
        # Thread pool executor
        #self.executor = ThreadPoolExecutor(max_workers=4)
        self.tabs = []
        for i in range(1):  # Start with 1 tabs
            self.add_tab(f"Tab {i+1}")
        self.add_plus_tab()
        
        # Creating a Notebook widget for tabs
    def add_plus_tab(self):
            plus_tab = ttk.Frame(self.notebook)
            self.notebook.add(plus_tab, text="+")
            self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)
    def on_tab_change(self, event):
            current_tab = self.notebook.select()
            tab_text = self.notebook.tab(current_tab, "text")
            if tab_text == "+":
                self.add_tab(f"Tab {self.notebook.index('end')}")
                self.notebook.forget(current_tab)
                self.add_plus_tab()
            # else:
            #     self.update_visibility()
    def add_tab(self, title):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=title)
        control_panel = tk.Frame(tab)
        control_panel.pack(side=tk.BOTTOM, fill=tk.X)
        fig, axs, lines = initialize_plots()
        #labels = ["Channel C", "Filtered_ChannelC", "CFD Bipolar"]
        #lines = store_lines(axs[0][0],labels)
        #initialize_PULSE_VISUALIZATION(axs[0][0])
        initialize_CCM_INTEGRATION(axs[0][1])
        initialize_ENERGY_PSD(axs[1][0])
        initialize_HIST_PSD(axs[2][0])
        initialize_TOF_PSD(axs[1][1])
        initialize_HIST_TOF(axs[2][1])
        initialize_PULSE_VISUALIZATION(axs[0][0])
        canvas = FigureCanvasTkAgg(fig, master=tab)
        toolbar = NavigationToolbar2Tk(canvas,tab)
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        canvas.draw()
        pulse_label=tk.Label(control_panel, text=f"Number of Pulses: 0")
        pulse_label.pack(side=tk.RIGHT)
        capture_button = tk.Button(control_panel, text="Capture Screenshot", command=lambda: capture_window(self))
        capture_button.pack(side=tk.RIGHT)
        I_Delayed = []
        I_Total = []
        Energy = []
        PSD = []
        TOF = []
        
        #istart=[]
        #capture_button_1=tk.Button(control_panel, text='Capture Subplot 1', command=lambda: capture_subplot(fig,axs[0][0]))
        #capture_button_1.pack(side=tk.RIGHT)
        file_button = tk.Button(control_panel, text="Select Data File", command=lambda: select_file(self, tab,axs,fig,pulse_label,lines,I_Delayed, I_Total, Energy, PSD, TOF))
        file_button.pack(side=tk.LEFT)
        channel_c_var = tk.BooleanVar(value=True)
        filtered_channel_c_var = tk.BooleanVar(value=True)
        cfd_bipolar_var = tk.BooleanVar(value=True)
        subplot_1_var = tk.BooleanVar(value=True)
        subplot_2_var = tk.BooleanVar(value=True)
        subplot_3_var = tk.BooleanVar(value=True)
        subplot_4_var = tk.BooleanVar(value=True)
        subplot_5_var = tk.BooleanVar(value=True)
        subplot_6_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control_panel, text="Channel C", variable=channel_c_var, command=lambda: update_visibility_channel_C(lines, fig, channel_c_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="Filtered Channel C", variable=filtered_channel_c_var, command=lambda: update_visibility_channel_C_filtered(lines, fig, filtered_channel_c_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="CFD Bipolar", variable=cfd_bipolar_var, command=lambda: update_visibility_channel_C_bipolar(lines, fig, cfd_bipolar_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="Visualization of pulses", variable=subplot_1_var, command=lambda: update_visibility_PULSE_VISUALIZATION(axs, fig, subplot_1_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="CCM method", variable=subplot_2_var, command=lambda: update_visibility_CCM(axs,fig,I_Delayed,I_Total,subplot_2_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="Energy vs PSD plot", variable=subplot_3_var, command=lambda: update_visibility_ENERGY_PSD(axs,fig,Energy,PSD,subplot_3_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="TOF vs PSD plot", variable=subplot_4_var, command=lambda: update_visibility_TOF_PSD(axs,fig,TOF,PSD,subplot_4_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="PSD histogram", variable=subplot_5_var, command=lambda: update_visibility_PSD_HIST(axs,fig,PSD,subplot_5_var)).pack(side=tk.LEFT)
        ttk.Checkbutton(control_panel, text="TOF histogram", variable=subplot_6_var, command=lambda: update_visibility_TOF_HIST(axs,fig,TOF,subplot_6_var)).pack(side=tk.LEFT)
   
      
if __name__ == "__main__":
    app = App()
    app.mainloop()