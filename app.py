import cv2
import mediapipe as mp
from playsound import playsound
import threading

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Map gestures to sound files
SOUND_MAP = {
    "Hello": "sound/hello.mp3",
    "Yes": "sound/yes.mp3",
    "No": "sound/no.mp3",
    "Thank You": "sound/thankyou.mp3",
    "Goodbye": "sound/goodbye.mp3"
}

# Determine which fingers are up
def fingers_up(hand_landmarks, hand_label="Right"):
    fingers = []

    # Thumb: check left/right hand
    if hand_label == "Right":
        fingers.append(1 if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x else 0)
    else:
        fingers.append(1 if hand_landmarks.landmark[4].x > hand_landmarks.landmark[3].x else 0)

    # Other fingers: tip vs PIP joint
    for tip_id in [8, 12, 16, 20]:
        fingers.append(1 if hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[tip_id - 2].y else 0)
    return fingers

# Recognize gesture
def recognize_gesture(hand_landmarks, hand_label="Right"):
    f = fingers_up(hand_landmarks, hand_label)

    if f == [1,0,0,0,0]:
        return "Hello"
    if f[1]==1 and f[0]==0 and f[2:]==[0,0,0]:
        return "Yes"
    if f[0]==1 and f[1]==1 and f[2:]==[0,0,0]:
        return "No"
    if f == [1,1,1,1,1]:
        return "Thank You"
    if f == [0,0,0,0,0]:
        return "Goodbye"
    return ""

# Play sound in a separate thread (non-blocking)
def play_sound(gesture):
    if gesture in SOUND_MAP:
        sound_file = SOUND_MAP[gesture]
        threading.Thread(target=playsound, args=(sound_file,), daemon=True).start()

# Main loop
def main():
    cap = cv2.VideoCapture(0)
    last_text = ""

    with mp_hands.Hands(min_detection_confidence=0.7,
                        min_tracking_confidence=0.7,
                        max_num_hands=1) as hands:

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture_text = ""
            if results.multi_hand_landmarks:
                for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    hand_label = results.multi_handedness[idx].classification[0].label
                    gesture_text = recognize_gesture(hand_landmarks, hand_label)

            # If new gesture detected, update text and play sound
            if gesture_text and gesture_text != last_text:
                last_text = gesture_text
                play_sound(last_text)

            # Show text on screen
            if last_text:
                cv2.putText(frame, last_text, (50, 70), cv2.FONT_HERSHEY_SIMPLEX,
                            2, (0, 255, 0), 3)

            cv2.imshow("Hand Sign → Text & Sound", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
