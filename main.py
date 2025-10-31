import time
import cv2
from cvzone.HandTrackingModule import HandDetector
import pyttsx3
import speech_recognition as sr
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
import selenium.webdriver as webdriver

cap = cv2.VideoCapture(0)
detector = HandDetector(detectionCon=0.8, maxHands=2)

debounce = True
acceptPos = []
count = 0

cx, cy, width, height = 100,100,200,200

devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)

volume = cast(interface, POINTER(IAudioEndpointVolume))

recogEngine = pyttsx3.init()
voices = recogEngine.getProperty('voices')
recogEngine.setProperty('voices',voices[1].id)

recog = sr.Recognizer()

keep_on = False

while True:

    current_volume = volume.GetMasterVolumeLevelScalar()
    current_volume = round(current_volume*100)
    success,img = cap.read()
    img = cv2.flip(img,1)
    hands, img = detector.findHands(img,flipType=False,draw=False)

    box = cv2.rectangle(img, (cx, cy), (width, height), (255, 78, 255), cv2.FILLED)

    if hands:
        hand1 = hands[0]
        lmList = hand1["lmList"]
        select = lmList[8]

        if keep_on == True:
            length, _, _ = detector.findDistance(lmList[8][:2], lmList[4][:2])

            if length < 100 and length > 0:
                length = length / 100
                if length >= 0.27:
                    volume.SetMasterVolumeLevelScalar(length, None)
                else:
                    volume.SetMasterVolumeLevelScalar(0, None)

        if lmList[8][2] > -67:

            if cx < select[0] < width and cy < select[1] < height:
                box = cv2.rectangle(img, (cx, cy), (width, height), (0, 128, 0), 3)

                if debounce == True:
                    acceptPos.append(select[2])
                    debounce = False

                if (acceptPos[0] - select[2] > 15):
                    print("click")

                    for i in reversed(range(0,current_volume)):
                        i = i / 100
                        time.sleep(0.01)
                        volume.SetMasterVolumeLevelScalar(i,None)

                    with sr.Microphone() as source:
                        text = recog.listen(source)

                    try:
                        command = recog.recognize_google(text)
                        command = str.lower(command)

                        if command == "open google":
                            driver = webdriver.Edge()
                            driver.get("https://google.com/")
                            for i in range(0, 50):
                                i = i / 100
                                time.sleep(0.01)
                                volume.SetMasterVolumeLevelScalar(i, None)
                            recogEngine.say("Opening Google")
                            recogEngine.runAndWait()

                        if command == "open sound control":
                            keep_on = True
                            for i in range(0, 50):
                                i = i / 100
                                time.sleep(0.01)
                                volume.SetMasterVolumeLevelScalar(i, None)

                            recogEngine.say("Sound control enabled")
                            recogEngine.runAndWait()

                        if command == "close sound control":
                            keep_on = False
                            for i in reversed(range(0, current_volume)):
                                i = i / 100
                                time.sleep(0.01)
                                volume.SetMasterVolumeLevelScalar(i, None)
                            recogEngine.say("Sound control disabled")
                            recogEngine.runAndWait()

                    except sr.UnknownValueError:
                        print("Cannot understand")
                    except sr.RequestError as e:
                        print("Request error; {0}".format(e))

            else:
                debounce = True
                acceptPos.clear()

    cv2.imshow("Drag", img)
    cv2.waitKey(1)
