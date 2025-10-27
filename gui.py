# import tkinter as tk

import customtkinter as ctk

from plotter import Plotters

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
import threading


class Buttons(ctk.CTkFrame):
    def __init__(self, master, columns = 2,  *args, **kwargs):
        self.master = master
        super().__init__(master=self.master)

        self.label = ctk.CTkLabel(self, text="Power:", anchor="w")
        self.mcu_3v3_EN = ctk.CTkSwitch(master=self, text=f"mcu_3v3_EN", command=self.mcu_3v3_EN_click)
        self.VTEC_EN = ctk.CTkSwitch(master=self, text=f"VTEC_EN", command = self.VTEC_EN_click)
        self.seed_en = ctk.CTkSwitch(master=self, text=f"seed_en", command = self.seed_en_click)
        # VTEC_EN = ctk.CTkSwitch(master=self, text=f"CTkSwitch")
        self.all_on = ctk.CTkButton(self, command=self.enable_all_power)
        self.all_off = ctk.CTkButton(self, command=self.disable_all_power)

        self.mcu_3v3_EN.deselect()
        self.VTEC_EN.deselect()
        self.seed_en.deselect()
        # self.VTEC_EN.deselect()   

        self.label.grid(        row=0, column = 0)
        self.mcu_3v3_EN.grid(   row=1, column = 0)
        self.VTEC_EN.grid(      row=2, column = 0)
        self.seed_en.grid(      row=3, column = 0)
        # self.VTEC_EN.grid(    row=4, column = 0)   
        self.all_on.grid(       row=5, column = 0)
        self.all_off.grid(      row=6, column = 0)



    def enable_all_power(self):
        self.mcu_3v3_EN.select()
        self.VTEC_EN.select()
        self.seed_en.select()
        self.VTEC_EN.select()         
        self.mcu_3v3_EN_click()
        self.VTEC_EN_click()
        self.seed_en_click()

    def disable_all_power(self):
        self.mcu_3v3_EN.deselect()
        self.VTEC_EN.deselect()
        self.seed_en.deselect()
        self.VTEC_EN.deselect()
        self.mcu_3v3_EN_click()
        self.VTEC_EN_click()
        self.seed_en_click()


    def mcu_3v3_EN_click(self):
        print("on" if self.mcu_3v3_EN.get() else "off")
        pass
    def VTEC_EN_click(self):
        print("on" if self.mcu_3v3_EN.get() else "off")
    def seed_en_click(self):
        print("on" if self.mcu_3v3_EN.get() else "off")

from data_gen import DataGenerator

class App(ctk.CTk):
    def __init__(self, gen_data = False):
        super().__init__()
        self.gen_data= gen_data
        # configure window
        self.title("CustomTkinter complex_example.py")
        self.geometry(f"{1100}x{580}")
        # self.geometry

        self.buttons = Buttons(self)
        self.all_plotters = Plotters(self)





        # all_plotters.grid(row = 0, column = 1, sticky=ctk.NSEW)
        # self.buttons.grid(row = 0, column = 0)

        self.protocol("WM_DELETE_WINDOW", self.exit_protocol)
        # self.grid_columnconfigure(0, minsize=400, weight=0)
        # self.grid_columnconfigure(1, weight=1)

        self.buttons.pack(       side=ctk.LEFT, fill=ctk.Y, expand=False)    
        self.all_plotters.pack(  padx = 10, pady = 10, side=ctk.TOP, fill=ctk.BOTH, expand=True) 


        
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
