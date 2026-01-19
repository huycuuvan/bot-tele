import requests
import csv
import io
import logging

logger = logging.getLogger(__name__)

class SheetManager:
    def __init__(self):
        self.cached_users = {} # {user_id: status}

    def parse_sheet_id(self, url):
        """Extracts the Sheet ID from a standard Google Sheets URL."""
        # Standard URL: https://docs.google.com/spreadsheets/d/LONG_ID/edit...
        if "/d/" in url:
            start = url.find("/d/") + 3
            end = url.find("/", start)
            if end == -1:
                return url[start:]
            return url[start:end]
        return url

    def fetch_data(self, sheet_url):
        """Fetches data from the public Google Sheet and returns a list of dicts."""
        if not sheet_url:
            return []

        sheet_id = self.parse_sheet_id(sheet_url)
        export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
        
        try:
            response = requests.get(export_url, timeout=10)
            if response.status_code == 200:
                # Parse CSV
                csv_data = response.content.decode('utf-8')
                reader = csv.DictReader(io.StringIO(csv_data))
                rows = list(reader)
                
                # Normalize keys (strip whitespace)
                normalized_rows = []
                for row in rows:
                    new_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
                    normalized_rows.append(new_row)
                
                # Update cache
                self._update_cache(normalized_rows)
                return normalized_rows
            else:
                logger.error(f"Failed to fetch sheet: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error fetching sheet: {e}")
            return []

    def _update_cache(self, rows):
        """Updates the local cache for fast lookup."""
        new_cache = {}
        for row in rows:
            # Expecting columns like 'id user', 'status', 'name'
            # Normalized keys: 'id user', 'status'
            user_id = row.get('id user') or row.get('id') or row.get('user_id')
            status = row.get('status')
            
            if user_id:
                try:
                    # Ensure user_id is integer for comparison with Telethon
                    new_cache[int(user_id)] = status.lower() if status else 'inactive'
                except ValueError:
                    pass # Invalid ID format
        
        self.cached_users = new_cache
        logger.info(f"Updated user cache: {len(self.cached_users)} users found.")

    def check_permission(self, user_id):
        """
        Checks if a user is allowed to get a reply.
        Returns: True if status is 'active', False otherwise.
        """
        # If no sheet is configured, maybe default to allow? Or deny?
        # Requirement: "filter xem status nào active thì mới rep" -> Default Deny if not found?
        # Let's assume if cache is empty (no sheet), we might allow all (legacy behavior) or deny all.
        # But logically, if a sheet is enforced, we deny if not active.
        
        if not self.cached_users:
            # If no data loaded yet, strict mode: deny, or loose mode: allow.
            # Let's return True if no sheet configured to keep backward compatibility?
            # But the UI will set the sheet.
            return True 

        status = self.cached_users.get(int(user_id), 'inactive')
        return status == 'active'

# Singleton instance
sheet_manager = SheetManager()
