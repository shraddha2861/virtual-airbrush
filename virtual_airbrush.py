import cv2
import mediapipe as mp
import numpy as np
import time
import random

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# Initialize Webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

xp, yp = 0, 0
canvas = None

# Default Paint Settings
current_color = (0, 0, 255)   # Default: Red
brush_thickness = 15          # Default: Medium size
brush_mode = "SOLID"          # Options: "SOLID" or "SPRAY"

WINDOW_NAME = "Ultimate Virtual Airbrush Pro"
cv2.namedWindow(WINDOW_NAME)

while cap.isOpened():
    # Force-check if the window X was clicked via window property
    try:
        if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
            break
    except:
        break  # Break if window property check fails completely

    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape

    if canvas is None:
        canvas = np.zeros((h, w, 3), dtype=np.uint8)

    # ----------------------------------------------------
    # DRAW THE HEADER INTERFACE (Colors, Modes & Sizes)
    # ----------------------------------------------------
    # Colors (0 - 840)
    cv2.rectangle(frame, (0, 0), (140, 80), (0, 0, 255), cv2.FILLED)
    cv2.putText(frame, "RED", (40, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (140, 0), (280, 80), (0, 165, 255), cv2.FILLED)
    cv2.putText(frame, "ORANGE", (160, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (280, 0), (420, 80), (0, 255, 255), cv2.FILLED)
    cv2.putText(frame, "YELLOW", (300, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    cv2.rectangle(frame, (420, 0), (560, 80), (0, 255, 0), cv2.FILLED)
    cv2.putText(frame, "GREEN", (450, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (560, 0), (700, 80), (255, 0, 0), cv2.FILLED)
    cv2.putText(frame, "BLUE", (595, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (700, 0), (840, 80), (255, 0, 255), cv2.FILLED)
    cv2.putText(frame, "PURPLE", (730, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Brush Modes (840 - 1040)
    solid_bg = (0, 200, 0) if brush_mode == "SOLID" else (100, 100, 100)
    cv2.rectangle(frame, (840, 0), (940, 80), solid_bg, cv2.FILLED)
    cv2.putText(frame, "SOLID", (855, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    spray_bg = (0, 200, 0) if brush_mode == "SPRAY" else (100, 100, 100)
    cv2.rectangle(frame, (940, 0), (1040, 80), spray_bg, cv2.FILLED)
    cv2.putText(frame, "SPRAY", (955, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Brush Sizes (1040 - 1280)
    cv2.rectangle(frame, (1040, 0), (1120, 80), (80, 80, 80), cv2.FILLED)
    cv2.putText(frame, "SML", (1060, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (1120, 0), (1200, 80), (50, 50, 50), cv2.FILLED)
    cv2.putText(frame, "MED", (1140, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    cv2.rectangle(frame, (1200, 0), (1280, 80), (20, 20, 20), cv2.FILLED)
    cv2.putText(frame, "LRG", (1220, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # --- PROCESSING OPTIMIZATION ---
    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            lm_list = []
            for id, lm in enumerate(hand_lms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])

            if len(lm_list) != 0:
                x1, y1 = lm_list[8][1], lm_list[8][2]   # Index Tip

                # Track basic finger states
                thumb_up = abs(lm_list[4][1] - lm_list[5][1]) > 50
                index_up = lm_list[8][2] < lm_list[6][2]
                middle_up = lm_list[12][2] < lm_list[10][2]
                ring_up = lm_list[16][2] < lm_list[14][2]
                pinky_up = lm_list[20][2] < lm_list[18][2]

                # --- 1. FLAT WHOLE-HAND ERASER MODE ---
                if thumb_up and index_up and middle_up and ring_up and pinky_up:
                    xp, yp = 0, 0
                    palm_x, palm_y = lm_list[9][1], lm_list[9][2]
                    cv2.circle(frame, (palm_x, palm_y), 60, (100, 100, 100), 3)
                    cv2.circle(canvas, (palm_x, palm_y), 60, (0, 0, 0), cv2.FILLED)

                # --- 2. SELECTION / HOVER MODE (Index + Middle UP) ---
                elif index_up and middle_up and not ring_up and not pinky_up:
                    xp, yp = 0, 0 
                    cv2.circle(frame, (x1, y1), 15, (255, 255, 255), cv2.FILLED)
                    
                    if y1 < 80:
                        # Color selectors
                        if 0 < x1 < 140: current_color = (0, 0, 255)
                        elif 140 < x1 < 280: current_color = (0, 165, 255)
                        elif 280 < x1 < 420: current_color = (0, 255, 255)
                        elif 420 < x1 < 560: current_color = (0, 255, 0)
                        elif 560 < x1 < 700: current_color = (255, 0, 0)
                        elif 700 < x1 < 840: current_color = (255, 0, 255)
                        
                        # Mode Selectors
                        elif 840 < x1 < 940: brush_mode = "SOLID"
                        elif 940 < x1 < 1040: brush_mode = "SPRAY"
                        
                        # Size Selectors
                        elif 1040 < x1 < 1120: brush_thickness = 5
                        elif 1120 < x1 < 1200: brush_thickness = 15
                        elif 1200 < x1 < 1280: brush_thickness = 30

                # --- 3. DRAWING MODE (Only Index UP) ---
                elif index_up and not middle_up and not ring_up and not pinky_up:
                    
                    # If user toggled SPRAY mode on the UI menu
                    if brush_mode == "SPRAY":
                        radius = brush_thickness * 2
                        for _ in range(12):
                            angle = random.uniform(0, 2 * np.pi)
                            dist = random.uniform(0, radius)
                            spray_x = int(x1 + dist * np.cos(angle))
                            spray_y = int(y1 + dist * np.sin(angle))
                            
                            if 0 <= spray_x < w and 0 <= spray_y < h:
                                cv2.circle(canvas, (spray_x, spray_y), random.randint(1, 2), current_color, cv2.FILLED)
                        xp, yp = 0, 0
                    
                    # If user toggled SOLID mode on the UI menu
                    else:
                        cv2.circle(frame, (x1, y1), brush_thickness, current_color, cv2.FILLED)
                        if xp == 0 and yp == 0:
                            xp, yp = x1, y1
                        cv2.line(canvas, (xp, yp), (x1, y1), current_color, brush_thickness)
                        xp, yp = x1, y1
                else:
                    xp, yp = 0, 0
    else:
        xp, yp = 0, 0

    # Merge Layers
    img_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray, 20, 255, cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
    frame = cv2.bitwise_and(frame, img_inv)
    frame = cv2.bitwise_or(frame, canvas)

    # Info UI overlay
    cv2.circle(frame, (40, h - 40), brush_thickness, current_color, cv2.FILLED)
    cv2.putText(frame, f"Mode: {brush_mode} | Size: {brush_thickness}", (80, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Try showing the image frame safely
    try:
        cv2.imshow(WINDOW_NAME, frame)
    except:
        break

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('c'):
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
        xp, yp = 0, 0
    elif key == ord('s'):
        filename = f"artwork_{int(time.time())}.png"
        cv2.imwrite(filename, frame)
        print(f"Artwork saved successfully as {filename}!")

cap.release()
cv2.destroyAllWindows()
