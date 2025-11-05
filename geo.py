"""
Geo class for geocoding GPS coordinates using Yandex API
"""
import requests
import json


class Geo:
    """Geocoding handler using Yandex Maps API"""

    def __init__(self, api_key, max_queries=3000):
        """
        Initialize geocoding handler

        Args:
            api_key: Yandex API key
            max_queries: Maximum number of API queries per run
        """
        self.api_key = api_key
        self.max_queries = max_queries
        self.geo_data = {}
        self.count = 0
        self.db = None

    def gps2num(self, coord_part):
        """
        Convert GPS coordinate part to decimal number

        Args:
            coord_part: Coordinate part as string (e.g., "123/456")

        Returns:
            float: Decimal representation
        """
        if isinstance(coord_part, (int, float)):
            return float(coord_part)

        parts = str(coord_part).split('/')

        if len(parts) == 0:
            return 0.0

        if len(parts) == 1:
            return float(parts[0])

        return float(parts[0]) / float(parts[1])

    def get_gps(self, exif_coord, hemi):
        """
        Convert EXIF GPS coordinates to decimal degrees

        Args:
            exif_coord: GPS coordinate as array [degrees, minutes, seconds]
            hemi: Hemisphere reference ('N', 'S', 'E', 'W')

        Returns:
            float: Decimal degrees
        """
        degrees = self.gps2num(exif_coord[0]) if len(exif_coord) > 0 else 0
        minutes = self.gps2num(exif_coord[1]) if len(exif_coord) > 1 else 0
        seconds = self.gps2num(exif_coord[2]) if len(exif_coord) > 2 else 0

        flip = -1 if hemi in ['W', 'S'] else 1

        return flip * (degrees + minutes / 60 + seconds / 3600)

    def get_yandex(self, lat, lon):
        """
        Get location name from Yandex Geocoding API

        Args:
            lat: Latitude in decimal degrees
            lon: Longitude in decimal degrees

        Returns:
            str or None: Location name or None
        """
        lat_a = round(lat, 3)
        lon_a = round(lon, 3)

        cache_key = f"{lon_a},{lat_a}"

        # Try to get from cache
        if cache_key in self.geo_data:
            return self.geo_data[cache_key]

        # Try to get from database
        if self.db:
            cached_address = self.db.get_data(lat_a, lon_a)
            if cached_address:
                self.geo_data[cache_key] = cached_address
                return cached_address

        # Query Yandex API
        url = "https://geocode-maps.yandex.ru/1.x/"

        params = {
            'geocode': f"{lon},{lat}",
            'kind': 'locality',
            'apikey': self.api_key,
            'results': '1',
            'skip': '0',
            'format': 'json'
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            # Extract address from response
            try:
                feature_member = data['response']['GeoObjectCollection']['featureMember']
                if feature_member and len(feature_member) > 0:
                    address = feature_member[0]['GeoObject']['metaDataProperty']['GeocoderMetaData']['text']
                else:
                    address = None
            except (KeyError, IndexError):
                address = None

            # Cache result
            self.geo_data[cache_key] = address

            # Save to database
            if self.db and address:
                self.db.set_data(lat_a, lon_a, address, json.dumps(data))

            print("<b>NEW YANDEX QUERY!!!</b>")
            self.count += 1

            # Check query limit
            if self.count > self.max_queries:
                print(f"<b>{self.max_queries} QUERIES LIMIT REACHED!!!</b>")
                raise Exception(f"API query limit of {self.max_queries} reached")

            return address

        except requests.RequestException as e:
            print(f"Error querying Yandex API: {e}")
            return None

    def get_geo(self, exif, db):
        """
        Extract and geocode GPS coordinates from EXIF data

        Args:
            exif: EXIF data dictionary
            db: Database instance for caching

        Returns:
            str or None: Location name or None
        """
        self.db = db

        # Check if GPS data exists in EXIF
        gps_longitude = exif.get('GPSLongitude')
        gps_latitude = exif.get('GPSLatitude')
        gps_longitude_ref = exif.get('GPSLongitudeRef')
        gps_latitude_ref = exif.get('GPSLatitudeRef')

        if (gps_longitude and gps_latitude and
                gps_longitude_ref and gps_latitude_ref):
            try:
                lon = self.get_gps(gps_longitude, gps_longitude_ref)
                lat = self.get_gps(gps_latitude, gps_latitude_ref)

                print(f"GPS Coordinates: lat={lat}, lon={lon}")

                return self.get_yandex(lat, lon)
            except Exception as e:
                print(f"Error processing GPS data: {e}")
                return None

        return None
