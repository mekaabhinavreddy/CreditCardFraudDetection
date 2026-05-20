import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    Returns distance in kilometers.
    """
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return 0.0

    # Convert decimal degrees to radians 
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

def detect_impossible_travel(last_tx, new_lat, new_lon, new_time):
    """
    Check if the travel speed between the last transaction and the new one
    exceeds reasonable limits (e.g., > 900 km/h for a commercial flight).
    """
    if not last_tx:
        return False, 0.0
        
    distance = haversine_distance(last_tx.latitude, last_tx.longitude, new_lat, new_lon)
    time_diff_hours = (new_time - last_tx.timestamp).total_seconds() / 3600.0
    
    if time_diff_hours <= 0:
        return distance > 50, distance # concurrent transactions in different places
        
    speed = distance / time_diff_hours
    
    # 900 km/h is roughly commercial airliner speed
    return speed > 900, distance
