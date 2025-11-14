
import csv
import random
import time

import call_template

import threading
import time
import signal
import sys
import os

class DataGenerator:
    def __init__(self, fp):

        self.filepath = fp
        self.tailfp = os.path.join(os.path.dirname(fp), "tail", os.path.basename(fp))


        self.stop_event = threading.Event()
        self.data_generator = threading.Thread(target=self.gen_data)
        self.data_generator.daemon = True  # Make the thread a daemon thread
        # self.data_generator.start()

        self.fieldnames = ["x_value", "total_1", "total_2"]
        with open(self.tailfp, 'w') as csv_file:
            csv_writer = csv.DictWriter(csv_file, fieldnames=self.fieldnames)
            csv_writer.writeheader()
        #log_fiole
        with open(self.filepath, 'w') as csv_file:
            csv_writer = csv.DictWriter(csv_file, fieldnames=self.fieldnames)
            csv_writer.writeheader()


    def start(self):
        self.data_generator.start()
    def stop(self):
        self.stop_event.set()
        self.data_generator.join()  # Wait for the thread to finish


    def gen_data(self):
        self.x_value = 0
        self.total_1 = 1000
        self.total_2 = 1000

        

        lastData = []

        self.lastUpdate = time.time()-10

        while not self.stop_event.is_set():
            info = {
                "x_value": self.x_value,
                "total_1": self.total_1,
                "total_2": self.total_2
            }
            self.x_value += 1
            self.total_1 = self.total_1 + random.randint(-6, 8)
            self.total_2 = self.total_2 + random.randint(-5, 6)

            lastData.append(info)
            if len(lastData) > 100:
                lastData =  lastData[1:]

            # with open(self.filepath, 'a') as csv_file:
            #     csv_writer = csv.DictWriter(csv_file, fieldnames=self.fieldnames)
            # csv_writer.writerow(info)

            try:
            
                if ( time.time() > self.lastUpdate + 0.5):
                    self.lastUpdate = time.time()
                    with open(self.tailfp, 'w') as csv_file:
                        start = time.time()
                        csv_writer = csv.DictWriter(csv_file, fieldnames=self.fieldnames)
                        csv_writer.writeheader()
                        for row in lastData:
                            csv_writer.writerow(row)
            except Exception as e:
                print(f"Failed to write to file, but we are coninuing, error: {e}")
                
                # print(f"{self.tailfp} -took {(time.time()-start)*1000:.4f}")


            time.sleep(0.1)
        print("Data generation stopped.")



if __name__ == "__main__":
    DataGenerator.gen_data()