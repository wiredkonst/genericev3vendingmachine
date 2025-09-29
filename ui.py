# some kind of user interface for deciding a (virtual) product of a set of products and (virtually) buying it 
class Product:
    name = "" # product name, limited to 18 chars
    value = 0 # in min unit of currency
    def __init__(self,name,value):
        self.name = name
        self.value = value

class UI:
    brain = None # data
    products = [] # available products
    selectedProductIdx = 0 # index of selected product
    bought = None # last bought product  
    def __init__(self,brain):
        self.brain = brain
        self.products = [
            Product("softdrink",120),
            Product("small lego gear",20),
            Product("small snack",70),
            Product("hot dog",200)
        ]
    # get selected product
    def selected(self):
        return self.products[self.selectedProductIdx]     
    # select the next of the products in dir direction {-1,0,1} 
    def select(self,dir):
        self.selectedProductIdx = (self.selectedProductIdx + dir) % len(self.products)
    # buy selected
    def buy(self):
        product = self.selected()
        if self.brain.currentInput < product.value: return
        self.brain.currentInput-=product.value
        self.bought = product