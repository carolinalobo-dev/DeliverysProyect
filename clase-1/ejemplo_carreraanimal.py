import threading
import random
import time

class Animal(threading.Thread):
    def __init__(self, nombre):
        super().__init__(name=nombre)
    
    def run(self):
        for p in range(50):
            time.sleep(random.uniform(0.1, 0.5))
            print(self.name[0], end='-')

        print('\nFinalizó: ', self.name)

if __name__ == "__main__":
    liebre = Animal('Liebre')
    tortuga = Animal('Tortuga')
    puma = Animal('Puma')

    liebre.start()
    tortuga.start()
    puma.start()

    liebre.join()
    tortuga.join()
    puma.join()
