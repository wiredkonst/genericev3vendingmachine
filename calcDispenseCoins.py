from common import *

# to be dispensed coins
class DispenseCoins:
    # list of tuples where 0: cointype, 1: amount
    coins = []
    def __init__(self):
        self.coins = []
    # add CoinType coinType with int amount to the to be dispensed coins     
    def add(self,coinType,amount):
        self.coins.append((coinType,amount))
    # get amount of given cointype
    def getAmount(self,coinType):
        for (ct,n) in self.coins:
            if ct == coinType: return n
        return 0
    # if coinType is contained
    def contains(self,coinType):
        for (ct,n) in self.coins:
            if ct == coinType: return True
        return False
    # to string
    def str(self):
        s=""
        for (ct,n) in self.coins:
            s+=" "+str(n)+"x"+str(ct.value)
        return s
# returns coins (DispenseCoins) which are in total sum remainingValue
# remainingValue:int
# config:OutputConfig
def calcDispenseCoins(remainingValue,config):
    orderedCoinTypes=[ct for ct in [config.coinTypeA,config.coinTypeB,config.coinTypeC] if ct != None]
    orderedCoinTypes.sort(key=lambda x : x.value,reverse=True)
    coins=DispenseCoins()
    rValue=remainingValue
    for coinType in orderedCoinTypes:
        amount=int(rValue/coinType.value)
        if amount > 0: 
            coins.add(coinType,amount)
            rValue-=amount*coinType.value
    return coins