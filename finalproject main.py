import cv2
import os
import time
import pyautogui
import mediapipe as mp

# ========== SETTINGS ==========
AUTHORIZED_KEY = "Ge97h-"
ppt_file = r"C:\Users\ARIVUSUDAR\OneDrive\Desktop\presentation.pptx"

qr_verified = False
gesture_active = False
last_slide_time = 0
slide_delay = 1.2
last_zoom_time = 0
zoom_delay = 1.0

# ========== Mediapipe Setup ==========
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8,
    max_num_hands=1
)
mp_draw = mp.solutions.drawing_utils

# ========== Camera ==========
cap = cv2.VideoCapture(0)
qr_detector = cv2.QRCodeDetector()

print("Show QR Code to start...")

# ===============================
# Helper functions
# ===============================
def fingers_up(hand_landmarks):
    tips = [4,8,12,16,20]
    fingers = []

    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0]-1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    for tip in tips[1:]:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip-2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

def show_label(img, text, color=(0,255,0)):
    cv2.rectangle(img, (10,10), (400,60), (0,0,0), -1)
    cv2.putText(img, text, (20,45),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

# ===============================
# MAIN LOOP
# ===============================
while True:
    ret, img = cap.read()
    if not ret:
        continue

    img = cv2.flip(img, 1)
    h, w, _ = img.shape
    screen_w, screen_h = pyautogui.size()

    # =================================
    # STEP 1: QR VERIFICATION
    # =================================
    if not qr_verified:
        data, bbox, _ = qr_detector.detectAndDecode(img)

        if data and AUTHORIZED_KEY in data:
            print("QR Verified!")
            qr_verified = True

            if os.path.exists(ppt_file):
                os.startfile(ppt_file)
                time.sleep(5)
                pyautogui.press("f5")
                gesture_active = True
            else:
                print("PPT not found")

        show_label(img, "Show Authorized QR", (0,0,255))


           # =================================
           # STEP 2: GESTURE CONTROL
           # =================================
            elif gesture_active:
              rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
              result = hands.process(rgb)

           if result.multi_hand_landmarks and result.multi_handedness:
               for hand_landmarks, hand_handedness in zip(
                  result.multi_hand_landmarks,
                  result.multi_handedness):

               if hand_handedness.classification[0].label != 'Right':
                   continue

                mp_draw.draw_landmarks(img, hand_landmarks,
                                   mp_hands.HAND_CONNECTIONS)

                fingers = fingers_up(hand_landmarks)

            # ================= NEXT SLIDE =================
            if fingers == [0,1,0,0,0] and time.time()-last_slide_time > slide_delay:
                pyautogui.press('right')
                show_label(img,"NEXT SLIDE")
                last_slide_time = time.time()

            # ================= PREVIOUS SLIDE =================
            elif fingers == [0,1,1,0,0] and time.time()-last_slide_time > slide_delay:
                pyautogui.press('left')
                show_label(img,"PREVIOUS SLIDE",(255,0,0))
                last_slide_time = time.time()

            # ================= ZOOM IN =================
            elif fingers == [1,1,0,0,0] and time.time()-last_zoom_time > zoom_delay:
                pyautogui.hotkey('ctrl','+')
                show_label(img,"ZOOM IN",(255,255,0))
                last_zoom_time = time.time()

            # ================= ZOOM OUT =================
            elif fingers == [1,1,1,0,0] and time.time()-last_zoom_time > zoom_delay:
                pyautogui.hotkey('ctrl','-')
                show_label(img,"ZOOM OUT",(0,255,255))
                last_zoom_time = time.time()


                    cv2.imshow("Gesture Controller", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
                   
