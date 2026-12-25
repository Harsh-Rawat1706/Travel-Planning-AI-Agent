import unittest
from unittest.mock import Mock, patch

from tools import flight_tool


class FlightToolTests(unittest.TestCase):
    def test_nearest_airport_uses_location_distance(self):
        airports = {
            "AAA": {"iata": "AAA", "name": "Nearby Airport", "lat": 0, "lon": 0},
            "BBB": {"iata": "BBB", "name": "Far Airport", "lat": 30, "lon": 30},
        }
        with patch.object(flight_tool, "AIRPORTS", airports), patch.object(
            flight_tool, "_location_coordinates", return_value=(0.2, 0.2)
        ):
            airport = flight_tool._nearest_airport("Example City")

        self.assertEqual(airport["iata"], "AAA")

    def test_search_filters_flights_by_nearest_airport_codes(self):
        origin = {"iata": "AAA", "name": "Origin Airport"}
        destination = {"iata": "BBB", "name": "Destination Airport"}
        response = Mock()
        response.json.return_value = {"data": []}

        with patch.object(flight_tool, "API_KEY", "test-key"), patch.object(
            flight_tool, "_nearest_airport", side_effect=[origin, destination]
        ), patch.object(flight_tool.requests, "get", return_value=response) as get:
            result = flight_tool.search_flights("Origin City", "Destination City")

        get.assert_called_once_with(
            "https://api.apilayer.net/aviationstack/v1/flights",
            params={
                "access_key": "test-key",
                "dep_iata": "AAA",
                "arr_iata": "BBB",
                "limit": 5,
            },
            timeout=20,
        )
        self.assertIn("Origin Airport (AAA) to Destination Airport (BBB)", result)


if __name__ == "__main__":
    unittest.main()
