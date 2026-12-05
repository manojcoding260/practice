import cv2

def start_camera():
    cap = cv2.VideoCapture(index=0)

    if not cap.isOpened():
        print("Camera could not be opened.")
        return

    window_name = "Camera"

    # Create a resizable window
    cv2.namedWindow(winname=window_name, flags=cv2.WINDOW_NORMAL)

    # Set window size to 1080 x 1090
    cv2.resizeWindow(winname=window_name, width=1080, height=1090)

    print("Camera started. Press 'q' or click X to exit.")

    while True:
        success, img = cap.read()

        if not success:
            print("Failed to read camera frame.")
            break

        cv2.imshow(winname=window_name, mat=img)

        key = cv2.waitKey(delay=1) & 0xFF

        if key == ord('q'):
            break

        if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Camera closed.")


def main():
    while True:
        print("\n===== Camera Application =====")
        print("1. Start camera")
        print("2. Exit application")

        choice = input("Enter your choice: ")

        if choice == "1":
            start_camera()
        elif choice == "2":
            print("Application exited.")
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")


if __name__ == "__main__":
    main()