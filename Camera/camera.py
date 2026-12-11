import logging
from typing import Final
import cv2

# Configure logging for clear, timestamped output
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# Application configuration constants
CAMERA_INDEX: Final[int] = 0
WINDOW_NAME: Final[str] = "Camera Feed"
WINDOW_WIDTH: Final[int] = 1080
WINDOW_HEIGHT: Final[int] = 1090
EXIT_KEYS: Final[tuple[int, ...]] = (ord("q"), ord("Q"))


def _is_window_visible(window_name: str) -> bool:
    """Return True if the named OpenCV window still exists and is visible."""
    try:
        return cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def run_camera_session(
    camera_index: int = CAMERA_INDEX,
    window_name: str = WINDOW_NAME,
    width: int = WINDOW_WIDTH,
    height: int = WINDOW_HEIGHT,
) -> None:
    """Open the camera, display live frames in a resizable window, and clean up resources."""
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        logger.error("Unable to open camera at index %d.", camera_index)
        return

    window_created = False
    try:
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, width, height)
        window_created = True

        logger.info(
            "Camera started. Click the '%s' window and press 'q' (or close the window) to exit.",
            window_name,
        )

        while True:
            success, frame = cap.read()
            if not success or frame is None:
                logger.warning("Failed to read frame from camera.")
                break

            # Stop if the user closed the window via the close button
            if not _is_window_visible(window_name):
                logger.info("Window closed by user.")
                window_created = False
                break

            cv2.imshow(window_name, frame)

            key = cv2.waitKey(1) & 0xFF
            if key in EXIT_KEYS:
                logger.info("Exit key ('%s') pressed.", chr(key))
                break

    except KeyboardInterrupt:
        logger.info("Camera session interrupted by user.")
    finally:
        # Always release hardware and GUI resources even if an error occurs
        cap.release()
        if window_created and _is_window_visible(window_name):
            try:
                cv2.destroyWindow(window_name)
            except cv2.error as exc:
                logger.debug("Window already destroyed during cleanup: %s", exc)
        cv2.waitKey(1)
        logger.info("Camera resources released.")


def main() -> None:
    """Run the interactive command-line menu for the camera application."""
    while True:
        print("\n===== Camera Application =====")
        print("1. Start camera")
        print("2. Exit application")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            logger.info("Camera Application is started.")
            run_camera_session()
        elif choice == "2":
            logger.info("Application exited.")
            break
        else:
            logger.warning("Invalid selection '%s'. Please choose 1 or 2.", choice)


if __name__ == "__main__":
    main()