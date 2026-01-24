
-- Question 3
-- How many trips in November 2025 had trip_distance <= 1 mile?

SELECT COUNT(*) AS short_trips_count
FROM green_tripdata_2025_11
WHERE lpep_pickup_datetime >= '2025-11-01'
  AND lpep_pickup_datetime < '2025-12-01'
  AND trip_distance <= 1;

-- Question 4
-- Which pickup day had the longest trip distance (only trips with distance < 100 miles)?

SELECT
  DATE(lpep_pickup_datetime) AS pickup_day,
  MAX(trip_distance) AS max_trip_distance
FROM green_tripdata_2025_11
WHERE trip_distance < 100
GROUP BY DATE(lpep_pickup_datetime)
ORDER BY max_trip_distance DESC
LIMIT 1;

-- Question 5
-- Pickup zone with the largest total_amount on November 18th, 2025

SELECT
  z."Zone" AS pickup_zone,
  SUM(t.total_amount) AS total_amount_sum
FROM green_tripdata_2025_11 t
JOIN taxi_zone_lookup z
  ON t."PULocationID" = z."LocationID"
WHERE t.lpep_pickup_datetime >= '2025-11-18'
  AND t.lpep_pickup_datetime < '2025-11-19'
GROUP BY z."Zone"
ORDER BY total_amount_sum DESC
LIMIT 1;

-- Question 6
-- For passengers picked up in "East Harlem North" in November 2025: Which dropoff zone had the largest single tip?

SELECT
  z_do."Zone" AS dropoff_zone,
  t.tip_amount
FROM green_tripdata_2025_11 t
JOIN taxi_zone_lookup z_pu
  ON t."PULocationID" = z_pu."LocationID"
JOIN taxi_zone_lookup z_do
  ON t."DOLocationID" = z_do."LocationID"
WHERE z_pu."Zone" = 'East Harlem North'
  AND t.lpep_pickup_datetime >= '2025-11-01'
  AND t.lpep_pickup_datetime < '2025-12-01'
  AND t.tip_amount IS NOT NULL
ORDER BY t.tip_amount DESC
LIMIT 1;
