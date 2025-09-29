
from common import *
# detect and return inserted coin (CoinType)
# d: int,timespan in nanoseconds
# config: InputConfig, possible coin types 
def detectInputCoin(config,d):
    minDiff = -1
    minCoinType = None
    for coinType in config.coinTypes:
        newMinDiff = abs(d - coinType.d)
        if minDiff == -1 or newMinDiff < minDiff:
            minDiff = newMinDiff
            minCoinType = coinType
    return minCoinType

