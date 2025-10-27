import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import matplotlib.pyplot as plt
import numpy as np
import os
from itertools import count
import time
from io import StringIO

import pandas as pd
plt.style.use('dark_background')
import customtkinter as ctk

PLOTFOLDER = "plotData/tail"


class Plotters(ctk.CTkFrame):
    def __init__(self, master, columns = 2,  *args, **kwargs):
        self.master = master
        super().__init__(master=self.master, border_color="red", border_width=2)

        self.dataFiles = self.findPlots()
        self.plotters = []
        for dataPath in self.dataFiles:
            self.plotters.append(Plotter(self, dataPath))

        for c in range(columns):
            self.grid_columnconfigure(c, weight=1)

        for count, plotter in enumerate(self.plotters):
            col =  count % 2
            row = count - col

            self.grid_rowconfigure(count, weight=1)
            # plotter.grid(row=row, column=col, padx = 5, pady = 5, sticky='nsew')
            plotter.grid(row=row, column=col, padx = 5, pady = 5, sticky="nsew")


            # Place plots in the grid

    def findPlots(self):
        files = [ os.path.join(PLOTFOLDER, file) for file in os.listdir(PLOTFOLDER) if file.endswith('csv')]
        return files

 
# class Plotter(ctk.CTkFrame):
#     def __init__(self, master, sourceFile:str, *args, **kwargs):
#         # super().__init__(master, args, kwargs)

#         super().__init__(master=master, fg_color="black", height=300, wid, corner_radius=10)

#         self.master = master

#         self.limit = 100
#         self.sourceFile = sourceFile


#         size = 0
#         xdata = np.linspace(0, 4 * np.pi, size * 2, endpoint=0)
#         ydata = np.sin(xdata)
#         self.fig, self.ax = plt.subplots()
#         self.ln, = self.ax.plot(xdata[:size], ydata[:size], 'r-', lw=3)
#         if not os.path.isfile(sourceFile):
#             self.ani = FuncAnimation(self.fig, self.FilenotFound, interval=100)
#             # raise FileNotFoundError(F"{sourceFile} does not exist")
#         else:
#             self.ani = FuncAnimation(self.fig, self.animate, interval=100)
#         self.plot = FigureCanvasTkAgg(self.fig, master=self)

#         name = os.path.basename(sourceFile)
#         self.label = ctk.CTkLabel(self, text=name, anchor="w")

#         self.label.pack(expand=False)
#         # self.plot.get_tk_widget().pack(expand,=True, anchor=ctk.N)
#         self.plot.get_tk_widget().pack(fill=None, expand=False, anchor=ctk.N)


class Plotter(ctk.CTkFrame):
    def __init__(self, master, sourceFile: str, *args, **kwargs):
        super().__init__(master=master, fg_color="black", height=200, width=500, corner_radius=10,
                         border_color="orange", border_width=3)

        self.master = master
        self.limit = 100
        self.sourceFile = sourceFile
        self.is_paused = False
        self.debounce_id = None
        self._lastWidth = 0
        self._lastHeight = 0
        self.lastRread = None

        # Initialize plot data
        size = 0
        xdata = np.linspace(0, 4 * np.pi, size * 2, endpoint=0)
        ydata = np.sin(xdata)

        # Create matplotlib figure and axes
        self.fig, self.ax = plt.subplots()
        self.ln, = self.ax.plot(xdata[:size], ydata[:size], 'r-', lw=3)

        # Handle file existence
        if not os.path.isfile(sourceFile):
            self.ani = FuncAnimation(self.fig, self.FilenotFound, interval=100, save_count=10)
        else:
            self.ani = FuncAnimation(self.fig, self.animate, interval=100, save_count=10)
        # Create a canvas for the plot
        self.plot = FigureCanvasTkAgg(self.fig, master=self)
        self.plot_widget = self.plot.get_tk_widget()

        # Display the filename in a label
        name = os.path.basename(sourceFile)
        self.label = ctk.CTkLabel(self, text=name, anchor="w")

        # Use pack with fixed size
        self.label.pack(anchor="w")
        self.plot_widget.pack(padx = 5, pady = 5, expand=True, fill=ctk.BOTH)
        # self.plot_widget.configure(borderwidth=2)
        # self.rowconfigure(1, weight=2)
        # self.label.grid(row = 0, column = 0)
        # self.plot_widget.grid(row = 1, column = 0, sticky=ctk.NSEW)





        # Bind configure event
        self.master.bind("<Configure>", self.on_configure)        

    def on_configure(self, event):
        # Pause the animation when the window is being resized or moved
        if (self._lastHeight != event.height or self._lastWidth != event.width ):        
            self._lastHeight = event.height
            self._lastWidth = event.width
            # print(f"new width: [{event.height}, {event.width}]")
            if not self.is_paused:
                    # print(f"new width: [{event.height}, {event.width}]")

                # self.ani.event_source.stop()
                self.ani.pause()
                self.is_paused = True

            # Reset the debounce timer
            if self.debounce_id is not None:
                self.master.after_cancel(self.debounce_id)

            # Set a delay to resume the animation
            self.debounce_id = self.master.after(100, self.after_resize)
        else:
            pass

    def after_resize(self):
        # Resume the animation
        print("resuming")
        print(f"new size: [{self._lastHeight}, {self._lastWidth}]")

        if self.is_paused:
            print("and unpauze")

            self.ani.resume()
            self.is_paused = False
            self.debounce_id = None

    def FilenotFound(self, i):


                # Clear the specific axes
        self.ax.clear()
        xdata = np.linspace(-1, 1,10, endpoint=0)
        data0 = xdata
        data1 = xdata*-1

        # Start from the second column to avoid plotting x against itself
    
        self.ax.plot(xdata, data0, label=self.sourceFile)
        self.ax.plot(xdata, data1, label="not Found")


        self.ax.legend(loc='upper left')
        self.fig.tight_layout()

    def read_first_and_last_lines(self, file_path, num_last_lines=100):
        # Read the first line to get the headers
        with open(file_path, 'r') as f:
            first_line = f.readline().strip()

        # Split the headers into a list
        headers = first_line.split(',')

        # Read the last `num_last_lines` lines using tail
        last_lines = pd.read_csv(file_path, skiprows=lambda x: x != 0 and x < len(open(file_path).readlines()) - num_last_lines, names=headers)
     
     
        # # self.data = pd.read_csv(self.sourceFile).tail(self.limit)
        # with open(self.sourceFile, 'r') as file:
        #     first line = firstline // read first lineon

        # with open(self.sourceFile, "rb") as file:
        #     # Go to the end of the file before the last break-line
        #     file_end = file.seek(-2, os.SEEK_END) 
        #     # Keep reading backward until you find the next break-line
        #     while file.read(1) != b'\n':
        #         for i in range(self.limit):
        #             # what if we reach teh starT?
        #             start_pos = file.seek(-2, os.SEEK_CUR) 

            # pd.read_csv(self.sourceFile(start_pos, file_end))

    def read_last_n_lines(self, file_path):
        with open(file_path, "rb") as file:
            # Move to the end of the file
            file.seek(0, os.SEEK_END)
            end_pos = file.tell()  # Get the position at the end of the file

            # Start from the end and work backwards
            lines_to_find = self.limit
            buffer = bytearray()
            while lines_to_find > 0 and file.tell() > 0:
                file.seek(-2, os.SEEK_CUR)
                char = file.read(1)
                if char == b'\n':
                    lines_to_find -= 1
                    if lines_to_find == 0:
                        break
                buffer.extend(char)
                if file.tell() == 1:  # If we reach the start of the file
                    file.seek(0)
                    break

            # Reverse the buffer to correct the line order and decode it
            buffer.reverse()
            last_lines = buffer.decode('utf-8')

        # Now read these lines with pandas
        last_lines = [line for line in last_lines.splitlines() if line]  # Split into lines
        with open(file_path, 'r') as f:
            header = f.readline().strip()  # Read the header line

        # # Combine header and last lines
        csv_content = header + '\n' + '\n'.join(last_lines)
        # df = pd.read_csv(StringIO(csv_content))

        # Example 2: Assign column names
        columns=['Course','Fee','Duration']
        df = pd.read_csv(StringIO(csv_content), sep=",", header=None,names=columns)

        # # Example 3: Using split by line
        # df = pd.DataFrame([row.split(',') for row in csv_content.split('\n')], columns=columns)


        return df



        return headers, last_lines

    def animate(self, i):
        start_time = time.time()
        read_first_and_last_lines_time = -1
        csv_read_time = -1

        if self.lastRread != os.path.getmtime(self.sourceFile):
            self.lastRread = os.path.getmtime(self.sourceFile)
            try:
                self.data = pd.read_csv(self.sourceFile)
            except Exception as e:
                print(e)
                return
            self.data = self.data.tail(self.limit)
            csv_read_time = time.time() - start_time
            

            start_time = time.time()
            # dat = self.read_last_n_lines(self.sourceFile)
            read_first_and_last_lines_time =  time.time() - start_time



        else:
            return
        if self.is_paused == True:
            print("hu")


                # Clear the specific axes
        self.ax.clear()

        start_time = time.time()
        x = self.data[self.data.columns[0]]  # Assuming the first column is the x-axis

        # Start from the second column to avoid plotting x against itself
        for column in self.data.columns[1:]:
            self.ax.plot(x, self.data[column], label=column)

        self.ax.legend(loc='upper left')
        self.fig.tight_layout()

        plotting_time = time.time() - start_time


        print(f"panda[{csv_read_time*1000:.4f} - me {read_first_and_last_lines_time*1000:.4f} plot: {plotting_time*1000:.4f} ]")

        # print(f"csv_read_time = [{csv_read_time*1000:.4f}mS]")
        # print(f"read_first_and_last_lines_time = [{read_first_and_last_lines_time*1000:.4f}mS]")

        # print(f"plotting_time = [{plotting_time*1000:.4f}mS]")

        # print("dope")
        


# Example of how to use the Plotter class in a Tkinter application
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Live Plotting with Matplotlib and Tkinter")
    all_plotters = Plotters(root)

    root.protocol("WM_DELETE_WINDOW", root.quit)

    sidebar = ctk.CTkFrame(root, width = 200) 
    sidebar.pack(       side=ctk.LEFT, fill=ctk.Y, expand=False)
    all_plotters.pack(  padx = 10, pady = 10, side=ctk.TOP, fill=ctk.BOTH, expand=True)

    root.mainloop()

