"""
Face encoding module for detecting faces and generating encodings.
"""

import face_recognition
import numpy as np
import cv2


def detect_faces(image):
    """
    Detect face locations in an image.
    
    Args:
        image: Input image (numpy array, RGB format)
        
    Returns:
        list: List of face locations in (top, right, bottom, left) format
    """
    try:
        # face_recognition uses RGB format
        face_locations = face_recognition.face_locations(image)
        return face_locations
    except Exception as e:
        print(f"Error detecting faces: {e}")
        return []


def encode_face(image, face_location=None):
    """
    Generate 128-dimensional encoding for a face.
    
    Args:
        image: Input image (numpy array, RGB format)
        face_location: Optional face location tuple (top, right, bottom, left).
                      If None, uses first detected face.
        
    Returns:
        numpy.ndarray or None: 128-dimensional face encoding
    """
    try:
        if face_location is None:
            # Detect face first
            face_locations = detect_faces(image)
            if not face_locations:
                return None
            face_location = face_locations[0]
        
        # Generate encoding
        encodings = face_recognition.face_encodings(image, [face_location])
        
        if encodings:
            return encodings[0]
        return None
        
    except Exception as e:
        print(f"Error encoding face: {e}")
        return None


def encode_faces(image, face_locations):
    """
    Generate encodings for multiple faces.
    
    Args:
        image: Input image (numpy array, RGB format)
        face_locations: List of face location tuples
        
    Returns:
        list: List of 128-dimensional face encodings
    """
    try:
        if not face_locations:
            return []
        
        encodings = face_recognition.face_encodings(image, face_locations)
        return encodings
        
    except Exception as e:
        print(f"Error encoding faces: {e}")
        return []


def compare_faces(known_encodings, face_encoding, tolerance=0.6):
    """
    Compare a face encoding against known encodings.
    
    Args:
        known_encodings: List of known face encodings
        face_encoding: Face encoding to compare
        tolerance: Distance threshold for matching (default 0.6)
        
    Returns:
        list: List of boolean values indicating matches
    """
    try:
        if not known_encodings or face_encoding is None:
            return []
        
        matches = face_recognition.compare_faces(
            known_encodings, 
            face_encoding, 
            tolerance=tolerance
        )
        return matches
        
    except Exception as e:
        print(f"Error comparing faces: {e}")
        return []


def face_distance(known_encodings, face_encoding):
    """
    Calculate face distances to find best match.
    
    Args:
        known_encodings: List of known face encodings
        face_encoding: Face encoding to compare
        
    Returns:
        numpy.ndarray: Array of distances
    """
    try:
        if not known_encodings or face_encoding is None:
            return np.array([])
        
        distances = face_recognition.face_distance(known_encodings, face_encoding)
        return distances
        
    except Exception as e:
        print(f"Error calculating face distance: {e}")
        return np.array([])

