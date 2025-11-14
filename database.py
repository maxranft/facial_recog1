"""
Database module for storing and retrieving face encodings.
"""

import sqlite3
import pickle
import numpy as np
from datetime import datetime
import os
import config


class FaceDatabase:
    """Manages SQLite database for face encodings."""
    
    def __init__(self, db_path=None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file (default from config)
        """
        self.db_path = db_path if db_path else config.DB_PATH
        self.conn = None
        self._ensure_data_dir()
        self._init_database()
    
    def _ensure_data_dir(self):
        """Ensure data directory exists."""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
    
    def _init_database(self):
        """Initialize database connection and create tables if needed."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            cursor = self.conn.cursor()
            
            # Create faces table (supports multiple encodings per person)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS faces (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    encoding BLOB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create recognition logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recognition_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_name TEXT,
                    confidence REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    frame_number INTEGER
                )
            ''')
            
            # Create index for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_recognition_timestamp 
                ON recognition_logs(timestamp)
            ''')
            
            self.conn.commit()
            print(f"Database initialized at {self.db_path}")
            
        except Exception as e:
            print(f"Error initializing database: {e}")
            if self.conn:
                self.conn.close()
            self.conn = None
    
    def _encode_encoding(self, encoding):
        """Serialize numpy array encoding to bytes."""
        return pickle.dumps(encoding)
    
    def _decode_encoding(self, blob):
        """Deserialize bytes to numpy array encoding."""
        return pickle.loads(blob)
    
    def save_face(self, name, encoding):
        """
        Save a face encoding to the database.
        
        Args:
            name: Person's name
            encoding: 128-dimensional face encoding (numpy array)
            
        Returns:
            int or None: ID of inserted face, or None on error
        """
        if self.conn is None:
            print("Database connection not available")
            return None
        
        try:
            cursor = self.conn.cursor()
            encoded_data = self._encode_encoding(encoding)
            
            cursor.execute('''
                INSERT INTO faces (name, encoding)
                VALUES (?, ?)
            ''', (name, encoded_data))
            
            self.conn.commit()
            face_id = cursor.lastrowid
            print(f"Face saved: {name} (ID: {face_id})")
            return face_id
            
        except Exception as e:
            print(f"Error saving face: {e}")
            self.conn.rollback()
            return None
    
    def get_all_faces(self):
        """
        Retrieve all faces from the database.
        
        Returns:
            list: List of tuples (id, name, encoding)
        """
        if self.conn is None:
            return []
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT id, name, encoding FROM faces')
            rows = cursor.fetchall()
            
            faces = []
            for row in rows:
                face_id, name, encoding_blob = row
                encoding = self._decode_encoding(encoding_blob)
                faces.append((face_id, name, encoding))
            
            return faces
            
        except Exception as e:
            print(f"Error retrieving faces: {e}")
            return []
    
    def get_known_encodings(self):
        """
        Get all face encodings and names for recognition.
        Groups multiple encodings per person and averages them.
        
        Returns:
            tuple: (encodings: list, names: list)
        """
        faces = self.get_all_faces()
        if not faces:
            return [], []
        
        # Group encodings by name
        person_encodings = {}
        for face_id, name, encoding in faces:
            if name not in person_encodings:
                person_encodings[name] = []
            person_encodings[name].append(encoding)
        
        # Average encodings per person for better accuracy
        encodings = []
        names = []
        
        for name, encoding_list in person_encodings.items():
            if len(encoding_list) == 1:
                # Single encoding
                encodings.append(encoding_list[0])
                names.append(name)
            else:
                # Average multiple encodings
                avg_encoding = np.mean(encoding_list, axis=0)
                encodings.append(avg_encoding)
                names.append(name)
        
        return encodings, names
    
    def get_all_encodings_per_person(self):
        """
        Get all encodings grouped by person (for advanced matching).
        
        Returns:
            dict: {person_name: [encoding1, encoding2, ...]}
        """
        faces = self.get_all_faces()
        person_encodings = {}
        
        for face_id, name, encoding in faces:
            if name not in person_encodings:
                person_encodings[name] = []
            person_encodings[name].append(encoding)
        
        return person_encodings
    
    def delete_face(self, face_id):
        """
        Delete a face from the database.
        
        Args:
            face_id: ID of face to delete
            
        Returns:
            bool: True if successful, False otherwise
        """
        if self.conn is None:
            return False
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM faces WHERE id = ?', (face_id,))
            self.conn.commit()
            
            if cursor.rowcount > 0:
                print(f"Face deleted: ID {face_id}")
                return True
            else:
                print(f"Face not found: ID {face_id}")
                return False
                
        except Exception as e:
            print(f"Error deleting face: {e}")
            self.conn.rollback()
            return False
    
    def get_face_count(self):
        """Get total number of face encodings in database."""
        if self.conn is None:
            return 0
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM faces')
            count = cursor.fetchone()[0]
            return count
        except Exception as e:
            print(f"Error getting face count: {e}")
            return 0
    
    def get_person_count(self):
        """Get number of unique people in database."""
        if self.conn is None:
            return 0
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT COUNT(DISTINCT name) FROM faces')
            count = cursor.fetchone()[0]
            return count
        except Exception as e:
            print(f"Error getting person count: {e}")
            return 0
    
    def log_recognition(self, person_name, confidence, frame_number=None):
        """
        Log a recognition event.
        
        Args:
            person_name: Name of recognized person (or 'Unknown')
            confidence: Confidence score
            frame_number: Optional frame number
        """
        if self.conn is None:
            return
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO recognition_logs (person_name, confidence, frame_number)
                VALUES (?, ?, ?)
            ''', (person_name, confidence, frame_number))
            self.conn.commit()
        except Exception as e:
            print(f"Error logging recognition: {e}")
    
    def get_recognition_stats(self, hours=24):
        """
        Get recognition statistics for the last N hours.
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            dict: Statistics including total recognitions, unique people, etc.
        """
        if self.conn is None:
            return {}
        
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    COUNT(DISTINCT person_name) as unique_people,
                    AVG(confidence) as avg_confidence
                FROM recognition_logs
                WHERE timestamp >= datetime('now', '-' || ? || ' hours')
            ''', (hours,))
            
            row = cursor.fetchone()
            return {
                'total_recognitions': row[0] or 0,
                'unique_people': row[1] or 0,
                'avg_confidence': row[2] or 0.0
            }
        except Exception as e:
            print(f"Error getting recognition stats: {e}")
            return {}
    
    def export_logs_to_csv(self, filepath, hours=24):
        """
        Export recognition logs to CSV file.
        
        Args:
            filepath: Path to output CSV file
            hours: Number of hours to export (None for all)
        """
        if self.conn is None:
            return False
        
        try:
            import csv
            cursor = self.conn.cursor()
            
            if hours:
                cursor.execute('''
                    SELECT person_name, confidence, timestamp, frame_number
                    FROM recognition_logs
                    WHERE timestamp >= datetime('now', '-' || ? || ' hours')
                    ORDER BY timestamp DESC
                ''', (hours,))
            else:
                cursor.execute('''
                    SELECT person_name, confidence, timestamp, frame_number
                    FROM recognition_logs
                    ORDER BY timestamp DESC
                ''')
            
            rows = cursor.fetchall()
            
            with open(filepath, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['Person Name', 'Confidence', 'Timestamp', 'Frame Number'])
                writer.writerows(rows)
            
            print(f"Exported {len(rows)} recognition logs to {filepath}")
            return True
        except Exception as e:
            print(f"Error exporting logs: {e}")
            return False
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            print("Database connection closed")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

