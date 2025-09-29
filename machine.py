#!/usr/bin/env python3

from time import sleep
from threading import Thread

from ev3dev2.sensor.lego import ColorSensor,TouchSensor
from ev3dev2.sensor import INPUT_1,INPUT_2
from ev3dev2.motor import LargeMotor, MediumMotor,OUTPUT_A, OUTPUT_B,OUTPUT_C, SpeedPercent
from ev3dev2.display import Display
from ev3dev2.button import Button

from calcDispenseCoins import calcDispenseCoins
from common import sign
from brain import Brain
from ui import UI

buttons = Button()
screen = Display()
detectionMotor = LargeMotor(OUTPUT_A) # for detecting coin size
dispenseMotor = LargeMotor(OUTPUT_B) # for dispensing coins
placeMotor = MediumMotor(OUTPUT_C) # for placing the dispense motor

touchSensor = TouchSensor(INPUT_1) # for detecting end of coin size
colorSensor = ColorSensor(INPUT_2) # for detecting an inserted coin

brain=Brain()
ui=UI(brain)

# clear screen
def cs():
    print("--cleared screen--")
    screen.clear()


# draw text (lines) at (0,y) left aligned on the screen
def drawText(lines,y):
    print("--draw text--")
    for (i,l) in enumerate(lines):
        print(l)
        screen.text_pixels(l,False,0,y+i*10)
# either switch motor on into given dir or motor off
def toggleMotor(motor,dir):
    if motor.is_running:
        motor.off()
    else:
        motor.on(SpeedPercent(dir*100))

isInitPhase = False
def handleBtnDown(state):
    pass
def handleBtnUp(state):
    pass
def handleBtnLeft(state):
    global isInitPhase, ui
    if isInitPhase:
        toggleMotor(placeMotor,-1)
    elif state: ui.select(-1)
def handleBtnRight(state):
    global isInitPhase, ui
    if isInitPhase:
        toggleMotor(placeMotor,1)
    elif state: ui.select(1)
def handleBtnEnter(state):
    global isInitPhase, ui
    if not state:
        if isInitPhase: isInitPhase=False
        else: ui.buy() 

buttons.on_down = handleBtnDown
buttons.on_up = handleBtnUp
buttons.on_left = handleBtnLeft
buttons.on_right = handleBtnRight
buttons.on_enter = handleBtnEnter

# 1. calibration of coin detection motor
detectionMotor.on_for_rotations(SpeedPercent(-100), 2.5) # whole way + free rotating at the end
detectionMotor.on_for_rotations(SpeedPercent(100), 0.7) # to initial start
detectionStart = detectionMotor.position

# 2. calibration of dispense motor
#  adjust position of the dispense slot coin-"pushes" so the dispense motor can be calibrated
isInitPhase = True
cs() 
drawText([
    "adjust coin dispense positions",
    "-> all dispense slots should",
    "   be opened",
    "-> press middle to continue"],0)
screen.update()
while isInitPhase: buttons.process() # await oke
#  dispense motor
dispenseMotor.on_for_rotations(SpeedPercent(100), 2) # whole way + free rotating at the end
dispenseMotorStartPos = dispenseMotor.position # init position
dispenseDistance = 715 # manually configured
#  make sure the slot coin-"pushers" are correctly initiated
isInitPhase = True
cs()
drawText([
    "adjust coin dispense positions",
    "-> all dispense slots should",
    "   be closed",
    "-> press middle to continue"],0)
screen.update()
while isInitPhase: buttons.process() # await oke

# 3. calibration of motor which places the dispense motor 
#  manually adjust placement motor
isInitPhase = True
while isInitPhase:
    cs() 
    #screen.clear() # for whatever reason the screen gets messed up during key processing, therefore the screen needs to be drawn after key processing
    drawText([
    "adjust dispense motor",
    "-> use left and right button",
    "   to adjust position",
    "-> place it on the middle slot",
    "   (axle of big gear needs to", # when the axle of the big gear aligns with the middle of the slot
    "   be aligned with",
    "   the middle of the slot)",
    "-> use middle button to cntn"],0)
    screen.update()
    buttons.process() # await key change
#  save middle point as pivot
middleSlotPosition = placeMotor.position
#  motor position distance between slots
slotDistance = 1150 # estimated manually

# 4. color sensor calibration
#  the blue brick has smth about (5,20,22)
#  only detecting blue changes with a threshold diff
detectBluePart = colorSensor.rgb[2]
print("color sensor is calibrated to: "+str(colorSensor.rgb))
detectBlueThreshold = 5
# ---
# function updating the running screen
# assuming interactions are !always! sequentially such that theres no need to lock shared ds 
def updateScreen():
    cs()
    #screen.clear()
    drawText([
        "inserted: "+str(brain.currentInput), # display inserted amount
        "------------------------------",
        "selected: '"+ui.selected().name+"'", # display product selection
        "   price: "+str(ui.selected().value),
        "------------------------------",
        "-> press left or right to", # display interaction options -> multiple output options
        "   select a product",
        "-> press the middle button to",
        "   purchase it",
        "-> unlimited product quantity"
    ],0)
    screen.update()
# await a coin and either configure the brain or detect which coin was inserted
# - waits for one coin on brain initialization (initBrain=true)
# - else the function is used in "running" mode (initBrain=false)
# - updates screen in running mode
# - wont return in running mode 
def waitForCoin(initBrain = False):
    while True:
        detectedBlue = colorSensor.rgb[2]
        if detectedBlue < detectBluePart - detectBlueThreshold or detectedBlue > detectBluePart + detectBlueThreshold:
            sleep(0.2) # wait for the coin to fall down
            startPos = detectionMotor.position
            # print("startpos: "+str(startPos))
            detectionMotor.on(SpeedPercent(100))
            touchSensorPressed = False
            while not touchSensorPressed: touchSensorPressed = touchSensor.is_pressed    
            endPos = detectionMotor.position
            detectionMotor.off()
            # print("endpos: "+str(endPos))
            brain.insert(abs(endPos-startPos),initBrain)
            if not initBrain: updateScreen()
            detectionMotor.on_to_position(SpeedPercent(-100),detectionStart-320) # release coin
            sleep(0.2) # coin is slow
            detectionMotor.on_to_position(SpeedPercent(100),detectionStart)
            if initBrain:return
# ---

# 5. coin initialization
#  coin measurements cannot be saved due to the calibration phase
#  therefore doing coin measurements is part of this initialization phase 
while True:
    nxtCoinType = brain.nextInit()
    if nxtCoinType == None: break
    cs()
    #screen.clear()
    drawText(["insert "+str(nxtCoinType.value)+" coin"],0)
    screen.update()
    waitForCoin(True)

# 6. (re)stocking the output coins
isInitPhase = True
cs()
#screen.clear()
lines = ["fill output slots"]
if brain.outputConfig.coinTypeA != None: lines.append("-> left slot: "+ str(brain.outputConfig.coinTypeA.value))
if brain.outputConfig.coinTypeB != None: lines.append("-> middle slot: "+ str(brain.outputConfig.coinTypeB.value))
if brain.outputConfig.coinTypeC != None: lines.append("-> right slot: "+ str(brain.outputConfig.coinTypeC.value))
lines.append("  (regarding frontview)")
lines.append("-> press middle to continue")
drawText(lines,0)
screen.update()
while isInitPhase: buttons.process() # await oke

# 7. running 
# function which will check the ui and update the screen as well as handle dispensing the coins 
def brickActions():
    while True:
        buttons.process()
        updateScreen()
        if ui.bought != None:
            ui.bought = None 
            config=brain.outputConfig
            # get to be dispensed coins
            dispenseCoins = calcDispenseCoins(brain.currentInput,config) 
            # possible path positions in this order
            pathPositions = [brain.outputConfig.coinTypeA,brain.outputConfig.coinTypeB,brain.outputConfig.coinTypeC]
            # create path which contains to be targeted path positions idxs 
            path = []
            # <- (negative rotation)
            # -> (positive rotation)
            for (i,pathPos) in enumerate(pathPositions):
                if dispenseCoins.contains(pathPos): path.append(i)
            currentPathPositionsIdx = 1 # current position as path position idx
            currentMotorPos = middleSlotPosition # current position as motor position
            currentPathIdx = 0 # current position relative to path as idx
            while currentPathIdx < len(path):
                step=path[currentPathIdx]-currentPathPositionsIdx
                currentMotorPos += step * slotDistance 
                currentPathPositionsIdx = path[currentPathIdx]
                currentPathIdx+=1
                if step != 0: placeMotor.on_to_position(SpeedPercent(sign(step)*100),currentMotorPos)
                # release the coins
                for _ in range(dispenseCoins.getAmount(pathPositions[currentPathPositionsIdx])):
                    dispenseMotor.on_to_position(SpeedPercent(-100),dispenseMotorStartPos-dispenseDistance)
                    dispenseMotor.on_to_position(SpeedPercent(100),dispenseMotorStartPos)
            # go back to start position
            last=middleSlotPosition-currentMotorPos
            if last!=0:placeMotor.on_to_position(SpeedPercent(sign(last)*100),middleSlotPosition)
            
            brain.currentInput = 0
            updateScreen()

brickThread=Thread(target=brickActions) #,args=("paramvalue",)
brickThread.daemon = True # if the main thread finishes, this thread should exit as well
brickThread.start()
waitForCoin(False)
