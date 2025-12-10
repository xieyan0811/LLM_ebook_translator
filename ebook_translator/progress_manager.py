"""
Translation Progress Management Module
"""
import os
import json


class ProgressManager:
    """Manage translation progress for resume capability (format-agnostic)"""
    
    def __init__(self, progress_file):
        self.progress_file = progress_file
    
    def save_progress(self, items_data, current_idx):
        """
        Save translation progress
        
        Args:
            items_data: List of dicts containing item data (format-agnostic)
                       Each dict should have: title, file_name, content
            current_idx: Current chapter index
        """
        progress = {
            'current_idx': current_idx,
            'translated_count': len(items_data),
            'items': items_data
        }
        with open(self.progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)
        print(f'Progress saved: {current_idx} chapters translated')
    
    def load_progress(self):
        """
        Load translation progress
        
        Returns:
            Progress dict or None if no progress file exists
        """
        if not os.path.exists(self.progress_file):
            return None
        
        try:
            with open(self.progress_file, 'r', encoding='utf-8') as f:
                progress = json.load(f)
            print(f'Progress file found, {progress["current_idx"]} chapters already translated')
            return progress
        except Exception as e:
            print(f'Failed to load progress file: {e}')
            return None
    
    def cleanup(self):
        """Delete progress file"""
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
            print(f'Progress file deleted')
    
    def get_start_index(self, progress):
        """Get the index to start/resume translation from"""
        if progress:
            return progress['current_idx']
        return 0
