"""
Face detection and recognition module.
"""

import cv2
import numpy as np
import face_encoder
import config


class FaceDetector:
    """Handles face detection and recognition."""
    
    def __init__(self):
        """Initialize face detector."""
        self.frame_count = 0
        self.last_face_data = []  # Cache last recognition results
    
    def detect_and_recognize(self, frame, known_encodings, known_names, frame_number=0):
        """
        Detect faces in frame and recognize them against known faces.
        
        Args:
            frame: Input frame (BGR format from OpenCV)
            known_encodings: List of known face encodings
            known_names: List of names corresponding to encodings
            frame_number: Current frame number (for logging)
            
        Returns:
            list: List of dicts with face data:
                  {'location': (top, right, bottom, left),
                   'name': str or 'Unknown',
                   'distance': float or None,
                   'confidence': float}
        """
        self.frame_count += 1
        
        # Skip frames for performance, but use cached results
        if self.frame_count % config.FRAME_SKIP != 0:
            return self.last_face_data
        
        # Convert BGR to RGB for face_recognition
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Optionally downscale for faster processing
        if config.SCALE_FACTOR < 1.0:
            small_frame = cv2.resize(
                rgb_frame, 
                (0, 0), 
                fx=config.SCALE_FACTOR, 
                fy=config.SCALE_FACTOR
            )
        else:
            small_frame = rgb_frame
        
        # Detect faces
        face_locations = face_encoder.detect_faces(small_frame)
        
        if not face_locations:
            self.last_face_data = []
            return []
        
        # Scale face locations back if frame was downscaled
        if config.SCALE_FACTOR < 1.0:
            face_locations = [
                (
                    int(top / config.SCALE_FACTOR),
                    int(right / config.SCALE_FACTOR),
                    int(bottom / config.SCALE_FACTOR),
                    int(left / config.SCALE_FACTOR)
                )
                for (top, right, bottom, left) in face_locations
            ]
        
        # Generate encodings for detected faces
        face_encodings = face_encoder.encode_faces(rgb_frame, face_locations)
        
        face_data = []
        
        for i, (face_location, face_encoding) in enumerate(zip(face_locations, face_encodings)):
            name = "Unknown"
            distance = None
            confidence = 0.0
            
            if known_encodings and face_encoding is not None:
                # Compare with known faces
                matches = face_encoder.compare_faces(
                    known_encodings,
                    face_encoding,
                    tolerance=config.RECOGNITION_THRESHOLD
                )
                
                # Calculate distances to find best match
                distances = face_encoder.face_distance(known_encodings, face_encoding)
                
                if matches and len(distances) > 0:
                    # Find best match (lowest distance)
                    best_match_index = np.argmin(distances)
                    best_distance = distances[best_match_index]
                    
                    if matches[best_match_index] and best_distance <= config.RECOGNITION_THRESHOLD:
                        name = known_names[best_match_index]
                        distance = float(best_distance)
                        # Convert distance to confidence (lower distance = higher confidence)
                        confidence = max(0.0, 1.0 - (distance / config.RECOGNITION_THRESHOLD))
            
            face_data.append({
                'location': face_location,
                'name': name,
                'distance': distance,
                'confidence': confidence
            })
        
        # Cache results for skipped frames
        self.last_face_data = face_data
        return face_data
    
    def draw_results(self, frame, face_data):
        """
        Draw bounding boxes and labels on frame.
        
        Args:
            frame: Input frame (BGR format)
            face_data: List of face data dicts from detect_and_recognize
            
        Returns:
            numpy.ndarray: Annotated frame
        """
        annotated_frame = frame.copy()
        
        for face in face_data:
            top, right, bottom, left = face['location']
            name = face['name']
            confidence = face['confidence']
            
            # Choose color based on recognition status
            if name == "Unknown":
                color = config.BOX_COLOR_UNKNOWN
            else:
                color = config.BOX_COLOR_KNOWN
            
            # Draw bounding box with thicker line for better visibility
            cv2.rectangle(annotated_frame, (left, top), (right, bottom), color, 3)
            
            # Prepare label text
            if name != "Unknown" and confidence > 0:
                label = f"{name} ({confidence:.1%})"
            else:
                label = name
            
            # Calculate text size for better positioning
            font = cv2.FONT_ITALIC
            font_scale = 0.7
            thickness = 1
            (text_width, text_height), baseline = cv2.getTextSize(
                label, 
                font, 
                font_scale, 
                thickness
            )
            
            # Draw label background with padding
            label_y = max(top - 10, text_height + 10)
            cv2.rectangle(
                annotated_frame,
                (left, label_y - text_height - 5),
                (left + text_width + 10, label_y + 5),
                config.TEXT_BG_COLOR,
                -1
            )
            
            # Draw label text
            cv2.putText(
                annotated_frame,
                label,
                (left + 5, label_y),
                font,
                font_scale,
                config.TEXT_COLOR,
                thickness
            )
        
        # Draw info panel in top-left corner
        info_y = 25
        line_height = 25
        
        # Background for info panel
        cv2.rectangle(
            annotated_frame,
            (5, 5),
            (200, 60),
            (0, 0, 0),
            -1
        )
        cv2.rectangle(
            annotated_frame,
            (5, 5),
            (200, 60),
            (255, 255, 255),
            1
        )
        
        # Face count
        face_count_text = f"Faces: {len(face_data)}"
        cv2.putText(
            annotated_frame,
            face_count_text,
            (10, info_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )
        
        # Known faces count (if available)
        known_count = sum(1 for face in face_data if face['name'] != "Unknown")
        if known_count > 0:
            known_text = f"Known: {known_count}"
            cv2.putText(
                annotated_frame,
                known_text,
                (10, info_y + line_height),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1
            )
        
        return annotated_frame

