"""GeoIP enrichment using MaxMind GeoLite2"""

import logging
import os
from typing import Dict, Optional

import geoip2.database
import geoip2.errors

logger = logging.getLogger(__name__)


class GeoIPEnricher:
    """Enrich IP addresses with geographic information"""

    def __init__(self):
        # Path to GeoLite2 City database
        self.db_path = os.getenv("GEOIP_DB_PATH", "/data/GeoLite2-City.mmdb")
        self.reader = None

        try:
            if os.path.exists(self.db_path):
                self.reader = geoip2.database.Reader(self.db_path)
                logger.info(f"GeoIP database loaded from {self.db_path}")
            else:
                logger.warning(f"GeoIP database not found at {self.db_path}. GeoIP enrichment disabled.")
        except Exception as e:
            logger.error(f"Failed to initialize GeoIP reader: {e}")

    def lookup(self, ip_address: str) -> Optional[Dict[str, str]]:
        """
        Look up geographic information for an IP address

        Returns:
            Dict with country, city, lat, lon, or None if lookup fails
        """
        if not self.reader:
            return None

        # Skip private/reserved IPs
        if self._is_private_ip(ip_address):
            return {
                "country": "Private",
                "city": "Private",
                "lat": "0",
                "lon": "0"
            }

        try:
            response = self.reader.city(ip_address)

            return {
                "country": response.country.iso_code or "Unknown",
                "country_name": response.country.name or "Unknown",
                "city": response.city.name or "Unknown",
                "lat": str(response.location.latitude) if response.location.latitude else "0",
                "lon": str(response.location.longitude) if response.location.longitude else "0",
                "timezone": response.location.time_zone or "Unknown"
            }
        except geoip2.errors.AddressNotFoundError:
            logger.debug(f"IP address not found in GeoIP database: {ip_address}")
            return None
        except Exception as e:
            logger.error(f"GeoIP lookup error for {ip_address}: {e}")
            return None

    @staticmethod
    def _is_private_ip(ip: str) -> bool:
        """Check if IP is in private range"""
        parts = ip.split('.')
        if len(parts) != 4:
            return False

        try:
            first = int(parts[0])
            second = int(parts[1])

            # 10.0.0.0/8
            if first == 10:
                return True
            # 172.16.0.0/12
            if first == 172 and 16 <= second <= 31:
                return True
            # 192.168.0.0/16
            if first == 192 and second == 168:
                return True
            # 127.0.0.0/8
            if first == 127:
                return True

        except ValueError:
            pass

        return False

    def __del__(self):
        """Clean up database reader"""
        if self.reader:
            self.reader.close()
