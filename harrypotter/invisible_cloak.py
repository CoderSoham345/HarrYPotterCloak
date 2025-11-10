import cv2
import numpy as py

# Use DirectShow on Windows for stable camera access
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# -------- CAPTURE CLEAN BACKGROUND (No Cloak in Frame) --------
print("Stand OUT of the camera frame for 3 seconds...")
background = None

for i in range(60):  # 60 frames (~2-3 sec)
    ret, bg_frame = cap.read()
    if not ret:
        continue
    bg_frame = cv2.flip(bg_frame, 1)
    background = bg_frame

print("Background captured ✅")
# ---------------------------------------------------------------

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # mirror view
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # ---- TIGHTER RED RANGE (More accurate cloak detection) ----
    lower_red1 = py.array([0, 155, 80])
    upper_red1 = py.array([10, 255, 255])

    lower_red2 = py.array([170, 155, 80])
    upper_red2 = py.array([180, 255, 255])

    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)

    red_mask = mask1 + mask2

    kernel = py.ones((3, 3), py.uint8)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel, iterations=2)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_DILATE, kernel, iterations=1)

    # Background where cloak is present
    cloak_area = cv2.bitwise_and(background, background, mask=red_mask)

    # Current frame where cloak is NOT present
    red_free = cv2.bitwise_not(red_mask)
    visible_area = cv2.bitwise_and(frame, frame, mask=red_free)

    final_output = cv2.add(cloak_area, visible_area)

    cv2.imshow("Invisibility Cloak 🧙‍♂️", final_output)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

