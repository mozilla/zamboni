-- Update the `enable_new_regions` column to default to True to not conflict with the webapps_geodata.restricted default.
ALTER TABLE addons MODIFY COLUMN enable_new_regions TINYINT(1) NOT NULL DEFAULT 1;

-- Set enable_new_regions to True when app is unrestricted.
UPDATE addons JOIN webapps_geodata ON webapps_geodata.addon_id=addons.id SET addons.enable_new_regions=1 WHERE webapps_geodata.restricted=0;

-- Remove excluded regions where app has "Make my app available in most regions" set to True (aka unrestricted)
-- and the region isn't a special one like China (region=21) or
-- Brazil (region=7) and Germany (region=14) which can be restricted due to IARC or USK.
DELETE addons_excluded_regions.*
FROM addons
LEFT JOIN webapps_geodata ON webapps_geodata.addon_id=addons.id
LEFT JOIN addons_excluded_regions ON addons_excluded_regions.addon_id=addons.id
WHERE webapps_geodata.restricted=0 AND addons_excluded_regions.region NOT IN (7, 14, 21);
