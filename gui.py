# import tkinter as tk

import customtkinter as ctk
import call_template
from plotter import Plotters

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
import threading


class Buttons(ctk.CTkFrame):
    def __init__(self, master, columns = 2,  *args, **kwargs):
        self.master = master
        super().__init__(master=self.master)

        self.mcu_3v3_EN_var = ctk.BooleanVar()
        self.VTEC_EN_var = ctk.BooleanVar()
        self.seed_en_var = ctk.BooleanVar()
        call_template.set_io(0, self.mcu_3v3_EN_var.get())
        self.mcu_3v3_EN_var.trace_add('write', lambda *args:  call_template.set_io(1, self.mcu_3v3_EN_var.get()))
        self.VTEC_EN_var.trace_add('write', lambda *args: call_template.set_io(2, self.VTEC_EN_var.get()))
        self.seed_en_var.trace_add('write', lambda *args: call_template.set_io(3, self.seed_en_var.get()))


        label = ctk.CTkLabel(self, text="Power:", anchor="w")
        mcu_3v3_EN = ctk.CTkSwitch(master=self, text=f"mcu_3v3_EN", variable=self.mcu_3v3_EN_var)
        VTEC_EN = ctk.CTkSwitch(master=self, text=f"VTEC_EN", variable=self.VTEC_EN_var)
        seed_en = ctk.CTkSwitch(master=self, text=f"seed_en", variable=self.seed_en_var)

        all_on = ctk.CTkButton(self, command=self.enable_all_power, text="Enable all", fg_color="green")
        all_off = ctk.CTkButton(self, command=self.disable_all_power, text="Disable all", fg_color="red")

        mcu_3v3_EN.deselect()
        VTEC_EN.deselect()
        seed_en.deselect()
        # self.VTEC_EN.deselect()   

        label.grid(        row=0, column = 0)
        mcu_3v3_EN.grid(   row=1, column = 0, sticky="w")
        VTEC_EN.grid(      row=2, column = 0, sticky="w")
        seed_en.grid(      row=3, column = 0, sticky="w")
        # self.VTEC_EN.grid(    row=4, column = 0)   
        all_on.grid(       row=5, column = 0)
        all_off.grid(      row=6, column = 0)

    def cb(self, var, index, mode):
        print("sopmethiong happend")

    def switch_event(self):
        print("switch toggled, current value:", self.switch_var.get())

    def enable_all_power(self):
        self.mcu_3v3_EN_var.set(True) 
        self.VTEC_EN_var.set(True)    
        self.seed_en_var.set(True)    

    def disable_all_power(self):
        self.mcu_3v3_EN_var.set(False) 
        self.VTEC_EN_var.set(False)    
        self.seed_en_var.set(False)    


class Sliders(ctk.CTkFrame):
    def __init__(self, master, *args, **kwargs):
        self.master = master
        super().__init__(master=self.master)
        self.mod_current_slider = Slider(self, "Mod current", 3.3, "v", lambda value: call_template.set_adc("mod_current", value))        
        self.mod_current_slider.pack()


class Slider(ctk.CTkFrame):
    def __init__(self, master, title, scale:float, unit:str="", callback = None,  *args, **kwargs):
        self.master = master
        self.callback = callback
        self.scale = scale

        self.number_of_steps = 1000
        super().__init__(master=self.master, border_color="gray", border_width=2)

        self.setpoint = ctk.IntVar()
        self.setpointSTring = ctk.StringVar(value="0")
        self.setpoint.trace_add("write", 
            lambda *args :self.setpointSTring.set(self.setpoint.get()*self.scale/(self.number_of_steps)))
        
        # self.setpointSTring.trace_add("write", 
        #     lambda *args :self.setpoint.set(int(float(self.setpointstring.get())*self.number_of_steps*self.scale)))

        if callback != None:
            self.setpoint.trace_add("write", self.on_value_change)
        
        self.label = ctk.CTkLabel(self, text=title)

        self.mod_current_slider = ctk.CTkSlider(self, orientation="vertical", variable=self.setpoint, from_=0, to=self.number_of_steps, number_of_steps=self.number_of_steps)
        self.entry = ctk.CTkEntry(self, width=50, textvariable=self.setpointSTring, 
            validate='key',
            validatecommand=(self.register(self.validate_float), '%P') )
        self.entry.bind('<Return>', self.on_entry_enter_down)



        self.unit = ctk.CTkLabel(self, text=unit)

        self.label.grid(                row=1, column=1, padx=(10, 10), pady=(10, 10), sticky="ns")
        self.mod_current_slider.grid(   row=2, column=1, padx=(10, 10), pady=(10, 10), sticky="ns")
        self.entry.grid(                row=3, column=1, padx=(10, 0), pady=(10, 10), sticky="ns")
        self.unit.grid(                 row=3, column=2, padx=(0, 10), pady=(10, 10), sticky="w")




    def on_value_change(self, *args):
        sp = self.setpoint.get()
        value = sp*self.scale/(self.number_of_steps)

        self.setpointSTring.set(self.setpoint.get()*self.scale/(self.number_of_steps))

        if self.callback is not None:
            self.callback(self.scale * self.setpoint.get())

    def on_entry_enter_down(self, *args):
        try:
            value =  float(self.setpointSTring.get())
            new_setpoint = self.number_of_steps * value / self.scale
            if new_setpoint < 0 or new_setpoint> self.number_of_steps:
                raise ValueError
            self.setpoint.set(new_setpoint)
            self.setpointSTring.set(value)

        except:
            pass

    def validate_float(self, new_value):
        """Validation function to allow only float inputs."""
        if new_value == "":
            # Allow empty input (useful when deleting characters)
            return True
        try:
            float(new_value)
            return True
        except ValueError:
            return False 

from data_gen import DataGenerator

class App(ctk.CTk):
    def __init__(self, gen_data = False):
        super().__init__()
        self.gen_data= gen_data
        # configure window
        self.title("CustomTkinter complex_example.py")
        self.geometry(f"{1100}x{580}")
        # self.geometry


        self.sidebar= ctk.CTkFrame(self)

        self.buttons = Buttons(self.sidebar)
        self.sliders = Sliders(self.sidebar)
        self.all_plotters = Plotters(self)





        # all_plotters.grid(row = 0, column = 1, sticky=ctk.NSEW)
        # self.buttons.grid(row = 0, column = 0)

        self.protocol("WM_DELETE_WINDOW", self.exit_protocol)
        # self.grid_columnconfigure(0, minsize=400, weight=0)
        # self.grid_columnconfigure(1, weight=1)



        # self.buttons.pack(       side=ctk.LEFT, fill=ctk.Y, expand=False)    
        # self.sliders.pack(       side=ctk.LEFT, fill=ctk.Y, expand=False)    
        # self.all_plotters.pack(  padx = 10, pady = 10, side=ctk.TOP, fill=ctk.BOTH, expand=True) 

        self.buttons.grid(row= 0, column = 0)
        self.sliders.grid(row= 1, column = 0)

        self.sidebar.pack(       side=ctk.LEFT, fill=ctk.Y, expand=False)    
        self.all_plotters.pack(  padx = 10, pady = 10, side=ctk.TOP, fill=ctk.BOTH, expand=True) 


        # self.sidebar.grid(row = 0, column = 0)
        # self.all_plotters.grid(row= 0, column = 1)
        # self.columnconfigure(1, weight=2)

        
        n = 6
        self.generators = [DataGenerator(f"plotData/data{i}.csv") for i in range(n)]



        if self.gen_data == True:
            for gen in self.generators:
                gen.start()

    def signal_handler(self, sig, frame):
        print("Signal received, stopping data generator...")
        for gen in self.generators:
            gen.stop()


        
    def exit_protocol(self, *args, **kwargs):
        print("quitting")
        for gen in self.generators:
            gen.stop()
        
        self.quit( *args, **kwargs)
        



if __name__ == "__main__":




    app = App(gen_data = True)

    app.mainloop()
