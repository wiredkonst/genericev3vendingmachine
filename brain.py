# the "brain" (knowledge of itself) of the machine
from detectInputCoin import detectInputCoin
from common import *

class Brain:
    currentInput = 0 # total value
    initTries = 3 # amount of inserted coins/coin type to estimate motor travel distance
    tries = {} # saving tries
    inputConfig = None # InputConfig, input coin types
    outputConfig = None # OutputConfig, output coin types
    
    def __init__(self):
        # the initialization only defines the machines configuration
        self.inputConfig = InputConfig([
            CoinType(10,0),
            CoinType(20,0),
            CoinType(50,0),
            CoinType(100,0),
            CoinType(200,0)
        ])
        self.outputConfig = OutputConfig(CoinType(10,0),CoinType(20,0),CoinType(50,0))
        
        # init tries
        for coinType in self.inputConfig.coinTypes:
            self.tries[coinType] = []
    # get the next CoinType to be initied or None if all initied
    def nextInit(self):
        for coinType in self.inputConfig.coinTypes:
            if len(self.tries[coinType]) < self.initTries: return coinType
        return None
    
    # insert coin by given travel distance d (int) or init coin if doInit (bool) is true 
    # init the way coin types are initialized
    def insert(self,d,doInit):
        if doInit:
            for coinType in self.inputConfig.coinTypes:
                tries = self.tries[coinType]
                if len(tries) < self.initTries:
                    tries.append(d)
                    if len(tries) == self.initTries:
                        coinType.d = int(sum(tries)/self.initTries) # mean aggregation
                    break
            # for k in self.tries:
            #     print(str(k))
            #     for vs in self.tries[k]:
            #         print(str(vs))
        else:
            detectedCoinType = detectInputCoin(self.inputConfig,d)
            self.currentInput+=detectedCoinType.value
            # print("inserted: "+str(detectedCoinType.value))
    
