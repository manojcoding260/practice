import cv2

def start_cam():
    cap = cv2.VideoCapture(index=0)
    if not cap.isOpened():
        print("Camera is not opened")
        return
    window_name = "Camera"
    cv2.namedWindow(winname=window_name,flags=cv2.WINDOW_AUTOSIZE)
    cv2.resizeWindow(winname=window_name,width=1080,height=1090)
    print("Camera Started Press 'q' or 'X' to stop ")
    while True:
        sucess,img=cap.read()
        if not sucess:
            print("Camera is ot opened")
            return 
        cv2.imshow(window_name,img)
        key = cv2.waitKey(delay=1) & 0xFF
        if key == ord('q')or key == 27:
            break
        if cv2.WindowPropertyFlags(window_name,cv2.WND_PROP_VISIBLE):
            break
    cap.release()
    cv2.destroyAllWindows()
    print("Closed all Window")
        



def main():
    while True:
        print(f"=====Camera Application====== \n Press '1' for Start the Application \n Press '2' for Exit the Appilcation")
        choice:int = int(input(f"Enter the Choice : \n"))

        if choice == 1:
            start_cam()
        elif choice == 2:
            print("Application is exited")
            break
        else:
            print(" Invalid Input ")

if __name__ == "__main__":
    main()