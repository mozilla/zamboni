-- Copy DESKTOP to DESKTOP.
INSERT INTO `webapps_platforms` (`addon_id`, `platform_id`, `created`, `modified`)
  SELECT `addon_id`, 1, `created`, `modified` FROM `addons_devicetypes` WHERE `device_type`=1;
-- Copy ANDROID_MOBILE to ANDROID.
INSERT INTO `webapps_platforms` (`addon_id`, `platform_id`, `created`, `modified`)
  SELECT `addon_id`, 2, `created`, `modified` FROM `addons_devicetypes` WHERE `device_type`=2;
-- Copy ANDROID_TABLET to ANDROID.
INSERT INTO `webapps_platforms` (`addon_id`, `platform_id`, `created`, `modified`)
  SELECT `addon_id`, 2, `created`, `modified` FROM `addons_devicetypes` WHERE `device_type`=3;
-- Copy GAIA to FXOS.
INSERT INTO `webapps_platforms` (`addon_id`, `platform_id`, `created`, `modified`)
  SELECT `addon_id`, 3, `created`, `modified` FROM `addons_devicetypes` WHERE `device_type`=4;
