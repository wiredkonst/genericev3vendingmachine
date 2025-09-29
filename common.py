# shared ds

# get sign of value
def sign(v):
    if v < 0: return -1
    if v > 0: return 1
    return 0
# a coin type
class CoinType:
    # int, coin value in min currency unit
    value = 0
    # int, motor travel distance required to detect this type
    d = 0
    def __init__(self,value,d):
        self.value=value 
        self.d=d
    # equal if same value
    # other: CoinType or None    
    def __eq__(self, other):
        if other == None: return False
        return self.value == other.value
    # used within a dict as key
    def __hash__(self):return hash(self.value)
    # much debugging:
    def __str__(self):return "coin v:"+str(self.value)+" d:"+str(self.d)

# the input configuration
class InputConfig:
    coinTypes = [] # list[CoinType]
    def __init__(self,coinTypes):
        self.coinTypes = coinTypes

# the output configuration
class OutputConfig:
    # CoinType, coin mapped to left slot regarding front view
    coinTypeA = None
    # CoinType, coin mapped to middle slot regarding front view
    coinTypeB = None
    # CoinType, coin mapped to right slot regarding front view
    coinTypeC = None
    def __init__(self,coinTypeA,coinTypeB,coinTypeC):
        self.coinTypeA = coinTypeA
        self.coinTypeB = coinTypeB
        self.coinTypeC = coinTypeC