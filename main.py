"""
Main application entry point for facial recognition system.
"""

import cv2
import os
import time
from datetime import datetime
import camera
import face_detector
import face_encoder
import database
import config


class FacialRecognitionApp:
    """Main application class."""
    
    def __init__(self):
        """Initialize application components."""
        self.camera = camera.Camera()
        self.face_detector = face_detector.FaceDetector()
        self.db = database.FaceDatabase()
        self.running = False
        self.known_encodings = []
        self.known_names = []
        self.frame_number = 0
        self.last_captured_person = None  # Track last person to avoid duplicate photos
        self._ensure_photos_dir()
        self.load_known_faces()
    
    def _ensure_photos_dir(self):
        """Ensure photos directory exists."""
        if not os.path.exists(config.PHOTOS_DIR):
            os.makedirs(config.PHOTOS_DIR, exist_ok=True)
    
    def load_known_faces(self):
        """Load all known faces from database."""
        self.known_encodings, self.known_names = self.db.get_known_encodings()
        print(f"Loaded {len(self.known_names)} known faces from database")
    
    def register_face(self, frame, batch_mode=False):
        """
        Register a new face from the current frame.
        
        Args:
            frame: Current video frame
            batch_mode: If True, capture multiple frames for better accuracy
        """
        print("\n=== Face Registration ===")
        
        # Prompt for name first
        name = input("Enter person's name: ").strip()
        
        if not name:
            print("Error: Name cannot be empty")
            return False
        
        if batch_mode:
            print(f"\nBatch registration: Capturing {config.BATCH_REGISTRATION_COUNT} frames...")
            print("Please keep your face in the frame and move slightly.")
            encodings = []
            
            for i in range(config.BATCH_REGISTRATION_COUNT):
                print(f"  Capturing frame {i+1}/{config.BATCH_REGISTRATION_COUNT}...", end='\r')
                
                # Get fresh frame
                ret, capture_frame = self.camera.get_frame()
                if not ret:
                    print(f"\nError: Could not capture frame {i+1}")
                    continue
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(capture_frame, cv2.COLOR_BGR2RGB)
                
                # Detect faces
                face_locations = face_encoder.detect_faces(rgb_frame)
                
                if not face_locations or len(face_locations) > 1:
                    print(f"\nWarning: Frame {i+1} skipped (no face or multiple faces)")
                    continue
                
                # Generate encoding
                encoding = face_encoder.encode_face(rgb_frame, face_locations[0])
                if encoding is not None:
                    encodings.append(encoding)
                
                # Small delay between captures
                time.sleep(0.2)
            
            print(f"\nCaptured {len(encodings)} valid encodings.")
            
            if not encodings:
                print("Error: No valid encodings captured")
                return False
            
            # Save all encodings
            saved_count = 0
            for encoding in encodings:
                face_id = self.db.save_face(name, encoding)
                if face_id:
                    saved_count += 1
            
            if saved_count > 0:
                self.load_known_faces()
                print(f"Successfully registered {name} with {saved_count} encodings!")
                return True
            else:
                print("Error: Failed to save encodings to database")
                return False
        else:
            # Single frame registration (original behavior)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_encoder.detect_faces(rgb_frame)
            
            if not face_locations:
                print("Error: No faces detected in frame")
                return False
            
            if len(face_locations) > 1:
                print(f"Error: Multiple faces detected ({len(face_locations)}). Please ensure only one face is visible.")
                return False
            
            face_location = face_locations[0]
            encoding = face_encoder.encode_face(rgb_frame, face_location)
            
            if encoding is None:
                print("Error: Could not generate face encoding")
                return False
            
            face_id = self.db.save_face(name, encoding)
            
            if face_id:
                self.load_known_faces()
                print(f"Successfully registered: {name}")
                return True
            else:
                print("Error: Failed to save face to database")
                return False
    
    def show_statistics(self):
        """Display system statistics."""
        stats = self.db.get_recognition_stats(hours=24)
        print("\n=== System Statistics ===")
        print(f"Unique people registered: {self.db.get_person_count()}")
        print(f"Total face encodings: {self.db.get_face_count()}")
        print(f"Recognitions (last 24h): {stats.get('total_recognitions', 0)}")
        print(f"Unique people seen (last 24h): {stats.get('unique_people', 0)}")
        print(f"Avg confidence (last 24h): {stats.get('avg_confidence', 0):.2%}")
        print(f"Recognition threshold: {config.RECOGNITION_THRESHOLD}")
        print(f"Camera resolution: {config.FRAME_WIDTH}x{config.FRAME_HEIGHT}")
        print(f"Frame skip: {config.FRAME_SKIP}")
        print("========================\n")
    
    def capture_photo(self, frame, person_name, confidence):
        """
        Save a photo when a face is recognized.
        
        Args:
            frame: Current video frame
            person_name: Name of recognized person
            confidence: Confidence score
        """
        # Avoid capturing duplicate photos of the same person too quickly
        if self.last_captured_person == person_name:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = person_name.replace(" ", "_").replace("/", "_")
            filename = f"{safe_name}_{timestamp}_{confidence:.2f}.jpg"
            filepath = os.path.join(config.PHOTOS_DIR, filename)
            
            cv2.imwrite(filepath, frame)
            self.last_captured_person = person_name
        except Exception as e:
            print(f"Error saving photo: {e}")
    
    def run(self):
        """Main application loop."""
        # Start camera
        if not self.camera.start():
            print("Failed to start camera. Exiting.")
            return
        
        self.running = True
        print("\n=== Facial Recognition System ===")
        print("Controls:")
        print("  'r' - Register new face (single frame)")
        print("  'b' - Batch register (capture 5 frames)")
        print("  's' - Show statistics")
        print("  'e' - Export recognition logs to CSV")
        print("  'q' - Quit application")
        print("================================\n")
        
        # Create window with properties for stable display
        window_name = 'Facial Recognition System'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, config.FRAME_WIDTH, config.FRAME_HEIGHT)
        
        try:
            while self.running:
                # Get frame
                ret, frame = self.camera.get_frame()
                
                if not ret:
                    print("Error: Could not read frame from camera")
                    break
                
                # Always process frame to ensure smooth display
                # Detect and recognize faces
                face_data = self.face_detector.detect_and_recognize(
                    frame,
                    self.known_encodings,
                    self.known_names,
                    self.frame_number
                )
                
                # Log recognitions and capture photos
                for face in face_data:
                    if face['name'] != "Unknown" and face['confidence'] > 0.7:
                        # Log recognition
                        self.db.log_recognition(
                            face['name'],
                            face['confidence'],
                            self.frame_number
                        )
                        # Capture photo (with throttling)
                        self.capture_photo(frame, face['name'], face['confidence'])
                
                # Reset last captured person after some frames
                if self.frame_number % 30 == 0:
                    self.last_captured_person = None
                
                # Draw results (always draws, even if face_data is empty)
                annotated_frame = self.face_detector.draw_results(frame, face_data)
                
                # Display frame - always show something
                cv2.imshow(window_name, annotated_frame)
                
                # Increment frame number
                self.frame_number += 1
                
                # Handle keyboard input (non-blocking)
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("Quitting application...")
                    break
                elif key == ord('r'):
                    # Register new face (single frame)
                    self.register_face(frame, batch_mode=False)
                elif key == ord('b'):
                    # Batch register (multiple frames)
                    self.register_face(frame, batch_mode=True)
                elif key == ord('s'):
                    # Show statistics
                    self.show_statistics()
                elif key == ord('e'):
                    # Export logs
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    csv_path = f"data/recognition_logs_{timestamp}.csv"
                    if self.db.export_logs_to_csv(csv_path, hours=None):
                        print(f"Logs exported to {csv_path}")
                    else:
                        print("Failed to export logs")
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        finally:
            # Cleanup
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        self.running = False
        self.camera.release()
        self.db.close()
        # Give time for window to close gracefully
        cv2.waitKey(100)
        cv2.destroyAllWindows()
        print("Application closed")


def main():
    """Application entry point."""
    app = FacialRecognitionApp()
    app.run()


if __name__ == "__main__":
    main()

